"""Componentes visuales reutilizables."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st


def hero(mode: str, analysis_mode: str) -> None:
    st.markdown(
        f"""
<div class="hero-panel">
  <div class="eyebrow">Panama News Intelligence Semestral</div>
  <h1>Monitoreo ejecutivo de noticias panamenas</h1>
  <p class="subtle">Scraping especifico con Scrapy, seleccion de fuentes auditada, Groq como LLM principal y NLP semantico para detectar riesgo, clusters y cobertura similar entre medios.</p>
  <span class="pill">Modo: {html.escape(mode)}</span>
  <span class="pill">Analisis: {html.escape(analysis_mode)}</span>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_alerts(alerts: list[dict]) -> None:
    if not alerts:
        st.success("Sin alertas criticas con los filtros actuales.")
        return
    for alert in alerts:
        st.markdown(
            f"""
<div class="card alert-card">
  <strong><a href="{html.escape(str(alert.get('url', '')))}" target="_blank">{html.escape(str(alert.get('title', '')))}</a></strong>
  <div class="meta">{html.escape(str(alert.get('source', '')))} · {html.escape(str(alert.get('category', '')))} · {html.escape(str(alert.get('alert_priority', 'informativa')))} · riesgo {html.escape(str(alert.get('risk_score', '')))}</div>
  <div class="meta">{html.escape(str(alert.get('reason', '')))}</div>
</div>
            """,
            unsafe_allow_html=True,
        )


def render_news_list(df: pd.DataFrame, limit: int = 12) -> None:
    for _, row in df.head(limit).iterrows():
        st.markdown(
            f"""
<div class="card">
  <strong><a href="{html.escape(str(row.get('url', '')))}" target="_blank">{html.escape(str(row.get('title', '')))}</a></strong>
  <div class="meta">{html.escape(str(row.get('source', '')))} · {html.escape(str(row.get('category', '')))} · {html.escape(str(row.get('sentiment', '')))} · riesgo {html.escape(str(row.get('risk_score', '')))}</div>
  <p>{html.escape(str(row.get('summary', '')))}</p>
  <div class="meta">Cluster: {html.escape(str(row.get('cluster_label', '')))} · similares: {html.escape(str(row.get('similar_articles', '')))}</div>
</div>
            """,
            unsafe_allow_html=True,
        )


def render_trace(trace: list[str]) -> None:
    for step in trace:
        st.code(step, language="text")
