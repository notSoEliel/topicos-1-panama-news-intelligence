"""Persistencia de corridas y publicación explícita del paquete Power BI."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.powerbi.export import build_powerbi_package
from src.analysis.contracts import validate_risk_frame


ROOT = Path(__file__).resolve().parents[1]


def archive_run(result: Any) -> Path:
    """Guarda el resultado de una corrida como borrador inmutable local."""

    run_dir = ROOT / "data" / "runs" / result.run_id
    (run_dir / "analysis").mkdir(parents=True, exist_ok=True)
    (run_dir / "coverage").mkdir(parents=True, exist_ok=True)
    result.df.to_csv(run_dir / "analysis" / "articles.csv", index=False, encoding="utf-8-sig")
    result.source_coverage.to_csv(run_dir / "coverage" / "source_coverage.csv", index=False, encoding="utf-8-sig")
    (run_dir / "analysis" / "ml_metrics.json").write_text(
        json.dumps(result.ml_metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (run_dir / "analysis" / "llm_insight.json").write_text(
        json.dumps(result.llm_insight, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (run_dir / "trace.json").write_text(json.dumps(result.trace, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest = {
        "pipeline_run_id": result.run_id,
        "mode": result.mode,
        "analysis_mode": result.analysis_mode,
        "article_count": int(len(result.df)),
        "source_count": int(len(result.source_coverage)),
        "validation": result.validation,
        "created_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "draft",
        "risk_contract_version": "risk-v2-0-100",
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return run_dir


def publish_run(result: Any) -> dict[str, Any]:
    """Publica un resultado validado como el último paquete Power BI."""

    _assert_live_publication(result)
    if not result.validation.get("publishable", False):
        raise ValueError("La corrida no supera los gates de publicación.")
    run_dir = archive_run(result)
    history = _collect_history(result)
    historical_articles = pd.concat([item["articles"] for item in history], ignore_index=True) if history else result.df
    historical_coverage = pd.concat([item["coverage"] for item in history], ignore_index=True) if history else result.source_coverage
    package = build_powerbi_package(
        historical_articles,
        mode=result.mode,
        ml_metrics=result.ml_metrics,
        llm_insight=result.llm_insight,
        run_id=result.run_id,
        window_hours=int(result.source_coverage.get("window_hours", pd.Series([72])).iloc[0]) if not result.source_coverage.empty else 72,
        source_coverage=historical_coverage,
        run_history=[item["run"] for item in history],
    )
    manifest_path = run_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update({"status": "published", "powerbi_workbook": package.workbook_path})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return package.to_dict()


def publish_run_to_snowflake(result: Any) -> dict[str, Any]:
    """Publica la corrida validada en Snowflake y conserva el archivo local como respaldo."""

    _assert_live_publication(result)
    if not result.validation.get("publishable", False):
        raise ValueError("La corrida no supera los gates de publicación.")
    run_dir = archive_run(result)
    history = _collect_history(result)
    historical_articles = pd.concat([item["articles"] for item in history], ignore_index=True) if history else result.df
    historical_coverage = pd.concat([item["coverage"] for item in history], ignore_index=True) if history else result.source_coverage
    package = build_powerbi_package(
        historical_articles,
        mode=result.mode,
        ml_metrics=result.ml_metrics,
        llm_insight=result.llm_insight,
        run_id=result.run_id,
        window_hours=_manifest_window(historical_coverage),
        source_coverage=historical_coverage,
        run_history=[item["run"] for item in history],
    )
    from src.storage.snowflake import SnowflakeRepository

    snowflake_manifest = SnowflakeRepository().publish_directory(package.output_dir, result.run_id)
    manifest_path = run_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update({"status": "published", "powerbi_workbook": package.workbook_path, "snowflake": snowflake_manifest})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    payload = package.to_dict()
    payload["snowflake"] = snowflake_manifest
    return payload


def _collect_history(current: Any) -> list[dict[str, Any]]:
    """Reconstruye la historia publicada y reemplaza la misma corrida si se re-publica."""

    records: list[dict[str, Any]] = []
    runs_root = ROOT / "data" / "runs"
    if runs_root.exists():
        for manifest_path in sorted(runs_root.glob("*/manifest.json")):
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (
                manifest.get("status") != "published"
                or manifest.get("pipeline_run_id") == current.run_id
                or manifest.get("mode") != "live scraping"
            ):
                continue
            run_dir = manifest_path.parent
            articles_path = run_dir / "analysis" / "articles.csv"
            coverage_path = run_dir / "coverage" / "source_coverage.csv"
            if not articles_path.exists() or not coverage_path.exists():
                continue
            coverage = pd.read_csv(coverage_path)
            articles = pd.read_csv(articles_path)
            valid, _ = validate_risk_frame(articles)
            if not valid:
                # Los runs viejos quedan auditables en disco, pero nunca contaminan
                # un paquete nuevo mientras se reprocesan.
                continue
            coverage["pipeline_run_id"] = manifest["pipeline_run_id"]
            coverage["generated_at_utc"] = manifest.get("created_at_utc", "")
            records.append({
                "run": {
                    "pipeline_run_id": manifest["pipeline_run_id"],
                    "run_mode": manifest.get("mode", "desconocido"),
                    "generated_at_utc": manifest.get("created_at_utc", ""),
                    "window_hours": _manifest_window(pd.read_csv(coverage_path)),
                },
                "articles": articles,
                "coverage": coverage,
            })
    current_articles = current.df.copy()
    current_articles["pipeline_run_id"] = current.run_id
    current_coverage = current.source_coverage.copy()
    current_coverage["pipeline_run_id"] = current.run_id
    current_coverage["generated_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    records.append({
        "run": {
            "pipeline_run_id": current.run_id,
            "run_mode": current.mode,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "window_hours": _manifest_window(current_coverage),
        },
        "articles": current_articles,
        "coverage": current_coverage,
    })
    return records


def _manifest_window(coverage: pd.DataFrame) -> int:
    if "window_hours" not in coverage or coverage.empty:
        return 72
    value = pd.to_numeric(coverage["window_hours"], errors="coerce").dropna()
    return int(value.iloc[0]) if not value.empty else 72


def _assert_live_publication(result: Any) -> None:
    """Impide que un dataset demo contamine el historial publicable."""

    if str(getattr(result, "mode", "")).strip().lower() != "live scraping":
        raise ValueError(
            "La publicación está reservada para corridas 'live scraping'. "
            "El modo demo/offline solo puede usarse localmente y de forma explícita."
        )
