"""Today's UTC date, as a heading writes it.

An archived version is dated in UTC rather than in the local zone, so the date a release carries is
the same date on every machine that archives it. The civil calendar is worked out from the Unix day
count: a date library for one date would be a dependency carried for arithmetic that fits in a dozen
lines.
"""

import time

from . import errors


def today_utc() -> str:
    """The current UTC date, as `YYYY-MM-DD`."""
    seconds = int(time.time())

    if seconds < 0:
        raise errors.Failure(
            "the system clock is before the Unix epoch, so today's UTC date cannot be read"
        )

    return civil_from_days(seconds // 86_400)


def civil_from_days(days: int) -> str:
    """The civil date `days` days after 1970-01-01, as `YYYY-MM-DD`.

    Howard Hinnant's `civil_from_days`: the era is a 400-year cycle, and the month is counted from
    March so that the leap day is the last day of the year and needs no special case. The divisions
    are the algorithm's, truncating rather than flooring, which is what Python's `//` is not.
    """
    days = days + 719_468
    era = _trunc(days if days >= 0 else days - 146_096, 146_097)
    day_of_era = days - era * 146_097
    year_of_era = _trunc(
        day_of_era
        - _trunc(day_of_era, 1_460)
        + _trunc(day_of_era, 36_524)
        - _trunc(day_of_era, 146_096),
        365,
    )
    year = year_of_era + era * 400
    day_of_year = day_of_era - (
        365 * year_of_era + _trunc(year_of_era, 4) - _trunc(year_of_era, 100)
    )
    month_prime = _trunc(5 * day_of_year + 2, 153)
    day = day_of_year - _trunc(153 * month_prime + 2, 5) + 1
    month = month_prime + 3 if month_prime < 10 else month_prime - 9
    year = year + 1 if month <= 2 else year

    return f"{year:04}-{month:02}-{day:02}"


def _trunc(left: int, right: int) -> int:
    """`left / right`, rounded toward zero, which is how the algorithm is written."""
    quotient = abs(left) // abs(right)

    return quotient if (left >= 0) == (right >= 0) else -quotient
