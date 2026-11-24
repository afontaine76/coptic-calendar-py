"""Conversion between the Coptic and Gregorian calendars.

The Coptic calendar is the liturgical calendar of the Coptic Orthodox Church.
Its epoch is 29 August 284 CE (Julian), the Era of the Martyrs.  Years are
counted from that epoch.  A Coptic year has twelve 30-day months followed by
a short thirteenth month (Nasie) of five days, or six in a leap year.

Leap years are determined by the Alexandrian rule: a Coptic year is a leap
year when the remainder of (year + 1) divided by 4 is 3.  This is equivalent
to the Julian rule but expressed on the Coptic year number.

This module stores dates as a proleptic Gregorian ordinal using the standard
library's ``datetime.date``.  The Coptic epoch in Gregorian terms is
29 August 284 CE, which is Gregorian ordinal 103605.  The conversion is a
straightforward offset in days because both calendars are solar and neither
has a floating leap rule that depends on observation.
"""

from __future__ import annotations

import datetime
from typing import Tuple

__all__ = ["CopticDate", "gregorian_to_coptic", "coptic_to_gregorian"]

# Gregorian ordinal of 29 August 284 CE, the first day of the Coptic epoch.
_COPTIC_EPOCH_ORDINAL = datetime.date(284, 8, 29).toordinal()

# The Gregorian ordinal of 1 January 1 CE is 1.  The Coptic epoch is after
# that, so the offset is positive.


def _is_coptic_leap(year: int) -> bool:
    """Return True if the given Coptic year has six days in Nasie.

    The rule (year + 1) % 4 == 3 is the Alexandrian computus.  It is used
    instead of a Gregorian-style rule because the Coptic calendar follows the
    older Alexandrian reckoning.
    """
    return (year + 1) % 4 == 3


def _coptic_year_length(year: int) -> int:
    """Number of days in a Coptic year (365 or 366)."""
    return 366 if _is_coptic_leap(year) else 365


def _days_before_coptic_year(year: int) -> int:
    """Number of days from the Coptic epoch to the start of ``year``.

    The calculation is done by counting the number of leap years before
    ``year`` and adding 365 days per year.  This avoids iterating over every
    year, which would be slow for large year numbers.
    """
    # Years from the epoch (year 1) up to but not including ``year``.
    n = year - 1
    # Number of leap years in [1, year).  A leap year satisfies
    # (y + 1) % 4 == 3, i.e. y % 4 == 2.  Counting those in [1, n] is
    # equivalent to counting multiples of 4 in [3, n+1].
    leaps = (n + 2) // 4
    return 365 * n + leaps


def _coptic_to_ordinal(year: int, month: int, day: int) -> int:
    """Convert a Coptic date to a Gregorian ordinal.

    Raises ValueError if the date is invalid for the Coptic calendar.
    """
    if not (1 <= month <= 13):
        raise ValueError("month must be in 1..13")
    if day < 1:
        raise ValueError("day must be positive")
    if month == 13:
        month_length = 6 if _is_coptic_leap(year) else 5
    else:
        month_length = 30
    if day > month_length:
        raise ValueError(
            f"day {day} is out of range for Coptic month {month} of year {year}"
        )
    days = _days_before_coptic_year(year)
    days += (month - 1) * 30
    if month == 13:
        # The 13th month follows the twelve 30-day months.
        days += 0
    days += day - 1
    return _COPTIC_EPOCH_ORDINAL + days


def _ordinal_to_coptic(ordinal: int) -> Tuple[int, int, int]:
    """Convert a Gregorian ordinal to a Coptic (year, month, day)."""
    days = ordinal - _COPTIC_EPOCH_ORDINAL
    if days < 0:
        raise ValueError("date is before the Coptic epoch")
    # Estimate the year using the average year length.  The estimate is then
    # corrected by walking at most one year in either direction.  This keeps
    # the function O(1) for all practical inputs.
    year = days // 365 + 1
    while _days_before_coptic_year(year) > days:
        year -= 1
    while _days_before_coptic_year(year + 1) <= days:
        year += 1
    day_of_year = days - _days_before_coptic_year(year)
    month = day_of_year // 30 + 1
    day = day_of_year % 30 + 1
    if month == 13:
        # day_of_year for month 13 is 360..365 (or 360..366 in leap years).
        # The formula above gives month 13 and day 1..6, which is correct.
        pass
    return year, month, day


class CopticDate:
    """A date in the Coptic calendar.

    Instances are immutable.  Comparison and hashing are based on the
    underlying Gregorian ordinal, so a CopticDate can be compared with
    another CopticDate but not with a datetime.date.  Use
    :meth:`to_gregorian` for that.
    """

    __slots__ = ("_year", "_month", "_day", "_ordinal")

    def __init__(self, year: int, month: int, day: int) -> None:
        """Create a Coptic date.

        Raises ValueError if the date does not exist in the Coptic calendar.
        """
        ordinal = _coptic_to_ordinal(year, month, day)
        self._year = year
        self._month = month
        self._day = day
        self._ordinal = ordinal

    @property
    def year(self) -> int:
        return self._year

    @property
    def month(self) -> int:
        return self._month

    @property
    def day(self) -> int:
        return self._day

    def to_gregorian(self) -> datetime.date:
        """Return the equivalent Gregorian date as ``datetime.date``."""
        return datetime.date.fromordinal(self._ordinal)

    @classmethod
    def from_gregorian(cls, date: datetime.date) -> "CopticDate":
        """Create a CopticDate from a ``datetime.date``.

        The argument must be a ``datetime.date`` (or subclass).  A
        ``datetime.datetime`` is accepted because it is a subclass, but the
        time component is ignored.
        """
        if not isinstance(date, datetime.date):
            raise TypeError("date must be a datetime.date instance")
        year, month, day = _ordinal_to_coptic(date.toordinal())
        return cls(year, month, day)

    def __repr__(self) -> str:
        return f"CopticDate({self._year}, {self._month}, {self._day})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CopticDate):
            return NotImplemented
        return self._ordinal == other._ordinal

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, CopticDate):
            return NotImplemented
        return self._ordinal < other._ordinal

    def __le__(self, other: object) -> bool:
        if not isinstance(other, CopticDate):
            return NotImplemented
        return self._ordinal <= other._ordinal

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, CopticDate):
            return NotImplemented
        return self._ordinal > other._ordinal

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, CopticDate):
            return NotImplemented
        return self._ordinal >= other._ordinal

    def __hash__(self) -> int:
        return hash(self._ordinal)


def gregorian_to_coptic(date: datetime.date) -> CopticDate:
    """Convert a Gregorian date to a CopticDate.

    This is a thin wrapper around :meth:`CopticDate.from_gregorian` for
    symmetry with :func:`coptic_to_gregorian`.
    """
    return CopticDate.from_gregorian(date)


def coptic_to_gregorian(date: CopticDate) -> datetime.date:
    """Convert a CopticDate to a Gregorian ``datetime.date``."""
    if not isinstance(date, CopticDate):
        raise TypeError("date must be a CopticDate instance")
    return date.to_gregorian()
