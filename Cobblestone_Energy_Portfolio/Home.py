import os
import streamlit as st
from dotenv import load_dotenv

st.set_page_config(page_title="AETHER | Energy Intelligence", page_icon="⚡", layout="wide")
load_dotenv()
st.markdown("""
<style>
.stApp{background:linear-gradient(145deg,#080d16 0%,#0b1320 65%,#111c2b 100%);color:#e8eef7}
[data-testid="stMetric"]{background:#111a29;border:1px solid #233148;padding:16px;border-radius:12px}
[data-testid="stSidebar"]{background:#0d1522;border-right:1px solid #233148}
.block-container{padding-top:2rem;max-width:1600px}
.kicker{color:#8ea0b8;font-size:11px;letter-spacing:.18em;text-transform:uppercase}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="kicker">AETHER / ENERGY INTELLIGENCE PLATFORM</div>', unsafe_allow_html=True)
st.title("Energy Intelligence")
st.caption("Machine-learning energy forecasting and research over energy reports, with page citations.")

# Shows what is configured in .env (it does not test the connection)
model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
if not os.getenv("OPENAI_API_KEY"):
    mode = "Keyword search (no language model)"
elif "localhost" in os.getenv("OPENAI_BASE_URL", ""):
    mode = f"Local AI model set up: {model}"
else:
    mode = f"OpenAI API set up: {model}"
st.success(f"Research mode: {mode}")

a, b = st.columns(2)
with a:
    st.markdown("### ⚡ Forecasting & Model Lab")
    st.write("Explore historical electricity demand and renewable generation, compare machine-learning models with a seasonal baseline, inspect chronological backtests and download results.")
    st.page_link("pages/1_Forecasting.py", label="Open Forecasting", icon="📈")
with b:
    st.markdown("### ◈ Market Intelligence")
    st.write("Upload energy reports, ask research questions and check the answers against cited source passages.")
    st.page_link("pages/2_Market_Intelligence.py", label="Open Market Intelligence", icon="🧠")
st.divider()
st.subheader("Platform components")
cols = st.columns(4)
titles = ["Data intelligence", "Forecast engine", "Evidence retrieval", "Research synthesis"]
descs = ["Hourly time series", "Baseline, ML and backtesting", "Document parsing and keyword search", "Optional AI answers with citations"]
for col, title, desc in zip(cols, titles, descs):
    with col:
        st.markdown(f"**{title}**")
        st.caption(desc)
st.info("Research and decision-support software only. It does not execute trades or provide investment recommendations. Check forecasts and answers against their data and sources.")