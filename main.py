"""Dashboard Streamlit de la version semestral."""

from __future__ import annotations

from pathlib import Path
import os

import pandas as pd
import plotly.io as pio
import streamlit as st

from src.analysis.alerts import build_alerts, source_status
from src.analysis.data_assistant import answer_data_question
from src.charts import cluster_chart, emerging_topics, risk_by_source, sentiment_matrix
from src.ingestion.sources import APPROVED_SOURCES, DEFAULT_SOURCE_KEYS
from src.pipeline import run_pipeline
from src.run_store import publish_run_to_snowflake
from src.ui.components import hero, render_alerts, render_news_list, render_trace
from src.ui.styles import apply_theme


st.set_page_config(page_title="Panama News Intelligence Semestral", page_icon="PN", layout="wide")
pio.templates.default = "plotly_dark"
apply_theme()


with st.sidebar:
    st.header("Control de monitoreo")
    demo_offline = st.toggle("Modo demo/offline transparente", value=False)
    selected_sources = st.multiselect(
        "Fuentes aprobadas",
        options=list(DEFAULT_SOURCE_KEYS),
        default=list(DEFAULT_SOURCE_KEYS),
        format_func=lambda key: APPROVED_SOURCES[key].name,
    )
    limit_per_source = st.slider("URLs por fuente", 3, 25, 10)
    window_hours = st.select_slider("Ventana temporal live", options=[24, 48, 72, 96, 168], value=72, format_func=lambda value: f"Ultimas {value}h")
    use_groq = st.toggle("Groq principal", value=True)
    allow_ollama = st.toggle("Ollama fallback", value=True)
    run_button = st.button("Ejecutar monitoreo", type="primary", width="stretch")
    reset_button = st.button("Limpiar resultado", width="stretch")
    st.caption("Live scraping usa robots.txt, sitemaps auditados y spiders especificos. RSS no es fallback.")

if reset_button:
    st.session_state.pop("result", None)
    st.session_state.pop("last_config", None)
    st.session_state.pop("assistant_response", None)
    st.session_state.pop("run_error", None)
    st.rerun()

if run_button:
    if not selected_sources:
        st.sidebar.error("Selecciona al menos una fuente antes de ejecutar.")
    else:
        st.session_state["last_config"] = {
            "sources": selected_sources,
            "limit_per_source": limit_per_source,
            "demo_offline": demo_offline,
            "use_groq": use_groq,
            "allow_ollama": allow_ollama,
            "window_hours": window_hours,
        }
        st.session_state.pop("result", None)
        st.session_state.pop("assistant_response", None)
        st.session_state.pop("run_error", None)

if "last_config" in st.session_state and "result" not in st.session_state:
    config = st.session_state["last_config"]
    status_box = st.status("Preparando monitoreo...", expanded=True)
    progress_bar = st.progress(0)
    progress_state = {"value": 0.0}

    def update_execution_status(message: str) -> None:
        progress_state["value"] = min(progress_state["value"] + 0.08, 0.95)
        if message.startswith("Analizando noticia "):
            try:
                current, total = message.split("noticia ", 1)[1].split(":", 1)[0].split("/")
                article_progress = int(current) / max(int(total), 1)
                progress_state["value"] = max(progress_state["value"], 0.35 + (article_progress * 0.42))
            except (ValueError, IndexError):
                pass
        status_box.write(message)
        status_box.update(label=message, state="running")
        progress_bar.progress(progress_state["value"])

    try:
        result = run_pipeline(
            source_keys=list(config["sources"]),
            limit_per_source=config["limit_per_source"],
            demo_offline=config["demo_offline"],
            use_groq=config["use_groq"],
            allow_ollama=config["allow_ollama"],
            window_hours=config["window_hours"],
            export_powerbi=False,
            progress=update_execution_status,
        )
    except Exception as exc:
        detail = str(exc).strip() or repr(exc)
        error_label = f"{type(exc).__name__}: {detail}"
        status_box.update(label="La corrida fallo", state="error", expanded=True)
        st.session_state["run_error"] = {
            "type": type(exc).__name__,
            "message": detail,
        }
        st.error(f"No se pudo completar el monitoreo. {error_label}")
        st.caption("Revisa el detalle tecnico y ajusta la configuracion antes de volver a ejecutar.")
        with st.expander("Detalle tecnico", expanded=True):
            st.code(error_label, language="text")
        st.info("El modo demo/offline sigue disponible para validar el dashboard sin internet.")
        st.stop()
    else:
        st.session_state["result"] = result
        progress_bar.progress(1.0)
        status_box.update(label="Monitoreo listo", state="complete", expanded=False)

if "result" not in st.session_state:
    hero("preparacion", "sin ejecutar")
    st.info("Configura el monitoreo live en la barra lateral y presiona Ejecutar monitoreo cuando estes listo.")

    mode_label = "demo/offline transparente" if demo_offline else "live scraping con Scrapy"
    if use_groq and os.getenv("GROQ_API_KEY"):
        provider_label = "Groq principal"
    elif use_groq:
        provider_label = "Groq pendiente de clave"
    else:
        provider_label = "sin Groq"
    fallback_label = "Ollama fallback activo" if allow_ollama else "Ollama desactivado"
    selected_names = [APPROVED_SOURCES[key].name for key in selected_sources]

    summary_cols = st.columns(5)
    summary_cols[0].metric("Modo", mode_label)
    summary_cols[1].metric("Fuentes", len(selected_sources))
    summary_cols[2].metric("URLs/fuente", limit_per_source)
    summary_cols[3].metric("Ventana live", f"{window_hours}h")
    summary_cols[4].metric("Análisis", provider_label)

    st.subheader("Fuentes seleccionadas")
    if selected_names:
        st.write(", ".join(selected_names))
    else:
        st.warning("No hay fuentes seleccionadas.")

    st.subheader("Antes de ejecutar")
    st.markdown(
        f"""
- El pipeline no corre automaticamente al abrir la app.
- El modo actual es **{mode_label}**.
- La ventana live es de **{window_hours} horas**; no se completan cuotas con noticias antiguas.
- Proveedor: **{provider_label}**; fallback: **{fallback_label}**.
- En modo live se respetan `robots.txt`, sitemaps auditados, limites por fuente y Scrapy cache.
- En modo demo/offline se carga `data/demo/noticias_demo.csv` de forma visible y trazable.
        """
    )

    with st.expander("Ver fuentes auditadas y estrategia de scraping"):
        source_rows = [
            {
                "Fuente": source.name,
                "Sitemap": source.sitemap_url,
                "Secciones": ", ".join(source.allowed_sections),
                "Patrones URL": ", ".join(source.url_patterns),
            }
            for source in APPROVED_SOURCES.values()
        ]
        st.dataframe(pd.DataFrame(source_rows), width="stretch", hide_index=True)
    st.stop()

result = st.session_state["result"]
df = result.df.copy()
hero(result.mode, result.analysis_mode)
st.caption(
    f"Run ID: {result.run_id} · {len(df)} noticias · "
    f"{int(result.source_coverage['articles_extracted'].gt(0).sum()) if not result.source_coverage.empty else 0}/{len(result.source_coverage)} fuentes con datos"
)
st.caption(
    " · ".join(
        f"{name}: {'OK' if passed else 'pendiente'}"
        for name, passed in result.validation.get("checks", {}).items()
    )
)

if result.powerbi_manifest:
    workbook_path = Path(result.powerbi_manifest.get("workbook_path", ""))
    if workbook_path.exists():
        with st.sidebar:
            st.download_button(
                "Descargar paquete Power BI",
                data=workbook_path.read_bytes(),
                file_name=workbook_path.name,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )

if df.empty:
    st.error("No hay datos disponibles. Activa modo demo/offline o revisa el trace del scraping vivo.")
    render_trace(result.trace)
    st.stop()

stale_sources = result.source_coverage.loc[result.source_coverage["is_stale"]].copy() if "is_stale" in result.source_coverage else pd.DataFrame()
if not stale_sources.empty:
    st.warning(
        "Hay fuentes sin cobertura reciente en la ventana configurada: "
        + ", ".join(stale_sources["source_key"].astype(str))
        + ". El resultado permanece visible y trazable; no se completaron datos con noticias antiguas."
    )

with st.sidebar:
    st.header("Publicacion")
    if result.validation.get("publishable"):
        st.success("Corrida validada; lista para publicar")
        st.caption("Destino principal: Snowflake. El workbook local queda como respaldo reproducible.")
        publish_button = st.button("Publicar snapshot Power BI", type="primary", width="stretch")
        if publish_button:
            with st.spinner("Publicando corrida e historial en Snowflake..."):
                try:
                    result.powerbi_manifest = publish_run_to_snowflake(result)
                except Exception as exc:
                    st.error(f"No se pudo publicar en Snowflake: {exc}")
                    st.stop()
            st.success("Corrida publicada en Snowflake; el workbook local quedó como respaldo.")
            st.rerun()
    else:
        st.warning("La corrida tiene gates pendientes; no se publica automaticamente.")

df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce")
df["date"] = df["published_at"].dt.date

with st.sidebar:
    st.header("Filtros")
    sources = st.multiselect("Fuente", sorted(df["source"].dropna().unique()), default=sorted(df["source"].dropna().unique()))
    categories = st.multiselect("Categoria", sorted(df["category"].dropna().unique()), default=sorted(df["category"].dropna().unique()))
    sentiments = st.multiselect("Sentimiento", sorted(df["sentiment"].dropna().unique()), default=sorted(df["sentiment"].dropna().unique()))
    clusters = st.multiselect("Cluster", sorted(df["cluster_label"].dropna().unique()), default=sorted(df["cluster_label"].dropna().unique()))

filtered = df.copy()
if sources:
    filtered = filtered[filtered["source"].isin(sources)]
if categories:
    filtered = filtered[filtered["category"].isin(categories)]
if sentiments:
    filtered = filtered[filtered["sentiment"].isin(sentiments)]
if clusters:
    filtered = filtered[filtered["cluster_label"].isin(clusters)]

alerts = build_alerts(filtered)
filtered["has_critical_alert"] = filtered.get("has_priority_alert", pd.Series(False, index=filtered.index)).fillna(False).astype(bool)
negative_rate = filtered["sentiment"].eq("negativo").mean() * 100 if not filtered.empty else 0
high_risk_count = int(filtered["risk_score"].ge(60).sum())
completeness = source_status(filtered)["completitud_extraccion"].mean() if not filtered.empty else 0
cols = st.columns(4)
cols[0].metric("Noticias", len(filtered))
cols[1].metric("Fuentes activas", filtered["source"].nunique())
cols[2].metric("Riesgo promedio", f"{filtered['risk_score'].mean():.1f}" if not filtered.empty else "0")
cols[3].metric("Alertas críticas", int(filtered["has_critical_alert"].sum()))
cols = st.columns(4)
cols[0].metric("Sentimiento negativo", f"{negative_rate:.1f}%")
cols[1].metric("Alto riesgo", high_risk_count)
cols[2].metric("Cobertura similar", int(filtered.get("is_possible_duplicate", pd.Series(dtype=bool)).sum()))
cols[3].metric("Completitud extracción", f"{completeness:.1f}%")

if filtered.empty:
    st.warning("Los filtros actuales no dejan noticias para mostrar.")
    render_trace(result.trace)
    st.stop()

tabs = st.tabs(["Resumen", "Clusters", "Alertas", "Noticias", "Asistente de datos", "Estado fuentes", "Historial", "Trace Log"])

with tabs[0]:
    insight = result.llm_insight or {}
    if insight:
        st.subheader("Lectura ejecutiva generada por LLM")
        st.info(insight.get("executive_summary", "Sin lectura ejecutiva disponible."))
        insight_cols = st.columns(4)
        insight_cols[0].metric("Proveedor", insight.get("provider", "N/D"))
        insight_cols[1].metric("Fuente de mayor riesgo", insight.get("top_risk_source", "N/D"))
        insight_cols[2].metric("Tema dominante", insight.get("top_topic", "N/D"))
        insight_cols[3].metric("Alertas detectadas", int(insight.get("critical_alerts", 0)))
        st.caption("Las cifras se calculan localmente; el LLM redacta la lectura y propone preguntas verificables.")

    left, right = st.columns([1, 1])
    with left:
        st.plotly_chart(risk_by_source(filtered), width="stretch")
    with right:
        st.plotly_chart(emerging_topics(filtered), width="stretch")
    st.plotly_chart(sentiment_matrix(filtered), width="stretch")

with tabs[1]:
    st.caption(
        f"Modelo: {result.ml_metrics.get('algorithm', 'KMeans')} · "
        f"k seleccionado: {result.ml_metrics.get('selected_k', 0)} · "
        f"silhouette: {result.ml_metrics.get('silhouette_score', 'n/d')} · "
        f"features TF-IDF: {result.ml_metrics.get('n_features', 0)} · "
        f"calidad: {result.ml_metrics.get('quality_label', 'n/d')}"
    )
    st.plotly_chart(cluster_chart(filtered), width="stretch")
    st.dataframe(
        filtered[["cluster_label", "cluster_keywords", "title", "source", "semantic_score", "similar_articles"]].sort_values("cluster_label"),
        width="stretch",
        hide_index=True,
    )

with tabs[2]:
    render_alerts(alerts)

with tabs[3]:
    selected_title = st.selectbox("Vista de noticia individual", filtered["title"].tolist())
    selected = filtered[filtered["title"] == selected_title].iloc[0]
    st.markdown(f"### [{selected['title']}]({selected['url']})")
    st.write(selected.get("summary", ""))
    st.info(f"Explicacion: {selected.get('analysis_reason', '')}")
    st.caption(f"Metodo: {selected.get('analysis_method', '')} · Cluster: {selected.get('cluster_label', '')} · Keywords: {selected.get('cluster_keywords', '')}")
    render_news_list(filtered.sort_values("risk_score", ascending=False))

with tabs[4]:
    st.subheader("Consulta el snapshot con lenguaje natural")
    st.caption("El asistente convierte la pregunta en un plan controlado, calcula sobre el dataset y muestra la evidencia usada.")
    suggested = st.selectbox(
        "Pregunta sugerida",
        [
            "Selecciona una pregunta...",
            "¿Qué fuente tiene mayor riesgo promedio?",
            "¿Qué temas emergen entre las fuentes?",
            "¿Cuántas noticias críticas hay?",
        ],
    )
    if suggested != "Selecciona una pregunta..." and not st.session_state.get("assistant_question", ""):
        st.session_state["assistant_question"] = suggested
    question = st.text_input(
        "Pregunta",
        placeholder="Ej.: ¿Qué fuente tiene mayor riesgo promedio?",
        key="assistant_question",
    )
    if suggested != "Selecciona una pregunta..." and not question:
        question = suggested
    ask = st.button("Consultar datos", type="primary", disabled=not bool(question.strip()))
    if ask:
        with st.spinner("Preparando respuesta basada en los datos..."):
            st.session_state["assistant_response"] = answer_data_question(
                filtered,
                question,
                prefer_groq=use_groq,
                allow_ollama=allow_ollama,
            )
    response = st.session_state.get("assistant_response")
    if response:
        st.success(response.answer)
        st.caption(f"Metodo: {response.method}")
        if not response.evidence.empty:
            st.dataframe(response.evidence, width="stretch", hide_index=True)
        with st.expander("Ver plan y trazabilidad de la consulta"):
            st.json(response.plan)
            for line in response.trace:
                st.write(line)

with tabs[5]:
    st.dataframe(result.source_coverage, width="stretch", hide_index=True)
    st.dataframe(source_status(filtered), width="stretch", hide_index=True)
    audit_path = Path(__file__).resolve().parent / "data" / "powerbi" / "DimSource.csv"
    if audit_path.exists():
        audit_columns = ["source_key", "source", "audit_score", "recommendation", "final_selection", "final_selection_reason"]
        audit_frame = pd.read_csv(audit_path)
        st.subheader("Decisión de fuentes")
        st.dataframe(audit_frame[[column for column in audit_columns if column in audit_frame]], width="stretch", hide_index=True)
    st.dataframe(filtered[["source", "extraction_method", "analysis_method", "category", "sentiment", "criticality", "alert_priority", "risk_score"]], width="stretch", hide_index=True)

with tabs[6]:
    st.subheader("Corridas publicadas")
    runs_path = Path(__file__).resolve().parent / "data" / "powerbi" / "DimRun.csv"
    coverage_path = Path(__file__).resolve().parent / "data" / "powerbi" / "FactSourceRun.csv"
    if runs_path.exists():
        runs = pd.read_csv(runs_path)
        st.dataframe(runs.sort_values("generated_at_utc", ascending=False), width="stretch", hide_index=True)
        latest = runs.loc[runs["is_latest_published"].astype(str).str.lower().eq("true")]
        if not latest.empty:
            st.info(f"El corte más reciente publicado es {latest.iloc[0]['pipeline_run_id']}. Power BI consume este historial como snapshot; no ejecuta Scrapy automáticamente.")
    if coverage_path.exists():
        history_coverage = pd.read_csv(coverage_path)
        st.subheader("Frescura por fuente y corrida")
        st.dataframe(history_coverage.sort_values(["pipeline_run_id", "source_key"]), width="stretch", hide_index=True)
    else:
        st.info("Todavía no existe historial publicado.")

with tabs[7]:
    st.caption(f"Run ID: {result.run_id} · modo: {result.mode} · estado: {'publicable' if result.validation.get('publishable') else 'requiere revisión'}")
    render_trace(result.trace)
