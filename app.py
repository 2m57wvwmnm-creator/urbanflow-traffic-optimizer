# app.py
import streamlit as st
import plotly.graph_objects as go
from scenarios import (
    scenario_normal,
    scenario_rush_hour,
    scenario_accident,
    scenario_emergency
)
from simulation import simulate_cycle
from optimizer import optimize_signal_split
from analytics import calculate_emissions

# Page configuration
st.set_page_config(page_title="UrbanFlow | Decision Engine", layout="wide")

st.title("🚦 UrbanFlow: Traffic Management Decision Engine")
st.markdown("Optimize urban intersection signal timing across multi-objective trade-offs.")

# --- SIDEBAR CONTROLS ---
st.sidebar.header("1. Operational Scenario")
scenario_choice = st.sidebar.selectbox(
    "Select Scenario",
    ["Balanced Flow", "Rush Hour (NS Heavy)", "East Lane Bottleneck", "Emergency Vehicle"]
)

st.sidebar.header("2. Optimization Priority Weights")
w_delay = st.sidebar.slider("Vehicle Delay Weight", 0.0, 3.0, 1.0, 0.1)
w_fairness = st.sidebar.slider("Fairness Weight (Penalize >60s wait)", 0.0, 3.0, 0.5, 0.1)
w_emissions = st.sidebar.slider("Emissions Weight (CO2)", 0.0, 3.0, 1.5, 0.1)
w_emergency = st.sidebar.slider("Emergency Vehicle Priority", 0.0, 50.0, 20.0, 5.0)

# Load selected scenario
if scenario_choice == "Balanced Flow":
    cars = scenario_normal(100)
elif scenario_choice == "Rush Hour (NS Heavy)":
    cars = scenario_rush_hour(150)
elif scenario_choice == "East Lane Bottleneck":
    cars = scenario_accident(100)
else:
    cars = scenario_emergency(100)

# --- RUN SIMULATIONS ---
# 1. Baseline
fixed = simulate_cycle(cars, 45, 45)
fixed_co2 = calculate_emissions(fixed["avg_wait"] * len(cars), len(cars))

# 2. Multi-Objective Optimizer
opt = optimize_signal_split(
    cars, total_cycle=90,
    weight_vehicle_delay=w_delay,
    weight_fairness=w_fairness,
    weight_emissions=w_emissions,
    weight_emergency=w_emergency
)
opt_m = opt["metrics"]
opt_co2 = opt_m.get("co2_kg", 0)

# --- METRIC SCORECARDS ---
col1, col2, col3, col4, col5 = st.columns(5)

delta_delay = round(opt_m["avg_wait"] - fixed["avg_wait"], 2)
col1.metric("Average Delay", f"{opt_m['avg_wait']}s", f"{delta_delay}s (vs 45/45)", delta_color="inverse")

delta_max = opt_m["max_wait"] - fixed["max_wait"]
col2.metric("Max Individual Delay", f"{opt_m['max_wait']}s", f"{delta_max}s", delta_color="inverse")

delta_co2 = round(opt_co2 - fixed_co2, 2)
col3.metric("CO2 Footprint", f"{opt_co2} kg", f"{delta_co2} kg", delta_color="inverse")

col4.metric("Recommended Signal Split", f"{opt['best_ns']}s NS / {opt['best_ew']}s EW")

# --- COMPARISON CHART ---
st.subheader("Performance Comparison: Baseline vs. Optimized")

fig = go.Figure(data=[
    go.Bar(name="Fixed 45s/45s", x=["Avg Delay (s)", "Max Delay (s)", "CO2 (kg)"], 
           y=[fixed["avg_wait"], fixed["max_wait"], fixed_co2]),
    go.Bar(name=f"Optimized ({opt['best_ns']}s/{opt['best_ew']}s)", x=["Avg Delay (s)", "Max Delay (s)", "CO2 (kg)"], 
           y=[opt_m["avg_wait"], opt_m["max_wait"], opt_co2])
])
fig.update_layout(barmode="group", height=400)
st.plotly_chart(fig, use_container_width=True)
