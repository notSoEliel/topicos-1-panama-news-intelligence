"""Reprocesa análisis archivados con el contrato vigente sin reescribir evidencia raw."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analysis.contracts import validate_risk_frame
from src.analysis.llm import enrich_articles, generate_executive_insight
from src.analysis.semantic import analyze_semantics
from src.identity import article_key
from src.pipeline import PipelineResult, _validate_result
from src.run_store import archive_run, publish_run, publish_run_to_snowflake


ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "data" / "runs"
DERIVED_COLUMNS = {
    "category", "sentiment", "sentiment_score", "criticality", "risk_score", "severity_score",
    "urgency_score", "panama_relevance_score", "affected_scope_score", "novelty_score",
    "alert_priority", "has_priority_alert", "requires_human_review", "topics", "topics_text",
    "summary", "alert_reason", "analysis_reason", "analysis_method", "cluster_id", "cluster_label",
    "cluster_keywords", "similar_articles", "semantic_score", "is_possible_duplicate",
    "max_duplicate_similarity", "risk_contract_version", "score_scale", "pipeline_run_id",
}


def invalid_manifests() -> list[tuple[Path, dict, list[str]]]:
    results = []
    for path in sorted(RUNS.glob("*/manifest.json")):
        manifest = json.loads(path.read_text(encoding="utf-8"))
        if manifest.get("status") != "published" or manifest.get("mode") != "live scraping":
            continue
        articles_path = path.parent / "analysis" / "articles.csv"
        if not articles_path.exists():
            results.append((path, manifest, ["articles.csv ausente"]))
            continue
        valid, errors = validate_risk_frame(pd.read_csv(articles_path))
        if not valid:
            results.append((path, manifest, errors))
    return results


def prepare_run(manifest_path: Path, *, prefer_groq: bool, allow_ollama: bool) -> Path:
    old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    old_dir = manifest_path.parent
    articles = pd.read_csv(old_dir / "analysis" / "articles.csv")
    coverage = pd.read_csv(old_dir / "coverage" / "source_coverage.csv")
    raw_records = []
    for record in articles.to_dict("records"):
        raw_records.append({key: value for key, value in record.items() if key not in DERIVED_COLUMNS})
    run_id = f"RUN-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-REPROC-{uuid4().hex[:8]}"
    analyzed = enrich_articles(raw_records, prefer_groq=prefer_groq, allow_ollama=allow_ollama)
    analyzed, metrics = analyze_semantics(pd.DataFrame(analyzed))
    analyzed["pipeline_run_id"] = run_id
    analyzed["article_key"] = [
        article_key(row.get("canonical_url") or row.get("url"), f"{row.get('source_key', '')}|{row.get('title', '')}")
        for _, row in analyzed.iterrows()
    ]
    insight = generate_executive_insight(analyzed, prefer_groq=prefer_groq, allow_ollama=allow_ollama)
    coverage["pipeline_run_id"] = run_id
    validation = _validate_result(analyzed, coverage)
    result = PipelineResult(
        df=analyzed,
        trace=[f"Reproceso contractual de {old_manifest['pipeline_run_id']}", "No se reescribió la evidencia original."],
        mode="live scraping",
        analysis_mode=", ".join(sorted(set(analyzed["analysis_method"].astype(str)))),
        ml_metrics=metrics,
        llm_insight=insight,
        run_id=run_id,
        source_coverage=coverage,
        validation=validation,
    )
    if not validation.get("publishable"):
        raise ValueError(f"El reproceso no supera los gates: {validation}")
    run_dir = archive_run(result)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    manifest["supersedes_run_id"] = old_manifest["pipeline_run_id"]
    manifest["status"] = "draft"
    (run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return run_dir


def publish_prepared(run_dir: Path) -> dict:
    manifest_path = run_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    old_id = manifest.get("supersedes_run_id")
    articles = pd.read_csv(run_dir / "analysis" / "articles.csv")
    coverage = pd.read_csv(run_dir / "coverage" / "source_coverage.csv")
    result = PipelineResult(
        df=articles,
        trace=json.loads((run_dir / "trace.json").read_text(encoding="utf-8")),
        mode=manifest["mode"],
        analysis_mode=manifest["analysis_mode"],
        ml_metrics=json.loads((run_dir / "analysis" / "ml_metrics.json").read_text(encoding="utf-8")),
        llm_insight=json.loads((run_dir / "analysis" / "llm_insight.json").read_text(encoding="utf-8")),
        run_id=manifest["pipeline_run_id"],
        source_coverage=coverage,
        validation=manifest["validation"],
    )
    payload = publish_run_to_snowflake(result)
    if old_id:
        _mark_superseded(old_id, result.run_id)
    return payload


def publish_prepared_local(run_dir: Path) -> dict:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    articles = pd.read_csv(run_dir / "analysis" / "articles.csv")
    coverage = pd.read_csv(run_dir / "coverage" / "source_coverage.csv")
    result = PipelineResult(
        df=articles,
        trace=json.loads((run_dir / "trace.json").read_text(encoding="utf-8")),
        mode=manifest["mode"],
        analysis_mode=manifest["analysis_mode"],
        ml_metrics=json.loads((run_dir / "analysis" / "ml_metrics.json").read_text(encoding="utf-8")),
        llm_insight=json.loads((run_dir / "analysis" / "llm_insight.json").read_text(encoding="utf-8")),
        run_id=manifest["pipeline_run_id"],
        source_coverage=coverage,
        validation=manifest["validation"],
    )
    payload = publish_run(result)
    return payload


def _mark_superseded(old_id: str, new_run_id: str) -> None:
    old_path = RUNS / old_id / "manifest.json"
    if old_path.exists():
        old_manifest = json.loads(old_path.read_text(encoding="utf-8"))
        old_manifest["status"] = "superseded_invalid_contract"
        old_manifest["superseded_by"] = new_run_id
        old_manifest["superseded_at_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        old_path.write_text(json.dumps(old_manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--all-invalid", action="store_true")
    parser.add_argument("--run-id")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--prepare-local", action="store_true")
    parser.add_argument("--publish-snowflake", action="store_true")
    parser.add_argument("--publish-local", action="store_true")
    parser.add_argument("--no-groq", action="store_true")
    parser.add_argument("--no-ollama", action="store_true")
    args = parser.parse_args()
    if args.publish_snowflake or args.publish_local:
        if not args.run_id:
            raise SystemExit("--publish-snowflake requiere --run-id")
        payload = publish_prepared(RUNS / args.run_id) if args.publish_snowflake else publish_prepared_local(RUNS / args.run_id)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    candidates = invalid_manifests()
    if args.run_id:
        candidates = [item for item in candidates if item[1].get("pipeline_run_id") == args.run_id]
    if not args.all_invalid and not args.run_id:
        raise SystemExit("Usa --plan/--prepare-local con --all-invalid o --run-id")
    for path, manifest, errors in candidates:
        print(f"{manifest['pipeline_run_id']}: {', '.join(errors)}")
    if args.plan or not args.prepare_local:
        return 0
    for path, _, _ in candidates:
        run_dir = prepare_run(path, prefer_groq=not args.no_groq, allow_ollama=not args.no_ollama)
        print(f"Preparado localmente: {run_dir.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
