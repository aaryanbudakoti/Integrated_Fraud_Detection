import streamlit as st

def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@500;600;700&display=swap');

    :root {
      --slate:#2C3640;
      --film:#3D4954;
      --paper:#ECEEF0;
      --amber:#F0A93A;
      --rose:#D9436B;
      --teal:#3FB8A5;
    }

    html, body, [class*="css"] {
      font-family: "IBM Plex Sans", sans-serif;
    }

    h1,h2,h3,h4,.metric-label,.case-strip {
      font-family: "IBM Plex Sans Condensed", sans-serif !important;
    }

    .stApp {
      background: #ECEEF0;
      color: #2C3640;
    }

    [data-testid="stSidebar"] {
      background: #2C3640;
    }

    [data-testid="stSidebar"] * {
      color: #ECEEF0;
    }

    .top-header {
      border-bottom: 2px solid #3D4954;
      padding: 0.35rem 0 0.8rem 0;
      margin-bottom: 1rem;
    }

    .top-header .eyebrow {
      font-size: 0.75rem;
      letter-spacing: .14em;
      text-transform: uppercase;
      color: #3D4954;
    }

    .top-header h1 {
      margin: 0;
      font-size: 2rem;
      color: #2C3640;
    }

    .case-strip {
      background: #3D4954;
      color: #ECEEF0;
      padding: .7rem 1rem;
      display: flex;
      gap: 1rem;
      align-items: center;
      border-radius: 4px;
      margin-bottom: 1rem;
      font-weight: 600;
      letter-spacing: .04em;
    }

    .badge {
      background: #F0A93A;
      color: #2C3640;
      padding: .2rem .5rem;
      border-radius: 3px;
      font-size: .72rem;
    }

    .muted { opacity: .75; font-weight: 400; }

    .evidence-card {
      background: white;
      border: 1px solid #cbd1d6;
      border-radius: 5px;
      padding: 1rem;
      margin-bottom: 1rem;
    }

    .score {
      font-family: "IBM Plex Sans Condensed";
      font-size: 2.3rem;
      font-weight: 700;
    }

    .score.rose { color: #D9436B; }
    .score.teal { color: #3FB8A5; }

    .pin {
      display: inline-flex;
      align-items:center;
      justify-content:center;
      width: 22px;
      height: 22px;
      border-radius:50%;
      background:#D9436B;
      color:white;
      font-weight:700;
      margin-right:.4rem;
    }

    .source {
      border-left: 3px solid #3FB8A5;
      padding-left: .7rem;
      margin: .6rem 0;
    }

    .stepper {
      display:flex;
      gap:0;
      align-items:center;
      margin: 1rem 0;
    }

    .step {
      background:#3D4954;
      color:#ECEEF0;
      padding:.45rem .7rem;
      font-size:.8rem;
      position:relative;
    }

    .step.done { background:#3FB8A5; color:#14302b; }
    .step.active { background:#F0A93A; color:#2C3640; }

    div[data-testid="stMetric"] {
      background:white;
      border:1px solid #cbd1d6;
      border-radius:5px;
      padding:.7rem;
    }

    button[kind="primary"] {
      background:#F0A93A;
      color:#2C3640;
      border:0;
    }
    </style>
    """, unsafe_allow_html=True)
