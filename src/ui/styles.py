"""Tema Midnight Luxury Newsroom."""

import streamlit as st


def apply_theme() -> None:
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Newsreader:opsz,wght@6..72,700&display=swap');
:root {
  --slate-950:#020617; --slate-900:#0F172A; --slate-800:#1E293B;
  --sky:#38BDF8; --amber:#F59E0B; --rose:#F43F5E; --emerald:#22C55E;
}
html, body, [class*="css"] { font-family: 'Manrope', sans-serif; }
.stApp {
  background: linear-gradient(135deg, #020617 0%, #0F172A 55%, #111827 100%);
  color: #E2E8F0;
}
.block-container { max-width: 1320px; padding-top: 2rem; padding-bottom: 3rem; }
h1, h2, h3 { color:#F8FAFC; letter-spacing:0; }
h1 { font-family:'Newsreader', serif; font-size:2.8rem !important; line-height:1.05 !important; }
section[data-testid="stSidebar"] { background:rgba(15,23,42,.96); border-right:1px solid rgba(148,163,184,.18); }
div[data-testid="stMetric"], div[data-testid="stExpander"], div[data-testid="stDataFrame"], .stAlert {
  background:rgba(30,41,59,.72) !important; border:1px solid rgba(148,163,184,.18) !important; border-radius:8px !important;
}
div[data-testid="stMetric"] { padding:1rem; }
.hero-panel {
  border:1px solid rgba(56,189,248,.26); border-radius:8px; padding:1.2rem 1.35rem;
  background:linear-gradient(135deg, rgba(15,23,42,.96), rgba(30,41,59,.62));
}
.eyebrow { color:#38BDF8; font-size:.76rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase; }
.subtle { color:#CBD5E1; max-width:860px; }
.pill { display:inline-flex; border:1px solid rgba(56,189,248,.35); border-radius:999px; padding:.35rem .7rem; margin-right:.4rem; color:#BAE6FD; background:rgba(14,165,233,.12); font-weight:700; font-size:.82rem; }
.card { border:1px solid rgba(148,163,184,.18); border-radius:8px; background:rgba(15,23,42,.70); padding:1rem; margin-bottom:.75rem; }
.alert-card { border-left:3px solid #F43F5E; background:rgba(127,29,29,.24); }
.meta { color:#94A3B8; font-size:.84rem; margin-top:.35rem; }
a { color:#BAE6FD !important; text-decoration:none; }
.stButton>button { background:#0284C7; color:white; border:0; border-radius:7px; font-weight:800; }
</style>
        """,
        unsafe_allow_html=True,
    )
