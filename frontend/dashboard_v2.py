import streamlit as st
import requests, random, time
import pandas as pd
from datetime import datetime

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="IDS SOC Dashboard", layout="wide")

# ---------- CUSTOM CSS ----------
st.markdown("""
    <style>
        body {
            background-color: #0e1116;
            color: #ffffff;
        }
        .metric-card {
            background: linear-gradient(135deg, #1f2937, #111827);
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            box-shadow: 0 0 15px rgba(0,0,0,0.4);
        }
        .title {
            font-size: 32px;
            font-weight: bold;
            color: #00ffd5;
        }
        .subtitle {
            font-size: 14px;
            color: #9ca3af;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">🛡️ IDS LEVEL 2 - SOC Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Real-Time Intrusion Detection Monitoring System</div>', unsafe_allow_html=True)

# ---------- SESSION STATE WITH DEFAULT DATA ----------
if "logs" not in st.session_state or len(st.session_state.logs) == 0:
    st.session_state.logs = [
        {"time": "10:01:12", "attack": "Normal"},
        {"time": "10:01:15", "attack": "DDoS"},
        {"time": "10:01:18", "attack": "Port Scan"},
        {"time": "10:01:22", "attack": "Normal"},
        {"time": "10:01:25", "attack": "Brute Force"},
        {"time": "10:01:30", "attack": "SQL Injection"}
    ]

# ---------- DETECT ----------
def detect():
    features = [random.random() for _ in range(20)]
    try:
        res = requests.post("http://127.0.0.1:8000/detect", json={"features":features})
        result = res.json()["prediction"]
    except:
        result = "Error"

    st.session_state.logs.insert(0,{
        "time": datetime.now().strftime("%H:%M:%S"),
        "attack": result
    })

# ---------- TABS ----------
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard","📡 Live","📁 Logs","📈 Analytics"])

# ---------- DASHBOARD ----------
with tab1:
    col1,col2,col3 = st.columns(3)

    total=len(st.session_state.logs)
    attacks=sum(1 for x in st.session_state.logs if x["attack"]!="Normal")

    with col1:
        st.markdown(f'<div class="metric-card"><h3>Traffic</h3><h1>{total}</h1></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h3>Threats</h3><h1>{attacks}</h1></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><h3>Status</h3><h1>ACTIVE</h1></div>', unsafe_allow_html=True)

    st.markdown("---")

    if st.button("🚀 Start Live Detection"):
        progress = st.progress(0)
        for i in range(30):
            detect()
            progress.progress((i+1)/30)
            time.sleep(0.2)
        st.success("Detection Completed")

# ---------- LIVE ----------
with tab2:
    st.subheader("🔴 Live Threat Feed")
    for log in st.session_state.logs[:10]:
        if log["attack"]!="Normal":
            st.error(f"⚠️ {log['time']} → {log['attack']}")
        else:
            st.success(f"✅ {log['time']} → Normal")

# ---------- LOGS ----------
with tab3:
    st.subheader("📁 Full Logs")
    st.dataframe(pd.DataFrame(st.session_state.logs))

# ---------- ANALYTICS ----------
with tab4:
    st.subheader("📈 Threat Analytics")

    if st.session_state.logs:
        df = pd.DataFrame(st.session_state.logs)
        df["value"] = [1 if x!="Normal" else 0 for x in df["attack"]]

        st.markdown("### Attack Timeline")
        st.line_chart(df["value"])

        st.markdown("### Attack Distribution")
        st.bar_chart(df["attack"].value_counts())

        st.markdown("### Summary Insights")
        st.info(f"Total Events: {len(df)} | Threat Ratio: {round(df['value'].mean()*100,2)}%")
    else:
        st.info("Run detection first")