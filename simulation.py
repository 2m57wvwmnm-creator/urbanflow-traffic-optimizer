# simulation.py

def simulate_cycle(cars, ns_green, ew_green, total_time=120, discharge_rate=2):
    cycle_time = ns_green + ew_green
    sorted_cars = sorted(cars, key=lambda c: c["arrival_time"])
    
    queue_ns = []
    queue_ew = []
    completed_waits = []
    emergency_waits = []
    
    car_index = 0
    num_cars = len(sorted_cars)
    
    for current_second in range(total_time):
        # Arrive
        while car_index < num_cars and sorted_cars[car_index]["arrival_time"] == current_second:
            car = sorted_cars[car_index]
            if car["direction"] in ["north", "south"]:
                queue_ns.append(car)
            else:
                queue_ew.append(car)
            car_index += 1
            
        # Signal state
        second_in_cycle = current_second % cycle_time
        ns_is_green = second_in_cycle < ns_green
        
        # Discharge
        if ns_is_green:
            if queue_ns and (second_in_cycle % discharge_rate == 0):
                departing = queue_ns.pop(0)
                wait = current_second - departing["arrival_time"]
                completed_waits.append(wait)
                if departing.get("is_emergency", False):
                    emergency_waits.append(wait)
        else:
            ew_second = second_in_cycle - ns_green
            if queue_ew and (ew_second % discharge_rate == 0):
                departing = queue_ew.pop(0)
                wait = current_second - departing["arrival_time"]
                completed_waits.append(wait)
                if departing.get("is_emergency", False):
                    emergency_waits.append(wait)

    # Remaining in queue
    for car in queue_ns + queue_ew:
        wait = total_time - car["arrival_time"]
        completed_waits.append(wait)
        if car.get("is_emergency", False):
            emergency_waits.append(wait)

    avg_wait = round(sum(completed_waits) / len(completed_waits), 2) if completed_waits else 0
    max_wait = max(completed_waits) if completed_waits else 0
    emergency_wait = max(emergency_waits) if emergency_waits else 0

    return {
        "avg_wait": avg_wait,
        "max_wait": max_wait,
        "emergency_wait": emergency_wait
    }
