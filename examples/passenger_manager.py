import re


class PassengerManager:

    def __init__(self):
        self.passengers = {}

    @staticmethod
    def validate_seat(seat):
        """Validate seat numbers between 1A and 40F."""

        if not isinstance(seat, str):
            return False

        seat = seat.strip().upper()

        pattern = r"([1-9]|[1-3][0-9]|40)[A-F]"

        return re.fullmatch(pattern, seat) is not None

    def add_passenger(self, name, seat):
        """Assign a passenger to an available seat."""

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Passenger name cannot be empty.")

        if not self.validate_seat(seat):
            raise ValueError("Invalid seat number.")

        seat = seat.strip().upper()

        if seat in self.passengers:
            raise ValueError("Seat is already occupied.")

        self.passengers[seat] = name.strip()

        return True

    def remove_passenger(self, seat):
        """Remove a passenger from an occupied seat."""

        if not self.validate_seat(seat):
            raise ValueError("Invalid seat number.")

        seat = seat.strip().upper()

        if seat not in self.passengers:
            return False

        del self.passengers[seat]

        return True

    def get_passenger(self, seat):
        """Retrieve a passenger by seat number."""

        if not self.validate_seat(seat):
            raise ValueError("Invalid seat number.")

        return self.passengers.get(seat.strip().upper())

    def get_passenger_count(self):
        """Return the number of registered passengers."""

        return len(self.passengers)

    def get_available_seats(self):
        """Return the number of unoccupied seats."""

        total_seats = 240

        return total_seats - len(self.passengers)

    def get_occupancy_rate(self):
        """Return cabin occupancy as a percentage."""

        return round((len(self.passengers) / 240) * 100, 2)