"""Graficos Plotly para monitoreo ejecutivo."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


SKY = "#38BDF8"
AMBER = "#F59E0B"
ROSE = "#F43F5E"
EMERALD = "#22C55E"


def style(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#E2E8F0"},
        margin={"l": 12, "r": 12, "t": 52, "b": 24},
        title_font={"size": 17, "color": "#F8FAFC"},
        legend={"orientation": "h"},
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,0.16)")
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.16)")
    return fig


def risk_by_source(df: pd.DataFrame) -> go.Figure:
    data = df.groupby("source", as_index=False)["risk_score"].mean() if not df.empty else pd.DataFrame(columns=["source", "risk_score"])
    return style(px.bar(data, x="source", y="risk_score", title="Indice de riesgo promedio por fuente", color_discrete_sequence=[ROSE]))


def sentiment_matrix(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return style(go.Figure().update_layout(title="Matriz fuente-categoria-sentimiento"))
    data = df.groupby(["source", "category", "sentiment"]).size().reset_index(name="noticias")
    fig = px.treemap(data, path=["source", "category", "sentiment"], values="noticias", title="Matriz fuente-categoria-sentimiento")
    return style(fig)


def cluster_chart(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return style(go.Figure().update_layout(title="Clusters tematicos"))
    data = df.groupby(["cluster_label", "cluster_keywords"], as_index=False).agg(noticias=("title", "count"), riesgo=("risk_score", "mean"))
    fig = px.scatter(data, x="noticias", y="riesgo", size="noticias", color="cluster_label", hover_data=["cluster_keywords"], title="Clusters tematicos")
    return style(fig)


def emerging_topics(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return style(go.Figure().update_layout(title="Temas emergentes"))
    terms = []
    for value in df.get("cluster_keywords", []):
        terms.extend([item.strip() for item in str(value).split(",") if item.strip()])
    data = pd.Series(terms).value_counts().head(10).reset_index()
    data.columns = ["tema", "menciones"]
    return style(px.bar(data, x="menciones", y="tema", orientation="h", title="Temas emergentes", color_discrete_sequence=[AMBER]))
