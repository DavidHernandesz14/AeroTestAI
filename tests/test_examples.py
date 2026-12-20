import pytest

from examples.flight_calculator import (
    calculate_flight_time,
    calculate_flight_progress,
    calculate_remaining_distance
)

from examples.passenger_manager import PassengerManager

from examples.media_validator import (
    validate_title,
    validate_duration,
    is_completed
)


def test_flight_time():

    assert calculate_flight_time(
        2500, 500
    ) == 300


def test_flight_progress():

    assert calculate_flight_progress(
        2500, 1250
    ) == 50


def test_remaining_distance():

    assert calculate_remaining_distance(
        2500, 1000
    ) == 1500


def test_invalid_flight_speed():

    with pytest.raises(ValueError):

        calculate_flight_time(2500, 0)


def test_valid_seat():

    assert PassengerManager.validate_seat(
        "40F"
    ) is True


def test_invalid_seat():

    assert PassengerManager.validate_seat(
        "41F"
    ) is False


def test_add_passenger():

    manager = PassengerManager()

    manager.add_passenger(
        "Sarah", "12A"
    )

    assert manager.get_passenger_count() == 1
    assert manager.get_available_seats() == 239


def test_duplicate_passenger_seat():

    manager = PassengerManager()

    manager.add_passenger("Sarah", "12A")

    with pytest.raises(ValueError):

        manager.add_passenger("Michael", "12A")


def test_media_title():

    assert validate_title("Beyond Earth") is True
    assert validate_title("") is False


@pytest.mark.parametrize(
    "duration, expected",
    [
        (1, True),
        (36000, True),
        (0, False),
        (-100, False),
        (36001, False)
    ]
)
def test_duration_boundaries(duration, expected):

    assert validate_duration(duration) is expected


def test_playback_completed_regression():

    assert is_completed(
        3600, 3600
    ) is True


def test_playback_incomplete():

    assert is_completed(
        1800, 3600
    ) is False


def test_playback_exceeds_duration():

    with pytest.raises(ValueError):

        is_completed(3601, 3600)