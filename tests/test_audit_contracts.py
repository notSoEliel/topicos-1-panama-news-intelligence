import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from src.analysis.contracts import AnalysisContractError, validate_risk_payload
from src.analysis.semantic import MIN_REPORTABLE_SILHOUETTE, analyze_semantics
from src.audit import run_source_audit
from src.audit.source_candidates import SourceCandidate
from src.powerbi.export import _dimensions, _fact_news


class AuditContractsTest(unittest.TestCase):
    def test_risk_contract_rejects_mixed_scale_instead_of_guessing(self):
        valid = {"risk_contract_version": "risk-v2-0-100", "score_scale": 100}
        valid.update({key: 50 for key in ("severity_score", "urgency_score", "panama_relevance_score", "affected_scope_score")})
        self.assertEqual(validate_risk_payload(valid)["score_scale"], 100)
        invalid = dict(valid, severity_score=0.9)
        self.assertEqual(validate_risk_payload(invalid)["severity_score"], 0.9)
        with self.assertRaises(AnalysisContractError):
            validate_risk_payload(dict(valid, score_scale=10))

    def test_powerbi_uses_panama_day_and_canonical_columns(self):
        source = pd.DataFrame([{
            "article_key": "a1", "source_key": "s1", "category_key": "c1",
            "sentiment_key": "positivo", "criticality_key": "bajo", "alert_priority_key": "informativa",
            "analysis_method_key": "heuristic", "pipeline_run_id": "r1", "date_key": 20260715,
            "title": "Prueba", "url": "https://example.test/a1", "canonical_url": "https://example.test/a1",
            "published_at_utc": "2026-07-15T02:00:00+00:00", "cluster_id": 0,
            "analysis_method": "heuristic_fallback", "risk_score": 20,
            "severity_score": 20, "urgency_score": 20, "panama_relevance_score": 20,
            "affected_scope_score": 20, "sentiment_score": 50, "extraction_completeness": 1,
            "has_priority_alert": False, "requires_human_review": False,
            "risk_contract_version": "risk-v2-0-100", "score_scale": 100,
        }])
        fact = _fact_news(source)
        self.assertEqual(fact.loc[0, "date_key"], 20260714)
        self.assertTrue(str(fact.loc[0, "published_at_panama"]).endswith("-05:00"))
        self.assertNotIn("risk_index", fact.columns)
        self.assertNotIn("news_count", fact.columns)

    def test_date_dimension_is_continuous_and_cluster_gate_is_explicit(self):
        dates = _dimensions(
            pd.DataFrame({"published_at_panama": ["2026-07-15T00:00:00-05:00"], "source_key": ["s1"], "article_key": ["a1"], "risk_score": [20], "cluster_key": [0], "cluster_label": ["Tema 1"], "cluster_keywords": ["tema"], "category_key": ["General"]}),
            "live scraping", "2026-07-17T00:00:00+00:00", {},
        )["DimDate"]
        self.assertEqual(len(dates), 365)
        self.assertEqual(dates["date"].min(), "2026-01-01")
        self.assertEqual(dates["date"].max(), "2026-12-31")
        sample = pd.DataFrame({"title": [f"noticia sobre tema {i}" for i in range(8)], "description": ["" for _ in range(8)], "text": ["" for _ in range(8)]})
        _, metrics = analyze_semantics(sample)
        self.assertIn("candidate_diagnostics", metrics)
        self.assertEqual(metrics["meets_quality_gate"], metrics["silhouette_score"] is not None and metrics["silhouette_score"] >= MIN_REPORTABLE_SILHOUETTE)

    def test_source_fiches_reflect_final_selection(self):
        candidate = SourceCandidate("telemetro", "Telemetro", "https://www.telemetro.com")
        result = run_source_audit.AuditResult(candidate=candidate, robots_url="https://www.telemetro.com/robots.txt", score=99, recommendation="incluir")
        with TemporaryDirectory() as tmp:
            docs_dir = Path(tmp) / "docs"
            audit_dir = Path(tmp) / "audit"
            docs_dir.mkdir()
            audit_dir.mkdir()
            with patch.object(run_source_audit, "DOCS_DIR", docs_dir), patch.object(run_source_audit, "AUDIT_DIR", audit_dir):
                run_source_audit.write_summary([result])
            ficha = (docs_dir / "telemetro.md").read_text(encoding="utf-8")
            self.assertIn("Seleccion final para spiders: si", ficha)
