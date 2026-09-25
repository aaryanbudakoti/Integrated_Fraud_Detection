from pathlib import Path
import streamlit as st

from src.case.orchestrator import CaseOrchestrator
from src.utils.config import load_config
from src.ui.styles import inject_css
from src.ui.components import (
    render_header, render_empty_state, render_case_sidebar,
    render_document_panel, render_transaction_panel,
    render_rag_panel, render_report_panel
)

st.set_page_config(
    page_title="Integrated Fraud Investigation",
    page_icon="◎",
    layout="wide",
    initial_sidebar_state="expanded",
)

cfg = load_config()
inject_css()
render_header()

if "case" not in st.session_state:
    st.session_state.case = None
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = CaseOrchestrator(cfg)

with st.sidebar:
    action = render_case_sidebar()

if action == "load_sample":
    try:
        st.session_state.case = st.session_state.orchestrator.load_sample_case()
        st.rerun()
    except Exception as exc:
        st.error(f"Could not load sample case: {exc}")

if st.session_state.case is None:
    render_empty_state()
    st.stop()

case = st.session_state.case

st.markdown(
    f'<div class="case-strip"><span>CASE {case["case_id"]}</span>'
    f'<span class="badge">SAMPLE CASE</span>'
    f'<span class="muted">Evidence-first investigation view</span></div>',
    unsafe_allow_html=True,
)

tabs = st.tabs(["Summary", "Document", "Transaction", "Copilot", "Report"])

with tabs[0]:
    c1, c2, c3 = st.columns(3)
    doc = case.get("document", {})
    tx = case.get("transaction", {})
    graph = case.get("graph", {})
    c1.metric("Forgery probability", doc.get("probability", "—"))
    c2.metric("Fraud risk", tx.get("probability", "—"))
    c3.metric("Graph relationships", graph.get("connected_accounts", "—"))
    st.markdown("### Case evidence")
    st.info(case.get("summary", "No case summary available."))
    st.markdown("### Evidence status")
    for item in case.get("evidence_status", []):
        st.write(f"• {item}")

with tabs[1]:
    render_document_panel(case)

with tabs[2]:
    render_transaction_panel(case)

with tabs[3]:
    render_rag_panel(case, st.session_state.orchestrator)

with tabs[4]:
    render_report_panel(case)
