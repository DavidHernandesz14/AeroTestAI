SUPPORTED_GENRES = [
    "Action",
    "Adventure",
    "Animation",
    "Comedy",
    "Documentary",
    "Drama",
    "Fantasy",
    "Horror",
    "Romance",
    "Science Fiction",
    "Thriller",
    "Other"
]

SUPPORTED_RATINGS = [
    "G",
    "PG",
    "PG-13",
    "R",
    "NC-17",
    "NR"
]


def validate_title(title):
    """Validate an entertainment title."""

    if not isinstance(title, str):
        return False

    return 1 <= len(title.strip()) <= 150


def validate_genre(genre):
    """Check whether the genre is supported."""

    return genre in SUPPORTED_GENRES


def validate_rating(rating):
    """Check whether the rating is supported."""

    return rating in SUPPORTED_RATINGS


def validate_duration(duration):
    """Validate media duration in seconds."""

    if type(duration) is not int:
        return False

    return 1 <= duration <= 36000


def calculate_completion(progress, duration):
    """Calculate playback completion percentage."""

    if not validate_duration(duration):
        raise ValueError("Invalid media duration.")

    if progress < 0 or progress > duration:
        raise ValueError("Invalid playback progress.")

    return round((progress / duration) * 100, 2)


def is_completed(progress, duration):
    """Determine whether media playback is complete."""

    if not validate_duration(duration):
        raise ValueError("Invalid media duration.")

    if progress < 0 or progress > duration:
        raise ValueError("Invalid playback progress.")

    return progress == duration


def validate_media(title, genre, rating, duration):
    """Validate all required entertainment metadata."""

    return (
        validate_title(title)
        and validate_genre(genre)
        and validate_rating(rating)
        and validate_duration(duration)
    )