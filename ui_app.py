from __future__ import annotations

import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from crypto_trader.flows.daily_flow import run_daily_flow
from crypto_trader.services.setup_agent import run_setup_checks

st.set_page_config(page_title="Crypto Trading System v4", layout="wide")

st.title("Crypto Trading System v4")
st.caption("Advanced monitoring UI with setup checks, colored agent status, summaries, Binance toggle, and likely price-range visuals.")

if "run_result" not in st.session_state:
    st.session_state.run_result = None
if "setup_result" not in st.session_state:
    st.session_state.setup_result = None
if "paused" not in st.session_state:
    st.session_state.paused = False
if "stop_new_trades" not in st.session_state:
    st.session_state.stop_new_trades = False

col1, col2, col3, col4, col5 = st.columns(5)
run_setup = col1.button("Prepare")
run_daily = col2.button("Run")
pause = col3.button("Pause")
stop = col4.button("Stop New Trades")
reset = col5.button("Reset")

status_box = st.empty()

if pause:
    st.session_state.paused = not st.session_state.paused
    status_box.warning(f"Paused = {st.session_state.paused}")

if stop:
    st.session_state.stop_new_trades = not st.session_state.stop_new_trades
    status_box.error(f"Stop new trades = {st.session_state.stop_new_trades}")

if reset:
    st.session_state.run_result = None
    st.session_state.setup_result = None
    st.session_state.paused = False
    st.session_state.stop_new_trades = False
    status_box.info("Session reset.")

if run_setup:
    with st.spinner("Running setup checks..."):
        st.session_state.setup_result = run_setup_checks()
        status_box.success("Setup checks completed.")

if run_daily:
    if st.session_state.paused:
        status_box.warning("Pipeline is paused. Unpause before running.")
    else:
        with st.spinner("Running workflow..."):
            st.session_state.run_result = run_daily_flow(stop_new_trades=st.session_state.stop_new_trades)
            status_box.success("Workflow completed.")

def _status_color(status: str) -> str:
    s = (status or "").lower()
    if s in {"ok", "completed", "running", "connected", "approved", "active"}:
        return "green"
    if s in {"warning", "pending", "skipped", "paused"}:
        return "orange"
    return "red"

def _show_agent_cards(agent_summaries: list[dict]) -> None:
    st.subheader("Agent Flow and Completion Summaries")
    cols = st.columns(len(agent_summaries) if agent_summaries else 1)
    for col, agent in zip(cols, agent_summaries):
        status = agent.get("status", "unknown")
        color = _status_color(status)
        col.markdown(
            f"""
            <div style="border:1px solid #ddd;border-radius:16px;padding:14px;min-height:220px;">
              <div style="font-size:12px;color:#666;">{agent.get("stage","")}</div>
              <div style="font-size:18px;font-weight:700;">{agent.get("agent","")}</div>
              <div style="margin-top:8px;font-weight:600;color:{color};">{status}</div>
              <div style="margin-top:10px;"><b>Brief:</b> {agent.get("brief","")}</div>
              <div style="margin-top:10px;"><b>Output:</b> {agent.get("output_summary","")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if len(agent_summaries) > 1:
        st.markdown(" → ".join([a.get("agent","") for a in agent_summaries]))

def _show_trade_ranges(plans: list[dict]) -> None:
    if not plans:
        st.info("No trade plans available.")
        return
    rows = []
    for p in plans:
        rows.extend(
            [
                {"symbol": p["symbol"], "point": "range_low", "price": p["likely_range_low"]},
                {"symbol": p["symbol"], "point": "entry", "price": p["entry"]},
                {"symbol": p["symbol"], "point": "take_profit_1", "price": p["take_profit_1"]},
                {"symbol": p["symbol"], "point": "take_profit_2", "price": p["take_profit_2"]},
                {"symbol": p["symbol"], "point": "range_high", "price": p["likely_range_high"]},
            ]
        )
    df = pd.DataFrame(rows)
    chart = (
        alt.Chart(df)
        .mark_line(point=True)
        .encode(
            x=alt.X("point:N", sort=["range_low", "entry", "take_profit_1", "take_profit_2", "range_high"]),
            y="price:Q",
            color="symbol:N",
            tooltip=["symbol", "point", "price"],
        )
        .properties(height=340)
    )
    st.altair_chart(chart, use_container_width=True)

st.markdown("---")

if st.session_state.setup_result:
    st.subheader("Setup & Environment Agent")
    setup = st.session_state.setup_result
    checks_df = pd.DataFrame(setup.get("checks", []))
    c1, c2, c3 = st.columns(3)
    c1.metric("Overall Status", setup.get("status", "N/A"))
    c2.metric("Checks Passed", sum(1 for x in setup.get("checks", []) if x.get("status") == "OK"))
    c3.metric("Warnings/Errors", sum(1 for x in setup.get("checks", []) if x.get("status") != "OK"))
    st.dataframe(checks_df, use_container_width=True)

st.markdown("---")

if not st.session_state.run_result:
    st.info("Press Prepare and then Run. The default mock mode works without external LLM or Binance keys.")
    st.stop()

result = st.session_state.run_result
summary = result.get("summary", {})
agent_summaries = result.get("agent_summaries", [])
plans = result.get("trade_plan_report", {}).get("plans", [])
decisions = result.get("decisions", [])
timeline = result.get("timeline", [])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Trading Mode", summary.get("trading_mode", "N/A"))
c2.metric("Binance", summary.get("binance_status", "N/A"))
c3.metric("Avg Gain", summary.get("average_gain", "N/A"))
c4.metric("Avg Risk", summary.get("average_risk", "N/A"))

_show_agent_cards(agent_summaries)

st.markdown("---")
st.subheader("Timeline")
if timeline:
    st.dataframe(pd.DataFrame(timeline), use_container_width=True)

st.markdown("---")
st.subheader("Trade Plans")
if plans:
    st.dataframe(pd.DataFrame(plans), use_container_width=True)

st.markdown("---")
st.subheader("Likely Price Range by Suggested Trade")
_show_trade_ranges(plans)

st.markdown("---")
st.subheader("Execution Decisions")
if decisions:
    st.dataframe(pd.DataFrame(decisions), use_container_width=True)

with st.expander("Raw Result"):
    st.json(result)
