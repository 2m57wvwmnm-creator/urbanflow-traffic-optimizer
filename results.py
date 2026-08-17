# results.py
# ==========================================
# UrbanFlow - Milestone 4: Comprehensive Benchmark Engine
# ==========================================

from scenarios import (
    scenario_normal,
    scenario_rush_hour,
    scenario_accident,
    scenario_emergency
)
from simulation import simulate_cycle
from optimizer import optimize_signal_split
from analytics import calculate_emissions


# 1. Helper function: Assign traffic Level of Service (LOS) grade based on average delay
def get_los_grade(delay):
    if delay <= 10:
        return "A (Optimal)"
    elif delay <= 20:
        return "B (Good)"
    elif delay <= 35:
        return "C (Acceptable)"
    elif delay <= 55:
        return "D (Congested)"
    elif delay <= 80:
        return "E (Severe Delay)"
    else:
        return "F (Failing / Gridlock)"


# 2. Benchmark runner: Compares Baseline vs. Multi-Objective Optimizer across all metrics
def benchmark_scenario(name, cars):
    print(f"\n==========================================")
    print(f" SCENARIO: {name}")
    print(f" Total Vehicles Tested: {len(cars)}")
    print(f"==========================================")

    # 1. Fixed Baseline Strategy (45s NS / 45s EW)
    fixed = simulate_cycle(cars, ns_green=45, ew_green=45)
    fixed_total_delay = fixed["avg_wait"] * len(cars)
    fixed_stops = len(cars)  # baseline estimate: all waiting vehicles experienced a stop
    fixed_co2 = calculate_emissions(fixed_total_delay, fixed_stops)

    # 2. Multi-Objective Adaptive Optimizer
    opt = optimize_signal_split(cars, total_cycle=90)
    opt_m = opt["metrics"]
    opt_co2 = opt_m.get("co2_kg", 0)

    # 3. Print side-by-side performance scorecard
    split_str = f"Optimized ({opt['best_ns']}s/{opt['best_ew']}s)"
    print(f"{'Metric':<24} | {'Fixed (45s/45s)':<18} | {split_str:<18}")
    print("-" * 68)
    print(f"{'Average Delay':<24} | {str(fixed['avg_wait']) + 's':<18} | {str(opt_m['avg_wait']) + 's':<18}")
    print(f"{'Level of Service (LOS)':<24} | {get_los_grade(fixed['avg_wait']):<18} | {get_los_grade(opt_m['avg_wait']):<18}")
    print(f"{'Max Individual Delay':<24} | {str(fixed['max_wait']) + 's':<18} | {str(opt_m['max_wait']) + 's':<18}")
    print(f"{'Emergency Vehicle Delay':<24} | {str(fixed['emergency_wait']) + 's':<18} | {str(opt_m['emergency_wait']) + 's':<18}")
    print(f"{'Estimated CO2 Footprint':<24} | {str(fixed_co2) + ' kg':<18} | {str(opt_co2) + ' kg':<18}")
    print("-" * 68)

    # 4. Summary of Improvements
    delay_saved = round(fixed["avg_wait"] - opt_m["avg_wait"], 2)
    co2_saved = round(fixed_co2 - opt_co2, 2)
    print(f"Outcome: Saved {delay_saved}s/vehicle | Prevented {co2_saved} kg of CO2 emissions")


# 3. Main execution: Evaluate all 4 real-world operational scenarios
if __name__ == "__main__":
    print("==========================================")
    print("      URBANFLOW DECISION ENGINE           ")
    print("==========================================")

    # Scenario 1: Balanced daily flow (100 cars)
    benchmark_scenario("1. Balanced Normal Flow", scenario_normal(100))

    # Scenario 2: Heavy commuter corridor (150 cars to test capacity limits)
    benchmark_scenario("2. Rush Hour (Congested North/South)", scenario_rush_hour(150))

    # Scenario 3: East lane bottleneck / breakdown (100 cars)
    benchmark_scenario("3. East Lane Bottleneck / Accident", scenario_accident(100))

    # Scenario 4: Emergency vehicle in transit (101 vehicles total)
    benchmark_scenario("4. Emergency Inbound Vehicle", scenario_emergency(100))
