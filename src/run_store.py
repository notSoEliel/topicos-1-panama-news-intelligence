"""Persistencia de corridas y publicación explícita del paquete Power BI."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.powerbi.export import build_powerbi_package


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
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return run_dir


def publish_run(result: Any) -> dict[str, Any]:
    """Publica un resultado validado como el último paquete Power BI."""

    if not result.validation.get("publishable", False):
        raise ValueError("La corrida no supera los gates de publicación.")
    run_dir = archive_run(result)
    package = build_powerbi_package(
        result.df,
        mode=result.mode,
        ml_metrics=result.ml_metrics,
        llm_insight=result.llm_insight,
        run_id=result.run_id,
        window_hours=int(result.source_coverage.get("window_hours", pd.Series([72])).iloc[0]) if not result.source_coverage.empty else 72,
        source_coverage=result.source_coverage,
    )
    manifest_path = run_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.update({"status": "published", "powerbi_workbook": package.workbook_path})
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return package.to_dict()
