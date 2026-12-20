import math


def calculate_flight_time(distance, speed):
    """Calculate estimated flight time in minutes."""

    if distance < 0:
        raise ValueError("Distance cannot be negative.")

    if speed <= 0:
        raise ValueError("Speed must be greater than zero.")

    return round((distance / speed) * 60, 2)


def calculate_remaining_distance(total_distance, traveled_distance):
    """Calculate remaining flight distance in miles."""

    if total_distance < 0 or traveled_distance < 0:
        raise ValueError("Distance cannot be negative.")

    if traveled_distance > total_distance:
        raise ValueError("Traveled distance exceeds total distance.")

    return round(total_distance - traveled_distance, 2)


def calculate_flight_progress(total_distance, traveled_distance):
    """Calculate flight completion percentage."""

    if total_distance <= 0:
        raise ValueError("Total distance must be positive.")

    if traveled_distance < 0 or traveled_distance > total_distance:
        raise ValueError("Invalid traveled distance.")

    return round((traveled_distance / total_distance) * 100, 2)


def calculate_outside_temperature(altitude):
    """Estimate outside temperature in Fahrenheit."""

    if altitude < 0 or altitude > 45000:
        raise ValueError("Altitude must be between 0 and 45000 feet.")

    return round(59 - (0.00334 * altitude), 2)


def format_flight_time(minutes):
    """Convert minutes into an hours and minutes string."""

    if minutes < 0:
        raise ValueError("Time cannot be negative.")

    total_minutes = math.ceil(minutes)

    hours = total_minutes // 60
    remaining_minutes = total_minutes % 60

    return f"{hours}h {remaining_minutes}m"