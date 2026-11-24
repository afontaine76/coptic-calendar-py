# coptic-calendar-py

Convert dates between the Coptic and Gregorian calendars.

```python
import datetime
from coptic_calendar_py import CopticDate, gregorian_to_coptic, coptic_to_gregorian

# Gregorian to Coptic
gregorian = datetime.date(2024, 1, 1)
coptic = gregorian_to_coptic(gregorian)
print(coptic)            # CopticDate(1740, 4, 22)
print(coptic.year)       # 1740

# Coptic to Gregorian
other = CopticDate(1740, 1, 1)
print(coptic_to_gregorian(other))  # 2023-09-11
```

The Coptic calendar is the liturgical calendar of the Coptic Orthodox Church.  Its
epoch is 29 August 284 CE (Julian), and its leap-year rule is the Alexandrian
rule: a Coptic year is a leap year when `(year + 1) % 4 == 3`.  This library
implements that rule directly, so it does not depend on the Gregorian calendar's
leap rule for Coptic dates.

## Why this exists

Most calendar libraries treat the Coptic calendar as a thin wrapper around the
Julian calendar.  That works for recent dates but drifts for dates far from the
present because the Coptic and Julian leap rules are not identical in every
century.  This library stores dates as a Gregorian ordinal and applies the
Coptic leap rule explicitly, which keeps the conversion exact for any date at
or after the Coptic epoch.

## The awkward edge

The Coptic calendar has a short thirteenth month, *Nasie*, with five days in
common years and six in leap years.  A date like `CopticDate(1739, 13, 6)` is
invalid because 1739 is not a leap year; the constructor raises `ValueError`.
Dates before the Coptic epoch (29 August 284 CE) are also rejected rather than
silently producing a negative ordinal.

## API

- `CopticDate(year, month, day)` — construct a Coptic date.  Raises `ValueError`
  for invalid dates.
- `CopticDate.to_gregorian()` — return the equivalent `datetime.date`.
- `CopticDate.from_gregorian(date)` — class method; accepts a `datetime.date`.
- `gregorian_to_coptic(date)` — wrapper around `CopticDate.from_gregorian`.
- `coptic_to_gregorian(date)` — wrapper around `CopticDate.to_gregorian`.

`CopticDate` instances are immutable and hashable.  Comparisons and hashing use
the underlying Gregorian ordinal, so ordering is chronological.
