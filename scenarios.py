# scenarios.py
import random

# 1. Normal Balanced Traffic
# Even distribution across all 4 directions
def scenario_normal(total_cars=100, duration=120):
    cars = []
    for _ in range(total_cars):
        cars.append({
            "direction": random.choice(["north", "south", "east", "west"]),
            "arrival_time": random.randint(0, duration),
            "is_emergency": False
        })
    return cars


# 2. Rush Hour (Heavy Commuter Corridor)
# 75% of traffic flows North/South, 25% East/West
def scenario_rush_hour(total_cars=100, duration=120):
    cars = []
    for _ in range(total_cars):
        direction = random.choices(
            ["north", "south", "east", "west"],
            weights=[37.5, 37.5, 12.5, 12.5]
        )[0]
        cars.append({
            "direction": direction,
            "arrival_time": random.randint(0, duration),
            "is_emergency": False
        })
    return cars


# 3. Traffic Accident / Bottleneck
# Eastbound lane is blocked, causing cars to accumulate slowly
def scenario_accident(total_cars=100, duration=120):
    cars = []
    for _ in range(total_cars):
        # East corridor is severely backed up (60% of total arrivals)
        direction = random.choices(
            ["north", "south", "east", "west"],
            weights=[15, 15, 60, 10]
        )[0]
        cars.append({
            "direction": direction,
            "arrival_time": random.randint(0, duration),
            "is_emergency": False
        })
    return cars


# 4. Emergency Vehicle Preemption
# Balanced background traffic + 1 emergency vehicle arriving at second 35 from North
def scenario_emergency(total_cars=100, duration=120):
    cars = scenario_normal(total_cars, duration)
    
    ambulance = {
        "direction": "north",
        "arrival_time": 35,
        "is_emergency": True
    }
    cars.append(ambulance)
    return cars
