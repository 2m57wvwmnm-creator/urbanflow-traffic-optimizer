import random

# 1. Random car generator
# Creates a list of car records (dictionaries) with random directions and arrival times
def generate_cars(number_of_cars):
    directions = ["north", "south", "east", "west"]
    cars = []

    for i in range(number_of_cars):
        car = {
            "direction": random.choice(directions),
            "arrival_time": random.randint(0, 60)
        }
        cars.append(car)

    return cars


# 2. Movement logic
# Returns True if the car's direction currently has a green light
def can_move(direction, traffic_light):
    if direction in ["north", "south"]:
        return traffic_light["north_south"] == "green"
    else:
        return traffic_light["east_west"] == "green"


# 3. Wait time calculator
# Calculates how many seconds a car must wait until the light turns green
def calculate_wait(arrival_time, green_time):
    if arrival_time >= green_time:
        return 0
    return green_time - arrival_time


# 4. Simulation runner
# Loops through all cars once and calculates avg wait, max wait, and queue count
def run_simulation(cars, traffic_light, next_green_time=30):
    total_wait = 0
    maximum_wait = 0
    queue = 0

    for car in cars:
        # Check if the car can go immediately or has to wait
        if can_move(car["direction"], traffic_light):
            wait = 0
        else:
            wait = calculate_wait(car["arrival_time"], next_green_time)
            queue += 1

        total_wait += wait

        # Track the highest wait time found
        if wait > maximum_wait:
            maximum_wait = wait

    average_wait = total_wait / len(cars)

    return {
        "cars_count": len(cars),
        "average_wait": round(average_wait, 2),
        "maximum_wait": maximum_wait,
        "queue_length": queue
    }


# 5. Run a quick test
if __name__ == "__main__":
    cars = generate_cars(100)

    traffic_light = {
        "north_south": "green",
        "east_west": "red"
    }

    results = run_simulation(cars, traffic_light, next_green_time=30)

    print("=== TRAFFIC TEST RESULTS ===")
    print("Cars simulated:", results["cars_count"])
    print("Average wait  :", results["average_wait"], "seconds")
    print("Maximum wait  :", results["maximum_wait"], "seconds")
    print("Maximum queue :", results["queue_length"], "cars")
