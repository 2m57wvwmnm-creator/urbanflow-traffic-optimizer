# analytics.py

# 1. Calculate environmental impact (CO2 emissions)
def calculate_emissions(total_wait_seconds, total_stops):
    """
    Estimates CO2 emissions based on EPA idling and stop-and-go metrics.
    - Idling emission rate: ~0.7 grams CO2 / second
    - Stop-and-go acceleration penalty: ~5.0 grams CO2 / stop
    """
    idling_emissions_grams = total_wait_seconds * 0.7
    stop_emissions_grams = total_stops * 5.0
    total_co2_kg = (idling_emissions_grams + stop_emissions_grams) / 1000.0
    return round(total_co2_kg, 2)


# 2. Simulate pedestrian crossing delay
def calculate_pedestrian_delay(pedestrians, ns_green, ew_green):
    """
    Pedestrians crossing East/West must wait for North/South vehicle red.
    Pedestrians crossing North/South must wait for East/West vehicle red.
    """
    cycle_time = ns_green + ew_green
    ped_waits = []

    for ped in pedestrians:
        arrival_in_cycle = ped["arrival_time"] % cycle_time
        crossing_axis = ped["crossing_axis"]  # 'NS' or 'EW'

        if crossing_axis == "NS":
            # Can walk when EW vehicles have green (NS vehicles are stopped)
            if arrival_in_cycle >= ns_green:
                wait = 0
            else:
                wait = ns_green - arrival_in_cycle
        else:
            # Can walk when NS vehicles have green
            if arrival_in_cycle < ns_green:
                wait = 0
            else:
                wait = cycle_time - arrival_in_cycle

        ped_waits.append(wait)

    avg_ped_delay = round(sum(ped_waits) / len(ped_waits), 2) if ped_waits else 0
    max_ped_delay = max(ped_waits) if ped_waits else 0
    return avg_ped_delay, max_ped_delay
