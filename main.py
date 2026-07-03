"""Dashboard Streamlit de la version semestral."""

from __future__ import annotations

import pandas as pd
import plotly.io as pio
import streamlit as st

from src.analysis.alerts import build_alerts, source_status
from src.charts import cluster_chart, emerging_topics, risk_by_source, sentiment_matrix
from src.ingestion.sources import APPROVED_SOURCES, DEFAULT_SOURCE_KEYS
from src.pipeline import run_pipeline
from src.ui.components import hero, render_alerts, render_news_list, render_trace
from src.ui.styles import apply_theme


st.set_page_config(page_title="Panama News Intelligence Semestral", page_icon="PN", layout="wide")
pio.templates.default = "plotly_dark"
apply_theme()


with st.sidebar:
    st.header("Control de demo")
    demo_offline = st.toggle("Modo demo/offline transparente", value=True)
    selected_sources = st.multiselect(
        "Fuentes aprobadas",
        options=list(DEFAULT_SOURCE_KEYS),
        default=list(DEFAULT_SOURCE_KEYS),
        format_func=lambda key: APPROVED_SOURCES[key].name,
    )
    limit_per_source = st.slider("URLs por fuente", 3, 25, 10)
    use_groq = st.toggle("Groq principal", value=True)
    allow_ollama = st.toggle("Ollama fallback", value=True)
    run_button = st.button("Ejecutar monitoreo", type="primary", width="stretch")
    reset_button = st.button("Limpiar resultado", width="stretch")
    st.caption("Live scraping usa robots.txt, sitemaps auditados y spiders especificos. RSS no es fallback.")

if reset_button:
    st.session_state.pop("result", None)
    st.session_state.pop("last_config", None)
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
        }
        st.session_state.pop("result", None)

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

    st.session_state["result"] = run_pipeline(
        source_keys=list(config["sources"]),
        limit_per_source=config["limit_per_source"],
        demo_offline=config["demo_offline"],
        use_groq=config["use_groq"],
        allow_ollama=config["allow_ollama"],
        progress=update_execution_status,
    )
    progress_bar.progress(1.0)
    status_box.update(label="Monitoreo listo", state="complete", expanded=False)

if "result" not in st.session_state:
    hero("preparacion", "sin ejecutar")
    st.info("Configura la demo en la barra lateral y presiona Ejecutar monitoreo cuando estes listo.")

    mode_label = "demo/offline transparente" if demo_offline else "live scraping con Scrapy"
    provider_label = "Groq principal" if use_groq else "sin Groq"
    fallback_label = "Ollama fallback activo" if allow_ollama else "Ollama desactivado"
    selected_names = [APPROVED_SOURCES[key].name for key in selected_sources]

    summary_cols = st.columns(4)
    summary_cols[0].metric("Modo", mode_label)
    summary_cols[1].metric("Fuentes", len(selected_sources))
    summary_cols[2].metric("URLs/fuente", limit_per_source)
    summary_cols[3].metric("LLM", provider_label)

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

if df.empty:
    st.error("No hay datos disponibles. Activa modo demo/offline o revisa el trace del scraping vivo.")
    render_trace(result.trace)
    st.stop()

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
cols = st.columns(5)
cols[0].metric("Noticias", len(filtered))
cols[1].metric("Fuentes", filtered["source"].nunique())
cols[2].metric("Riesgo promedio", f"{filtered['risk_score'].mean():.1f}" if not filtered.empty else "0")
cols[3].metric("Alertas", len(alerts))
cols[4].metric("Duplicadas/similares", int(filtered.get("is_possible_duplicate", pd.Series(dtype=bool)).sum()))

if filtered.empty:
    st.warning("Los filtros actuales no dejan noticias para mostrar.")
    render_trace(result.trace)
    st.stop()

tabs = st.tabs(["Resumen", "Clusters", "Alertas", "Noticias", "Estado fuentes", "Trace Log"])

with tabs[0]:
    left, right = st.columns([1, 1])
    with left:
        st.plotly_chart(risk_by_source(filtered), width="stretch")
    with right:
        st.plotly_chart(emerging_topics(filtered), width="stretch")
    st.plotly_chart(sentiment_matrix(filtered), width="stretch")

with tabs[1]:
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
    st.dataframe(source_status(filtered), width="stretch", hide_index=True)
    st.dataframe(filtered[["source", "extraction_method", "analysis_method", "category", "sentiment", "criticality", "risk_score"]], width="stretch", hide_index=True)

with tabs[5]:
    render_trace(result.trace)
