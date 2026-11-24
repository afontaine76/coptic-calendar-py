"""Public API for coptic-calendar-py.

Exports the CopticDate class and the two conversion helpers.  The package
intentionally has no third-party dependencies so it can be vendored into
projects that cannot install wheels.
"""

from .core import CopticDate, gregorian_to_coptic, coptic_to_gregorian

__all__ = ["CopticDate", "gregorian_to_coptic", "coptic_to_gregorian"]
