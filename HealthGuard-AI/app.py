import os, re, json
from datetime import datetime
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from src.analyzer import analyze_claim
from src.factcheck import search_fact_checks

load_dotenv()
st.set_page_config(page_title="HealthGuard AI", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:linear-gradient(135deg,#071827 0%,#0b2132 55%,#102d3c 100%); color:#edf7fa;}
[data-testid="stSidebar"] {background:#091b2a;border-right:1px solid #1e4052;}
.hero {padding:28px 30px;border:1px solid #245165;border-radius:22px;background:linear-gradient(120deg,#102f42,#124b58);margin-bottom:22px;}
.hero h1 {font-family:Manrope,sans-serif;font-size:34px;color:#f4fbff;margin:0;}
.hero p {color:#b7d4df;margin:8px 0 0 0;font-size:15px;}
.metric {background:#102b3c;border:1px solid #20485b;border-radius:16px;padding:17px 19px;}
.metric .k {color:#9dbbc8;font-size:12px;text-transform:uppercase;letter-spacing:1px;}
.metric .v {font-family:Manrope,sans-serif;font-size:28px;font-weight:800;color:#f3fbff;margin-top:4px;}
.panel {background:#0d2637;border:1px solid #1d4558;border-radius:18px;padding:20px;margin:10px 0;}
.smallmuted {color:#9bb7c4;font-size:13px;}
.pill {display:inline-block;padding:5px 11px;border-radius:20px;background:#173f4e;color:#83e3d4;font-size:12px;font-weight:700;}
div.stButton > button {border-radius:11px;border:0;background:linear-gradient(90deg,#11a99a,#26c5ad);color:#06222c;font-weight:700;padding:10px 18px;}
div.stButton > button:hover {background:#55ddc5;color:#06222c;}
h2,h3 {font-family:Manrope,sans-serif;color:#eaf7fb;}
[data-testid="stMetric"] {background:#102b3c;padding:14px;border-radius:14px;border:1px solid #20485b;}
hr {border-color:#244657;}
</style>
""", unsafe_allow_html=True)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
HISTORY_FILE = DATA_DIR / "history.json"

def load_history():
    if HISTORY_FILE.exists():
        try: return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception: return []
    return []

def save_history(items):
    HISTORY_FILE.write_text(json.dumps(items[-200:], indent=2, ensure_ascii=False), encoding="utf-8")

if "history" not in st.session_state:
    st.session_state.history = load_history()
if "latest" not in st.session_state:
    st.session_state.latest = None

with st.sidebar:
    st.markdown("## 🛡️ HealthGuard")
    st.caption("AI-powered medical misinformation screening")
    page = st.radio("NAVIGATION", ["Overview", "Claim Analyzer", "Analysis History", "Insights & Analytics", "About Project"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown('<span class="pill">DEMO MODE • LOCAL APP</span>', unsafe_allow_html=True)
    st.caption("This tool is educational and is not a medical diagnosis or a substitute for professional advice.")
    st.caption("© HealthGuard-AI")

if page == "Overview":
    st.markdown('<div class="hero"><span class="pill">TRUST • VERIFY • PROTECT</span><h1>HealthGuard-AI</h1><p>Your intelligent workspace for screening medical claims and understanding health misinformation.</p></div>', unsafe_allow_html=True)
    total = len(st.session_state.history)
    flagged = sum(1 for x in st.session_state.history if x.get("label") == "Potentially Misleading")
    reliable = sum(1 for x in st.session_state.history if x.get("label") == "More Likely Reliable")
    c1,c2,c3,c4 = st.columns(4)
    for col, title, value in [(c1,"Claims Analysed",total),(c2,"Flagged for Review",flagged),(c3,"Likely Reliable",reliable),(c4,"Languages","Multi-input")]:
        with col: st.markdown(f'<div class="metric"><div class="k">{title}</div><div class="v">{value}</div></div>',unsafe_allow_html=True)
    st.markdown("### Start analysing")
    a,b = st.columns([1.25,1])
    with a:
        st.markdown('<div class="panel"><h3>🔎 Medical claim screening</h3><p class="smallmuted">Paste a health claim, social post, headline or short article. HealthGuard checks for risk signals and gives you a transparent explanation.</p></div>',unsafe_allow_html=True)
        if st.button("Open Claim Analyzer", use_container_width=True):
            st.session_state.nav_to_analyzer = True
            st.rerun()
    with b:
        st.markdown('<div class="panel"><h3>🧠 How it works</h3><p>01 · Text input<br>02 · Text preprocessing<br>03 · Risk-signal screening<br>04 · Explanation and confidence indicator<br>05 · Optional external fact-check search</p></div>',unsafe_allow_html=True)
    st.markdown("### Recent activity")
    if st.session_state.history:
        recent = pd.DataFrame(st.session_state.history[-5:][::-1])[["date","claim","label"]]
        st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.info("No analyses yet. Open Claim Analyzer to run your first screening.")

elif page == "Claim Analyzer" or st.session_state.pop("nav_to_analyzer", False):
    st.markdown('<div class="hero"><span class="pill">AI CLAIM SCREENING</span><h1>Analyse a medical claim</h1><p>Check a claim, review risk signals, and explore available fact-check references.</p></div>',unsafe_allow_html=True)
    with st.form("claim_form"):
        claim = st.text_area("Paste your medical claim", height=160, placeholder="Example: Drinking a special herbal mixture cures diabetes permanently...")
        col1,col2 = st.columns([1,1])
        with col1: language = st.selectbox("Claim language", ["Auto-detect / mixed","English","Hindi","Marathi","Spanish","French","Other"])
        with col2: include_factcheck = st.checkbox("Search Google Fact Check (requires API key)", value=False)
        submitted = st.form_submit_button("🛡️ Analyse Claim", use_container_width=True)
    if submitted:
        if len(claim.strip()) < 15:
            st.error("Please enter a little more text (at least 15 characters) so it can be screened.")
        else:
            result = analyze_claim(claim, language)
            result["claim"] = claim.strip()
            result["date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
            st.session_state.latest = result
            st.session_state.history.append(result)
            save_history(st.session_state.history)
            st.rerun()
    result = st.session_state.latest
    if result:
        st.markdown("---")
        st.markdown("### Screening result")
        color = "#ffb86b" if result["label"] == "Potentially Misleading" else "#6fe0c1"
        st.markdown(f'<div class="panel"><div class="smallmuted">SCREENING OUTCOME</div><h2 style="color:{color};margin:5px 0">{result["label"]}</h2><p>{result["summary"]}</p></div>',unsafe_allow_html=True)
        c1,c2,c3 = st.columns(3)
        c1.metric("Risk indicator", f'{result["risk_score"]}/100')
        c2.metric("Screening confidence", f'{result["confidence"]}%')
        c3.metric("Text length", f'{len(result["claim"].split())} words')
        st.progress(result["risk_score"]/100, text="Potential misinformation risk indicator (heuristic demo)")
        st.markdown("### Why was this flagged?")
        for reason in result["reasons"]:
            st.markdown(f"- {reason}")
        st.markdown("### Key phrases detected")
        st.write(", ".join(result["signals"]) if result["signals"] else "No predefined high-risk phrases were detected.")
        st.warning("This is a transparent rule-based demonstration, not a validated medical AI model. A low risk score does not prove a claim is true.")
        if include_factcheck:
            with st.spinner("Searching available fact-check references..."):
                matches, message = search_fact_checks(claim)
            st.markdown("### External fact-check references")
            if matches:
                for m in matches:
                    st.markdown(f"**{m.get('publisher','Fact-check publisher')}** — {m.get('text','No claim text')}")
                    if m.get("url"): st.markdown(f"[Open fact-check article]({m['url']})")
                    st.caption(m.get("rating","Rating not supplied"))
            else: st.info(message)
        report = pd.DataFrame([{"Claim":result["claim"],"Outcome":result["label"],"Risk indicator":result["risk_score"],"Confidence":result["confidence"],"Reasons":"; ".join(result["reasons"]),"Date":result["date"]}])
        st.download_button("⬇️ Download screening report (CSV)", report.to_csv(index=False).encode("utf-8"), "healthguard_report.csv", "text/csv")
    else:
        st.markdown('<div class="panel"><h3>Ready when you are</h3><p class="smallmuted">Your analysis will appear here with an outcome, risk indicator, detected phrases and an explanation.</p></div>',unsafe_allow_html=True)

elif page == "Analysis History":
    st.markdown('<div class="hero"><span class="pill">YOUR WORKSPACE</span><h1>Analysis History</h1><p>Review previous claim screenings saved on this device.</p></div>',unsafe_allow_html=True)
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        show = df[["date","claim","label","risk_score","confidence"]].rename(columns={"date":"Date","claim":"Claim","label":"Outcome","risk_score":"Risk","confidence":"Confidence"})
        st.dataframe(show.sort_values("Date",ascending=False),use_container_width=True,hide_index=True)
        st.download_button("⬇️ Export history CSV",show.to_csv(index=False).encode("utf-8"),"healthguard_history.csv","text/csv")
        if st.button("Clear local history"):
            st.session_state.history=[]
            save_history([])
            st.session_state.latest=None
            st.rerun()
    else: st.info("Your analysis history is empty.")

elif page == "Insights & Analytics":
    st.markdown('<div class="hero"><span class="pill">PROJECT INSIGHTS</span><h1>Insights & Analytics</h1><p>Understand the screening activity recorded in this session.</p></div>',unsafe_allow_html=True)
    if st.session_state.history:
        df=pd.DataFrame(st.session_state.history)
        counts=df["label"].value_counts().rename_axis("Outcome").reset_index(name="Count")
        c1,c2=st.columns(2)
        with c1: st.plotly_chart(px.pie(counts,names="Outcome",values="Count",hole=.55,title="Screening outcomes",template="plotly_dark"),use_container_width=True)
        with c2: st.plotly_chart(px.histogram(df,x="risk_score",nbins=10,title="Risk indicator distribution",template="plotly_dark"),use_container_width=True)
        st.metric("Average risk indicator",f'{df["risk_score"].mean():.1f}/100')
    else: st.info("Run a few analyses to populate your analytics dashboard.")

else:
    st.markdown('<div class="hero"><span class="pill">ABOUT THE PROJECT</span><h1>HealthGuard-AI</h1><p>Medical misinformation detection using NLP concepts and explainable screening.</p></div>',unsafe_allow_html=True)
    st.markdown("### Problem statement")
    st.write("Medical misinformation can encourage unsafe treatments, create unnecessary fear, and reduce trust in evidence-based healthcare. HealthGuard-AI is designed as an educational prototype to help users pause, inspect claims, and seek credible verification.")
    st.markdown("### Proposed architecture")
    st.markdown("**User input → Preprocessing → NLP / classification layer → Explainability → Fact-check references → Result**")
    st.markdown("### Planned advanced model components")
    st.write("The project guide proposes BERT, RoBERTa, multilingual BERT (mBERT), PyTorch, LIME, and Google Fact Check integration. This deliverable currently includes a working rule-based demo and optional fact-check API connector. The transformer training pipeline and LIME model explanations require labelled datasets and trained model checkpoints before they can be represented as active features.")
    st.markdown("### Safety notice")
    st.warning("HealthGuard-AI is an educational misinformation-screening prototype. It does not diagnose, prescribe, or establish medical truth. Always verify health claims with qualified healthcare professionals and trusted public-health sources.")
    st.markdown("### Technology")
    st.write("Python · Streamlit · Pandas · Plotly · Requests · python-dotenv")
