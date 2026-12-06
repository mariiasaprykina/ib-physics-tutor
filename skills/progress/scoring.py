import math


def validate_score(awarded, maximum):

    awarded = float(awarded)
    maximum = float(maximum)

    if not math.isfinite(awarded):
        raise ValueError("Invalid awarded score")

    if not math.isfinite(maximum):
        raise ValueError("Invalid maximum score")

    if maximum <= 0:
        raise ValueError("Maximum score must be positive")

    if not 0 <= awarded <= maximum:
        raise ValueError("Score outside permitted range")

    return awarded, maximum


def calculate_percentage(awarded, maximum):

    awarded, maximum = validate_score(
        awarded, maximum
    )

    return round(100 * awarded / maximum, 1)


def get_attempt_score(row):

    awarded = row.get("score_awarded")
    maximum = row.get("score_maximum")

    if awarded is None and maximum is None:
        return (
            1.0 if row.get("is_correct") else 0.0,
            1.0
        )

    if awarded is None or maximum is None:
        raise ValueError("Incomplete score data")

    return validate_score(awarded, maximum)


def aggregate_scores(rows):

    awarded = 0.0
    maximum = 0.0

    for row in rows:

        score, possible = get_attempt_score(row)

        awarded += score
        maximum += possible

    return {
        "total_score": awarded,
        "maximum_score": maximum,
        "percentage": (
            calculate_percentage(awarded, maximum)
            if maximum > 0 else None
        )
    }
