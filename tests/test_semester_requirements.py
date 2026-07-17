import tempfile
import unittest
import json
import subprocess
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from openpyxl import load_workbook
from streamlit.testing.v1 import AppTest
from scrapy.http import TextResponse

from src.analysis.data_assistant import answer_data_question
from src.normalize import clean_text, normalize_article, normalize_author, parse_date
from src.pipeline import run_pipeline
from src.powerbi.export import _fact_news, build_powerbi_package
from src.run_store import publish_run_to_snowflake
from src.ingestion.spiders.news_spider import ApprovedNewsSpider
from src.ingestion import run_scrapy
from src.ingestion.sources import APPROVED_SOURCES


class SemesterRequirementsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_pipeline(
            demo_offline=True,
            use_groq=False,
            allow_ollama=False,
            export_powerbi=False,
        )

    def test_ml_model_has_evaluation_evidence(self):
        self.assertEqual(self.result.ml_metrics["algorithm"], "KMeans")
        self.assertIn(self.result.ml_metrics["selected_k"], self.result.ml_metrics["candidate_k"])
        self.assertIsNotNone(self.result.ml_metrics["silhouette_score"])
        self.assertEqual(self.result.ml_metrics["n_samples"], len(self.result.df))
        self.assertEqual(len(self.result.df), len(self.result.df["cluster_id"]))
        self.assertTrue(self.result.llm_insight.get("evidence_article_keys"))

    def test_dates_are_explicit_and_normalized_to_utc(self):
        self.assertIsNone(parse_date(None))
        self.assertIsNone(parse_date("fecha no valida"))
        parsed = parse_date("2026-07-15 08:00:00-05:00")
        self.assertEqual(parsed.isoformat(), "2026-07-15T13:00:00+00:00")
        article = normalize_article({"title": "Prueba", "url": "https://example.com/a"})
        self.assertIsNone(article["published_at"])

    def test_author_and_mixed_timestamp_normalization(self):
        self.assertEqual(clean_text("&#034;Grandioso&#034; &amp; noticias"), '"Grandioso" & noticias')
        self.assertEqual(normalize_author(r"Redacci\u00f3n EFE \/ nacion.pa@epasa.com \/ @PanamaAmerica"), "Redacción EFE")
        self.assertEqual(normalize_author(r"Cristabel Escala \/cescala@epasa.com \/ @PanamaAmerica"), "Cristabel Escala")
        self.assertEqual(normalize_author("["), "No identificado")
        self.assertEqual(normalize_author(None), "No identificado")
        sample = self.result.df.head(2).copy()
        sample["published_at"] = ["2026-07-03T09:10:00", "2026-07-15T11:43:00+00:00"]
        sample["published_at_utc"] = [None, "2026-07-15T11:43:00+00:00"]
        fact = _fact_news(sample)
        self.assertTrue(fact["published_at_utc"].notna().all())
        self.assertTrue(fact["published_at_panama"].notna().all())
        self.assertTrue(fact["date_key"].notna().all())

    def test_jsonld_author_list_extracts_person_name(self):
        response = TextResponse(
            url="https://example.com/articulo",
            body=b'<script type="application/ld+json">[{"@type":"NewsArticle","author":[{"@type":"Person","name":"Gabriela S. Herrera"}]}]</script>',
            encoding="utf-8",
        )
        self.assertEqual(ApprovedNewsSpider()._jsonld_article(response)["author"], "Gabriela S. Herrera")

    def test_assistant_uses_controlled_data_query(self):
        response = answer_data_question(self.result.df, "¿Cuántas noticias críticas hay?", prefer_groq=False, allow_ollama=False)
        self.assertEqual(response.calculation["kind"], "count")
        self.assertEqual(response.calculation["value"], int(self.result.df["alert_priority"].isin({"P1", "P2"}).sum()))
        self.assertIn("heuristica", response.method)

    def test_assistant_searches_freeform_entity_questions(self):
        sample = self.result.df.copy()
        sample.loc[sample.index[0], "title"] = "Que le paso a Messi en Chilibre?"
        sample.loc[sample.index[0], "summary"] = "Un joven conocido como Messi fue asesinado durante una reunion."
        response = answer_data_question(sample, "¿Qué le pasó a Messi?", prefer_groq=False, allow_ollama=False)
        self.assertEqual(response.plan["intent"], "search")
        self.assertEqual(response.calculation["kind"], "search")
        self.assertEqual(response.calculation["value"], 1)
        self.assertIn("Messi", response.evidence.iloc[0]["title"])

    def test_assistant_does_not_turn_unknown_question_into_count(self):
        response = answer_data_question(self.result.df, "¿Qué le pasó a una persona inexistente?", prefer_groq=False, allow_ollama=False)
        self.assertEqual(response.plan["intent"], "search")
        self.assertEqual(response.calculation["value"], 0)
        self.assertIn("No encontré", response.answer)

    def test_entity_search_does_not_infer_subject_from_a_mention(self):
        sample = self.result.df.copy()
        sample.loc[sample.index[0], "title"] = "España avanza a la final; Francia aparece en el análisis"
        sample.loc[sample.index[0], "summary"] = "El seleccionador español celebró la clasificación de España a la final."
        response = answer_data_question(sample, "¿Qué le pasó a Francia?", prefer_groq=False, allow_ollama=False)
        self.assertEqual(response.calculation["value"], 1)
        self.assertIn("no demuestra", response.answer)
        self.assertIn("España", response.answer)

    def test_powerbi_model_has_valid_star_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            package = build_powerbi_package(
                self.result.df,
                mode=self.result.mode,
                ml_metrics=self.result.ml_metrics,
                llm_insight=self.result.llm_insight,
                run_id=self.result.run_id,
                output_dir=directory,
            )
            fact = pd.read_csv(Path(directory) / "FactNews.csv")
            history = pd.read_csv(Path(directory) / "FactNewsHistory.csv")
            for dimension, key in {
                "DimDate": "date_key",
                "DimSource": "source_key",
                "DimCategory": "category_key",
                "DimSentiment": "sentiment_key",
                "DimCriticality": "criticality_key",
                "DimCluster": "cluster_key",
                "DimAnalysisMethod": "analysis_method_key",
                "DimAlertPriority": "alert_priority_key",
            }.items():
                values = pd.read_csv(Path(directory) / f"{dimension}.csv")[key].astype(str)
                self.assertTrue(values.is_unique, dimension)
                self.assertTrue(set(fact[key].astype(str)).issubset(set(values)), dimension)
            workbook = load_workbook(package.workbook_path, read_only=True)
            self.assertIn("FactNews", workbook.sheetnames)
            self.assertIn("DimSource", workbook.sheetnames)
            self.assertIn("DimAlertPriority", workbook.sheetnames)
            self.assertIn("LLMInsights", workbook.sheetnames)
            self.assertIn("DimRun", workbook.sheetnames)
            self.assertIn("FactSourceRun", workbook.sheetnames)
            self.assertIn("alert_priority", fact.columns)
            self.assertIn("observation_key", fact.columns)
            self.assertIn("is_latest_published", fact.columns)
            self.assertTrue(fact["is_latest_published"].all())
            self.assertGreaterEqual(len(history), len(fact))
            self.assertTrue(fact["observation_key"].is_unique)
            self.assertNotIn("critical_alert_value", fact.columns)
            self.assertNotIn("negative_sentiment_value", fact.columns)
            self.assertNotIn("risk_index", fact.columns)
            self.assertNotIn("news_count", fact.columns)
            self.assertEqual(package.row_counts["FactNews"], len(self.result.df))
            insights = pd.read_csv(Path(directory) / "LLMInsights.csv")
            self.assertTrue((insights["evidence_count"] <= len(self.result.df)).all())
            evidence = pd.read_csv(Path(directory) / "InsightEvidence.csv")
            self.assertTrue(set(evidence["article_key"]).issubset(set(fact["article_key"])))

            manifest = json.loads((Path(directory) / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(any(item["to_table"] == "FactNews" for item in manifest["relationships"]))
            self.assertEqual(manifest["latest_run_id"], self.result.run_id)

    def test_source_audit_records_manual_final_selection(self):
        audit = pd.read_csv(Path("data/audit/source_scores.csv"))
        selected = audit.loc[audit["final_selection"].astype(str).str.lower().eq("true")]
        self.assertEqual(len(selected), 5)
        self.assertTrue(selected["final_selection_reason"].astype(str).str.len().gt(20).all())
        self.assertTrue({"html_stability", "content_quality", "structured_metadata"}.issubset(audit.columns))
        telemetro = audit.loc[audit["key"].eq("telemetro")].iloc[0]
        self.assertEqual(APPROVED_SOURCES["telemetro"].sitemap_url, telemetro["sitemap_chosen"])
        self.assertIn("reportajes", APPROVED_SOURCES["telemetro"].allowed_sections)

    def test_powerbi_executive_pages_pin_latest_snapshot(self):
        dax = Path("docs/powerbi/medidas.dax").read_text(encoding="utf-8")
        layout = Path("docs/powerbi/reporte_layout.md").read_text(encoding="utf-8")
        self.assertIn("Noticias Corte Actual", dax)
        self.assertIn("DimRun[is_latest_published] = TRUE()", dax)
        self.assertIn("Filtro ejecutivo común", layout)
        self.assertIn("DimRun[is_latest_published] = TRUE()", layout)

    def test_powerbi_theme_is_importable_and_matches_visual_contract(self):
        theme = json.loads(Path("data/powerbi/panama_news_theme.json").read_text(encoding="utf-8"))
        self.assertEqual(theme["name"], "Panama News Intelligence - Midnight Luxury Newsroom")
        self.assertIn("#38BDF8", theme["dataColors"])
        self.assertIn("#F59E0B", theme["dataColors"])
        self.assertIn("#F43F5E", theme["dataColors"])
        manifest = json.loads(Path("data/powerbi/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["theme"], "panama_news_theme.json")

    def test_streamlit_opens_in_preparation_state(self):
        app = AppTest.from_file("main.py").run(timeout=30)
        self.assertFalse(app.exception)
        self.assertEqual([button.label for button in app.button[:2]], ["Ejecutar monitoreo", "Limpiar resultado"])
        self.assertFalse(app.toggle[0].value)
        self.assertTrue(any("no corre automaticamente" in item.value.lower() for item in app.markdown))

    def test_demo_publication_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "live scraping"):
            publish_run_to_snowflake(SimpleNamespace(mode="demo/offline"))

    def test_demo_pipeline_does_not_persist_run_history(self):
        run_root = Path("data/runs")
        before = {path.name for path in run_root.iterdir() if path.is_dir()} if run_root.exists() else set()
        run_pipeline(demo_offline=True, use_groq=False, allow_ollama=False, export_powerbi=False)
        after = {path.name for path in run_root.iterdir() if path.is_dir()} if run_root.exists() else set()
        self.assertEqual(after, before)

    def test_streamlit_demo_requires_explicit_publication(self):
        app = AppTest.from_file("main.py").run(timeout=30)
        app.toggle[0].set_value(True)
        app.toggle[1].set_value(False)
        app.toggle[2].set_value(False)
        app.button[0].click().run(timeout=30)
        self.assertFalse(app.exception)
        self.assertTrue(any(button.label == "Publicar snapshot Power BI" for button in app.button))
        self.assertTrue(any(status.label == "Monitoreo listo" for status in app.status))

    def test_live_scraping_isolated_process_can_run_twice(self):
        payload = {
            "title": "Noticia de prueba",
            "source": "Telemetro",
            "source_key": "telemetro",
            "url": "https://www.telemetro.com/nacionales/noticia-prueba",
            "canonical_url": "https://www.telemetro.com/nacionales/noticia-prueba",
            "published_at_utc": "2026-07-15T12:00:00+00:00",
            "published_at_panama": "2026-07-15T07:00:00-05:00",
        }

        def fake_worker(command, **kwargs):
            output = Path(command[command.index("--output") + 1])
            output.write_text(json.dumps(payload) + "\n", encoding="utf-8")
            return subprocess.CompletedProcess(command, 0, "", "")

        with patch("src.ingestion.run_scrapy.subprocess.run", side_effect=fake_worker) as worker:
            first = run_scrapy.run_live_scraping(source_keys=["telemetro"], limit_per_source=1)
            second = run_scrapy.run_live_scraping(source_keys=["telemetro"], limit_per_source=1)

        self.assertEqual(worker.call_count, 2)
        self.assertEqual(len(first), 1)
        self.assertEqual(len(second), 1)


if __name__ == "__main__":
    unittest.main()
