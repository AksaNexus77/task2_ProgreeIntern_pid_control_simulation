"""
Streamlit frontend — Closed-Loop PID Control Simulation.

Run directly with:
    streamlit run app/streamlit_app.py

Or via the project entry point:
    python run.py app
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import plotly.graph_objects as go
import streamlit as st

from config.settings import settings
from src.pid_control import generate_target_path, simulate_path_following, tracking_rmse

st.set_page_config(page_title=settings.APP_TITLE, page_icon="🎯", layout="wide")

st.title("🎯 Closed-Loop Control System Simulation")
st.caption(
    "A PID controller steers a virtual robot along a target path. Tune Kp, "
    "Ki, and Kd to minimize tracking error."
)

if "pid_reset_token" not in st.session_state:
    st.session_state.pid_reset_token = 0

col_controls, col_plot = st.columns([1, 2.2], gap="large")

with col_controls:
    shape = st.selectbox("Target path", list(settings.VALID_SHAPES))
    kp = st.slider("Kp (Proportional)", 0.0, 3.0, settings.PID_DEFAULT_KP, 0.05)
    ki = st.slider("Ki (Integral)", 0.0, 1.0, settings.PID_DEFAULT_KI, 0.01)
    kd = st.slider("Kd (Derivative)", 0.0, 1.0, settings.PID_DEFAULT_KD, 0.01)

    if st.button("🔄 Reset Simulation", width="stretch"):
        st.session_state.pid_reset_token += 1

    st.markdown(
        """
        **How it works**
        - **Kp** reacts to the *current* tracking error.
        - **Ki** eliminates steady-state offset by accumulating past error.
        - **Kd** dampens overshoot by reacting to the rate of error change.

        Try `Kp` alone first (expect oscillation/offset), then add `Kd` to
        dampen it, then a small `Ki` to remove any remaining drift.
        """
    )

with col_plot:
    target_x, target_y = generate_target_path(shape)
    actual_x, actual_y = simulate_path_following(target_x, target_y, kp, ki, kd)
    rmse = tracking_rmse(target_x, target_y, actual_x, actual_y)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=target_x, y=target_y, mode="lines", name="Target Path",
            line=dict(color="#94a3b8", width=3, dash="dash"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=actual_x, y=actual_y, mode="lines", name="Robot Path",
            line=dict(color="#2563eb", width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[actual_x[-1]], y=[actual_y[-1]], mode="markers", name="Robot",
            marker=dict(color="#f97316", size=14, symbol="circle"),
        )
    )
    fig.update_layout(
        title=f"PID Path Tracking — {shape}",
        xaxis_title="X position",
        yaxis_title="Y position",
        template="plotly_white",
        height=560,
        yaxis=dict(scaleanchor="x", scaleratio=1),
    )
    st.plotly_chart(fig, width="stretch", key=f"pid_chart_{st.session_state.pid_reset_token}")
    st.metric("Tracking RMSE (lower is better)", f"{rmse:.3f}")
