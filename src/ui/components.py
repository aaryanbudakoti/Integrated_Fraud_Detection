from pathlib import Path
import streamlit as st
from PIL import Image

def render_header():
    st.markdown("""
    <div class="top-header">
      <div class="eyebrow">AI / CYBERSECURITY / FINTECH · INVESTIGATOR WORKSTATION</div>
      <h1>Integrated Fraud Investigation System</h1>
      <div>One case. Every signal. Clearer action.</div>
    </div>
    """, unsafe_allow_html=True)

def render_case_sidebar():
    st.markdown("### Cases")
    st.caption("Sample workspace")
    if st.button("2041  ·  High", use_container_width=True, type="primary"):
        return "load_sample"
    st.button("2040  ·  Low", use_container_width=True, disabled=True)
    st.button("2039  ·  Medium", use_container_width=True, disabled=True)
    st.divider()
    st.caption("System")
    st.write("Document → Transaction → Graph → RAG")
    return None

def render_empty_state():
    st.markdown("""
    <div class="evidence-card" style="padding:3rem; text-align:center;">
      <div style="font-family:IBM Plex Sans Condensed;font-size:2rem;font-weight:700;">
        START INVESTIGATION
      </div>
      <p>Load the synthetic sample case to inspect the complete pipeline.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Load Sample Case 2041", type="primary"):
        st.session_state.orchestrator = st.session_state.get("orchestrator")
        if st.session_state.orchestrator:
            st.session_state.case = st.session_state.orchestrator.load_sample_case()
            st.rerun()

def render_document_panel(case):
    doc = case.get("document", {})
    left, right = st.columns([2.1, 1])
    with left:
        st.markdown("### Document evidence")
        if doc.get("image_path") and Path(doc["image_path"]).exists():
            image = Image.open(doc["image_path"])
            st.image(image, use_container_width=True, caption="Original document · SAMPLE CASE")
        else:
            st.info("No document image is available.")
        if doc.get("ela_path") and Path(doc["ela_path"]).exists():
            st.image(doc["ela_path"], use_container_width=True, caption="ELA evidence")
        st.caption("ELA highlights recompression differences; it is evidence, not proof of forgery.")
    with right:
        st.markdown("### Forgery assessment")
        p = doc.get("probability")
        st.markdown(f'<div class="score rose">{p if p is not None else "—"}</div>', unsafe_allow_html=True)
        st.caption("Forgery probability · model/demo output")
        for evidence in doc.get("evidence", []):
            st.markdown(f'<div><span class="pin">•</span>{evidence}</div>', unsafe_allow_html=True)

def render_transaction_panel(case):
    tx = case.get("transaction", {})
    graph = case.get("graph", {})
    left, right = st.columns([1, 1.3])
    with left:
        st.markdown("### Fraud assessment")
        st.markdown(f'<div class="score rose">{tx.get("probability","—")}</div>', unsafe_allow_html=True)
        st.caption("Fraud probability · model/demo output")
        st.markdown("### What drove it")
        for name, value in tx.get("shap", []):
            st.write(f"**{name}**  `{value:+.3f}`")
    with right:
        st.markdown("### Relationship signal")
        st.metric("Connected accounts", graph.get("connected_accounts", "—"))
        st.metric("Shared neighbours", graph.get("shared_neighbours", "—"))
        st.write("Community:", graph.get("community", "—"))
        st.caption("Graph features are lightweight NetworkX-derived signals.")

def render_rag_panel(case, orchestrator):
    st.markdown("### Investigation copilot")
    query = st.text_input(
        "Ask about this case",
        value="What evidence should an investigator review for this case?",
    )
    if st.button("Retrieve evidence and answer", type="primary"):
        result = orchestrator.ask_case(query, case)
        st.session_state.rag_result = result
    result = st.session_state.get("rag_result")
    if result:
        st.markdown("#### Answer")
        st.write(result["answer"])
        st.markdown("#### Retrieved sources")
        for src in result.get("sources", []):
            st.markdown(
                f'<div class="source"><b>{src.get("title","Untitled")}</b><br>'
                f'{src.get("snippet","")}</div>',
                unsafe_allow_html=True,
            )
    else:
        st.info("Ask a question to retrieve the local knowledge base.")

def render_report_panel(case):
    st.markdown("### Investigation report")
    st.markdown("This report is a structured summary of available evidence.")
    doc = case.get("document", {})
    tx = case.get("transaction", {})
    graph = case.get("graph", {})
    rag = st.session_state.get("rag_result", {})
    st.markdown(f"""
    **Case:** {case.get("case_id")}

    **Document assessment:** {doc.get("probability","—")}

    **Transaction assessment:** {tx.get("probability","—")}

    **Connected accounts:** {graph.get("connected_accounts","—")}

    **Regulatory context:** {rag.get("answer","No copilot response generated.")}
    """)
    st.download_button(
        "Download report as TXT",
        data=_report_text(case, rag),
        file_name=f"case_{case.get('case_id','unknown')}_report.txt",
        mime="text/plain",
    )

def _report_text(case, rag):
    doc = case.get("document", {})
    tx = case.get("transaction", {})
    graph = case.get("graph", {})
    return f"""INTEGRATED FRAUD INVESTIGATION REPORT

Case: {case.get('case_id')}

DOCUMENT ASSESSMENT
Forgery probability: {doc.get('probability','—')}
Evidence:
- """ + "\n- ".join(doc.get("evidence", [])) + f"""

TRANSACTION ASSESSMENT
Fraud probability: {tx.get('probability','—')}

GRAPH ASSESSMENT
Connected accounts: {graph.get('connected_accounts','—')}
Shared neighbours: {graph.get('shared_neighbours','—')}
Community: {graph.get('community','—')}

REGULATORY / INVESTIGATION CONTEXT
{rag.get('answer','No response generated.')}

NOTE
This prototype is decision support. Model outputs and retrieved sources must be independently reviewed by an investigator.
"""
