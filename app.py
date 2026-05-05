import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# --- 1. THE RISK ENGINE (Backend Logic) ---
class RiskEngine:
    """Professional logic layer for transaction analysis."""
    @staticmethod
    def calculate_risk(paid, received):
        # Disparity logic: higher difference = higher risk
        ratio = abs(paid - received) / max(paid, received, 1)
        score = min(ratio * 100, 99.9)
        
        if score < 30:
            return score, "LOW", "#238636"  # GitHub Green
        elif score < 70:
            return score, "MEDIUM", "#d29922" # Warning Orange
        else:
            return score, "HIGH", "#ff7b72"   # Danger Red

# --- 2. PAGE CONFIGURATION ---
st.set_page_config(
    layout="wide", 
    page_title="AML Transaction Monitor",
    initial_sidebar_state="collapsed"
)

# --- 3. UI STYLING (No-Scroll CSS) ---
st.markdown("""
    <style>
    /* Viewport Lock */
    html, body, [data-testid="stAppViewContainer"] {
        height: 100vh;
        overflow: hidden;
        background-color: #0d1117;
    }
    .block-container {
        padding: 0.5rem 1.5rem !important;
        max-width: 100% !important;
        height: 100vh;
    }
    /* Card Component Styling */
    div[data-testid="column"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 12px !important;
        transition: transform 0.2s;
    }
    div[data-testid="column"]:hover {
        border-color: #58a6ff;
    }
    /* Professional Typography */
    h2, h3, p, span { font-family: 'Inter', sans-serif !important; color: #e6edf3 !important; }
    .stNumberInput input { background-color: #0d1117 !important; border: 1px solid #30363d !important; color: #58a6ff !important; }
    </style>
    """, unsafe_allow_html=True)

# --- 4. DASHBOARD HEADER ---
st.markdown("<h2 style='margin-bottom: 10px;'>🛡️ Bank Transaction Monitoring Dashboard (₹)</h2>", unsafe_allow_html=True)

# --- 5. TOP ROW: DATA INPUTS & KPIs ---
row1_1, row1_2, row1_3 = st.columns([1, 1.2, 1.8])

with row1_2:
    st.markdown("<p style='color:#58a6ff; font-size:13px; font-weight:bold;'>○ TEST TRANSACTION (₹)</p>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    # These inputs trigger the reactivity
    in_paid = c1.number_input("Paid", value=100000, step=10000)
    in_recv = c2.number_input("Received", value=250000, step=10000)
    
    # Calculate Real-Time Risk
    risk_val, risk_status, risk_color = RiskEngine.calculate_risk(in_paid, in_recv)

    st.markdown("<p style='font-size:11px; color:#8b949e; margin:0;'>Origin / Destination Bank</p>", unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    c3.number_input("From", value=1, label_visibility="collapsed")
    c4.number_input("To", value=2, label_visibility="collapsed")
    st.button("Run AML Analysis", use_container_width=True)

with row1_1:
    st.markdown("<p style='color:#58a6ff; font-size:13px; font-weight:bold;'>○ TRANSACTION KPIs</p>", unsafe_allow_html=True)
    kpi_data = [("Cheque", in_paid*15), ("Credit Card", in_paid*11), ("ACH", in_paid*4)]
    for label, val in kpi_data:
        st.markdown(f"""
            <div style='display:flex; justify-content:space-between; margin-bottom:4px;'>
                <span style='color:#8b949e;'>{label}</span>
                <span style='font-weight:bold;'>{val:,}</span>
            </div>""", unsafe_allow_html=True)

with row1_3:
    st.markdown("<p style='color:#58a6ff; font-size:13px; font-weight:bold;'>○ VOLUME TRENDS</p>", unsafe_allow_html=True)
    # Trend line reacts slightly to input changes
    vol_y = np.random.uniform(1.8, 2.4, 50) + (risk_val/1000)
    fig_vol = go.Figure(go.Scatter(y=vol_y, mode='lines', line=dict(color='#58a6ff', width=2), fill='tozeroy'))
    fig_vol.update_layout(height=150, margin=dict(l=0, r=0, t=5, b=0), paper_bgcolor='rgba(0,0,0,0)', 
                          plot_bgcolor='rgba(0,0,0,0)', showlegend=False, xaxis_visible=False)
    st.plotly_chart(fig_vol, use_container_width=True, config={'displayModeBar': False})

# --- 6. MIDDLE ROW: GAUGES & ANALYTICS ---
row2_1, row2_2, row2_3, row2_4 = st.columns([0.8, 1, 1.8, 1])

with row2_1:
    st.markdown("<p style='color:#58a6ff; font-size:12px;'>○ COMPOSITE RISK</p>", unsafe_allow_html=True)
    st.markdown(f"<h3 style='text-align:center; color:{risk_color};'>{risk_val:.1f}%</h3>", unsafe_allow_html=True)
    fig_pie = px.pie(values=[risk_val, 100-risk_val], hole=0.7, color_discrete_sequence=[risk_color, '#21262d'])
    fig_pie.update_layout(height=120, showlegend=False, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_pie, use_container_width=True)

with row2_2:
    st.markdown("<p style='color:#58a6ff; font-size:12px;'>○ STATUS</p>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align:center; color:{risk_color}; font-weight:bold; font-size:1.2rem;'>{risk_status}</p>", unsafe_allow_html=True)
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge", value=risk_val,
        gauge={'axis': {'range': [0, 100], 'visible': False}, 'bar': {'color': risk_color}, 
               'steps': [{'range': [0, 100], 'color': "#30363d"}]}))
    fig_gauge.update_layout(height=110, margin=dict(l=10, r=10, t=0, b=0), paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_gauge, use_container_width=True)

with row2_3:
    st.markdown("<p style='color:#58a6ff; font-size:12px;'>○ LAUNDERING RATE (DETECTION)</p>", unsafe_allow_html=True)
    scat_df = pd.DataFrame({'t': range(20), 'r': np.random.randn(20) * (risk_val/4), 'type': np.random.choice(['ACH', 'BTC'], 20)})
    fig_scat = px.scatter(scat_df, x='t', y='r', color='type', color_discrete_sequence=['#58a6ff', '#d29922'])
    fig_scat.update_layout(height=150, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor='rgba(0,0,0,0)', 
                           plot_bgcolor='rgba(0,0,0,0)', showlegend=False)
    st.plotly_chart(fig_scat, use_container_width=True)

with row2_4:
    st.markdown("<p style='color:#58a6ff; font-size:12px;'>○ FORMAT DIST.</p>", unsafe_allow_html=True)
    fig_don = px.pie(values=[40, risk_val, 25, 10], names=['A','B','C','D'], hole=0.5)
    fig_don.update_layout(height=150, showlegend=False, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_don, use_container_width=True)

# --- 7. BOTTOM ROW: ALERTS & TABLES ---
row3_1, row3_2 = st.columns([1, 1.5])

with row3_1:
    st.markdown("<p style='color:#58a6ff; font-size:13px;'>○ ACTIVE ALERTS</p>", unsafe_allow_html=True)
    st.markdown(f"""
        <div style='background-color:#0d1117; padding:8px; border-left: 4px solid {risk_color};'>
            <span style='color:{risk_color}; font-weight:bold;'>[{risk_status}]</span> 
            High disparity detected in ₹{in_paid:,} transaction.
        </div>""", unsafe_allow_html=True)

with row3_2:
    st.markdown("<p style='color:#58a6ff; font-size:13px;'>○ CASE INVESTIGATION</p>", unsafe_allow_html=True)
    table_data = pd.DataFrame({
        "Case ID": ["#9942", "#4062"], 
        "Amount": [f"₹{in_paid:,}", f"₹{in_recv:,}"], 
        "Risk": [risk_status, "QUEUED"]
    })
    st.table(table_data)
    st.markdown(f"<h4 style='text-align:right;'>NET TOTAL: ₹{in_paid + in_recv + 3000000:,}</h4>", unsafe_allow_html=True)
