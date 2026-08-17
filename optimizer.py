# optimizer.py
from simulation import simulate_cycle
from analytics import calculate_emissions

def optimize_signal_split(cars, total_cycle=90, min_green=15, step=5,
                          weight_vehicle_delay=1.0,
                          weight_fairness=0.5,
                          weight_emissions=1.5,
                          weight_emergency=20.0):
    """
    Weighted Multi-Objective Optimization:
    Cost = (W_delay * AvgWait) + (W_fairness * MaxWaitOver60) + (W_emissions * CO2_kg) + (W_emergency * EmergencyWait)
    """
    best_ns = None
    best_ew = None
    lowest_cost = float("inf")
    best_metrics = None

    for ns_time in range(min_green, total_cycle - min_green + 1, step):
        ew_time = total_cycle - ns_time
        metrics = simulate_cycle(cars, ns_time, ew_time)
        
        # Calculate stops & emissions
        total_delay = metrics["avg_wait"] * len(cars)
        # Vehicles with wait > 0 experienced a stop
        stops = sum(1 for c in cars if metrics["avg_wait"] > 0)
        co2_kg = calculate_emissions(total_delay, stops)
        
        # Objective Penalties
        fairness_penalty = max(0, metrics["max_wait"] - 60) * weight_fairness
        emergency_penalty = metrics["emergency_wait"] * weight_emergency
        delay_cost = metrics["avg_wait"] * weight_vehicle_delay
        emission_cost = co2_kg * weight_emissions

        # Composite Cost Function
        total_cost = delay_cost + fairness_penalty + emergency_penalty + emission_cost

        if total_cost < lowest_cost:
            lowest_cost = total_cost
            best_ns = ns_time
            best_ew = ew_time
            metrics["co2_kg"] = co2_kg
            best_metrics = metrics

    return {
        "best_ns": best_ns,
        "best_ew": best_ew,
        "metrics": best_metrics,
        "total_cost": round(lowest_cost, 2)
    }
