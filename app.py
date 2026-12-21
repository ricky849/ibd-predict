import streamlit as st
import pandas as pd
import numpy as np


st.set_page_config(page_title="IBD Predict", page_icon="🩺", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* Apply font to app container and text without breaking icon fonts */
    html, body, [data-testid="stAppViewContainer"], .stMarkdown, p, h1, h2, h3, [data-testid="stMetric"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Fix header spacing */
    h1 {
        padding-top: 1rem;
        padding-bottom: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

st.title("IBD Predict: Smartwatch Early-Warning System")
st.markdown(
    "Catching inflammatory flares using Apple Watch data (Resting Heart Rate, Heart Rate Variability, and Daily Step Count) and $Z$-score normalization."
)


@st.cache_data
def load_data():
    df = pd.read_csv("data/daily_features.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()


rhr_mean, rhr_std = df["rhr_7day_avg"].mean(), df["rhr_7day_avg"].std()
hrv_mean, hrv_std = df["hrv_7day_avg"].mean(), df["hrv_7day_avg"].std()
steps_mean, steps_std = df["total_steps"].mean(), df["total_steps"].std()


st.sidebar.header("Detection Parameters")
st.sidebar.markdown("Adjust statistical thresholds based on **Curtis et al. (2016)** $Z$-score normalization.")

z_thresh = st.sidebar.slider(
    "Z-Score Sensitivity Threshold",
    min_value=1.0,
    max_value=3.0,
    value=1.5,
    step=0.1,
    help="Flags days where Resting HR is >= +Z and HRV is <= -Z."
)

step_thresh = st.sidebar.slider(
    "Max Step Z-Score (Activity Gate)",
    min_value=0.0,
    max_value=1.5,
    value=0.5,
    step=0.1,
    help="Filters out days where step count exceeds this Z-score to rule out exercise-induced heart rate spikes."
)


st.subheader("Patient Baseline Health Metrics")
col1, col2, col3, col4 = st.columns(4)

col1.metric("Monitoring Period", f"{len(df)} Days", "Apple Watch Data")
col2.metric("Resting Heart Rate (μ)", f"{rhr_mean:.1f} BPM", f"± {rhr_std:.1f} BPM (1σ)")
col3.metric("Heart Rate Variability (μ)", f"{hrv_mean:.1f} ms", f"± {hrv_std:.1f} ms (1σ)")
col4.metric("Daily Activity (μ)", f"{steps_mean:,.0f} steps", f"± {steps_std:,.0f} steps (1σ)")

st.divider()


df_calc = df.copy()
df_calc["z_rhr"] = (df_calc["rhr_7day_avg"] - rhr_mean) / rhr_std
df_calc["z_hrv"] = (df_calc["hrv_7day_avg"] - hrv_mean) / hrv_std
df_calc["z_steps"] = (df_calc["total_steps"] - steps_mean) / steps_std


is_flare = (
    (df_calc["z_rhr"] >= z_thresh) &
    (df_calc["z_hrv"] <= -z_thresh) &
    (df_calc["z_steps"] <= step_thresh)
)

anomalies = df_calc[is_flare].copy()


st.subheader("Flare Detector")

alert_col1, alert_col2 = st.columns([1, 2])

with alert_col1:
    if len(anomalies) > 0:
        st.error(f"⚠️ **{len(anomalies)} Flare Warning Days Detected**")
        st.caption(f"Criteria: $Z_{{rhr}} \\ge +{z_thresh}$, $Z_{{hrv}} \\le -{z_thresh}$, $Z_{{steps}} \\le +{step_thresh}$")
    else:
        st.success("✅ **No Anomalies Detected**")
        st.caption("All physiological metrics are within personal baseline tolerance.")

with alert_col2:
    st.info(
    "**How this works:** We flag days where resting heart rate spiked and HRV crashed at the same time. "
    "The step-gate makes sure she wasn't just working out, so we only catch real internal inflammation (tachycardia)."
)


if len(anomalies) > 0:
    with st.expander(f"View Flagged Flare Dates ({len(anomalies)} days)", expanded=True):
        display_cols = ["date", "avg_rhr", "avg_hrv", "total_steps", "rhr_7day_avg", "hrv_7day_avg", "z_rhr", "z_hrv", "z_steps"]
        formatted_table = anomalies[display_cols].copy()
        formatted_table["date"] = formatted_table["date"].dt.strftime("%Y-%m-%d")
        
        
        formatted_table["avg_rhr"] = formatted_table["avg_rhr"].round(1)
        formatted_table["avg_hrv"] = formatted_table["avg_hrv"].round(1)
        formatted_table["rhr_7day_avg"] = formatted_table["rhr_7day_avg"].round(1)
        formatted_table["hrv_7day_avg"] = formatted_table["hrv_7day_avg"].round(1)
        formatted_table["z_rhr"] = formatted_table["z_rhr"].round(2)
        formatted_table["z_hrv"] = formatted_table["z_hrv"].round(2)
        formatted_table["z_steps"] = formatted_table["z_steps"].round(2)

        
        formatted_table = formatted_table.rename(columns={
            "date": "Date",
            "avg_rhr": "Daily RHR (BPM)",
            "avg_hrv": "Daily HRV (ms)",
            "total_steps": "Daily Steps",
            "rhr_7day_avg": "7-Day RHR (BPM)",
            "hrv_7day_avg": "7-Day HRV (ms)",
            "z_rhr": "Z-Score (RHR)",
            "z_hrv": "Z-Score (HRV)",
            "z_steps": "Z-Score (Steps)"
        })

        st.dataframe(formatted_table, use_container_width=True)


import plotly.graph_objects as go

st.divider()
st.subheader("Health Trends Over Time")

# PLOT 1: RESTING HEART RATE
fig_rhr = go.Figure()


fig_rhr.add_trace(go.Scatter(
    x=df_calc["date"], y=df_calc["rhr_7day_avg"],
    mode='lines', name='7-Day Avg RHR',
    line=dict(color='#1f77b4', width=2)
))


fig_rhr.add_hline(y=rhr_mean, line_dash="dash", line_color="gray", 
                  annotation_text=f"Baseline ({rhr_mean:.1f} BPM)")


if len(anomalies) > 0:
    fig_rhr.add_trace(go.Scatter(
        x=anomalies["date"], y=anomalies["rhr_7day_avg"],
        mode='markers', name='Flare Warning',
        marker=dict(color='red', size=10, symbol='circle')
    ))

fig_rhr.update_layout(
    title="Resting Heart Rate (BPM)",
    xaxis_title="Date",
    yaxis_title="BPM",
    height=400,
    template="plotly_white",
    hovermode="x unified"
)

st.plotly_chart(fig_rhr, use_container_width=True)

# PLOT 2: HEART RATE VARIABILITY
fig_hrv = go.Figure()


fig_hrv.add_trace(go.Scatter(
    x=df_calc["date"], y=df_calc["hrv_7day_avg"],
    mode='lines', name='7-Day Avg HRV',
    line=dict(color='#2ca02c', width=2)
))


fig_hrv.add_hline(y=hrv_mean, line_dash="dash", line_color="gray", 
                  annotation_text=f"Baseline ({hrv_mean:.1f} ms)")


if len(anomalies) > 0:
    fig_hrv.add_trace(go.Scatter(
        x=anomalies["date"], y=anomalies["hrv_7day_avg"],
        mode='markers', name='HRV Suppression',
        marker=dict(color='red', size=10, symbol='circle')
    ))

fig_hrv.update_layout(
    title="Heart Rate Variability (ms)",
    xaxis_title="Date",
    yaxis_title="ms",
    height=400,
    template="plotly_white",
    hovermode="x unified"
)

st.plotly_chart(fig_hrv, use_container_width=True)

# --- PLOT 3: DAILY STEP COUNT (ACTIVITY CONTROL) ---
fig_steps = go.Figure()

# 1. Daily step count bars or line
fig_steps.add_trace(go.Scatter(
    x=df_calc["date"], y=df_calc["total_steps"],
    mode='lines', name='Daily Steps',
    line=dict(color='#ff7f0e', width=1)
))

# 2. Baseline step average
fig_steps.add_hline(y=steps_mean, line_dash="dash", line_color="gray", 
                    annotation_text=f"Baseline ({steps_mean:,.0f} steps)")

# 3. Step Gate cutoff line (Z_steps = step_thresh)
step_cutoff = steps_mean + (step_thresh * steps_std)
fig_steps.add_hline(y=step_cutoff, line_dash="dot", line_color="red",
                    annotation_text=f"Max Exercise Gate ({step_cutoff:,.0f} steps)")

# 4. Markers on flagged days
if len(anomalies) > 0:
    fig_steps.add_trace(go.Scatter(
        x=anomalies["date"], y=anomalies["total_steps"],
        mode='markers', name='Activity on Flagged Days',
        marker=dict(color='red', size=8, symbol='circle')
    ))

fig_steps.update_layout(
    title="Daily Step Count - Exercise Filter",
    xaxis_title="Date",
    yaxis_title="Steps / Day",
    height=350,
    template="plotly_white",
    hovermode="x unified"
)

st.plotly_chart(fig_steps, use_container_width=True)

# FOOTER: CLINICAL RESEARCH CITATIONS
st.divider()
st.markdown("""
**Research Foundation:**
1. *Mayo Clinic Proceedings* (Feuerstein & Cheifetz, 2014) — Tachycardia as a clinical indicator of severe systemic colitis.
2. *JAMA Review* (Gros & Kaplan, 2023) — High hospitalization rates (20%) and need for continuous non-invasive flare monitoring.
3. *Aorta* (Curtis et al., 2016) — Z-score normalization for individualized patient baselines.
""")