from datetime import date, timedelta
from typing import Literal

Result = Literal["forgot", "hard", "good"]

INTERVALS = [1, 3, 7, 14, 30, 60]


def interval_for(review_count: int) -> int:
    index = min(review_count, len(INTERVALS) - 1)
    return INTERVALS[index]


def calculate_next_review(
    review_count: int, result: Result, today: date | None = None
) -> tuple[int, date]:
    today = today or date.today()

    if result == "forgot":
        new_count = 0
        days = interval_for(0)
    elif result == "hard":
        new_count = review_count
        days = max(1, interval_for(review_count) // 2)
    else:  # "good"
        new_count = review_count + 1
        days = interval_for(new_count)

    return new_count, today + timedelta(days=days)