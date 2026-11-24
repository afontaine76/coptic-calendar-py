import datetime
import unittest

from coptic_calendar_py import CopticDate, coptic_to_gregorian, gregorian_to_coptic


class TestCopticDate(unittest.TestCase):
    def test_epoch(self):
        # The Coptic epoch is 29 August 284 CE (Gregorian proleptic).
        d = CopticDate(1, 1, 1)
        self.assertEqual(d.to_gregorian(), datetime.date(284, 8, 29))

    def test_round_trip_gregorian(self):
        for date in (
            datetime.date(284, 8, 29),
            datetime.date(2024, 2, 29),
            datetime.date(2000, 1, 1),
            datetime.date(1900, 12, 31),
            datetime.date(2100, 3, 1),
        ):
            with self.subTest(date=date):
                c = gregorian_to_coptic(date)
                self.assertEqual(c.to_gregorian(), date)

    def test_round_trip_coptic(self):
        for y, m, d in ((1, 1, 1), (1738, 13, 6), (1739, 13, 5), (1740, 1, 1)):
            with self.subTest(year=y, month=m, day=d):
                c = CopticDate(y, m, d)
                g = c.to_gregorian()
                c2 = gregorian_to_coptic(g)
                self.assertEqual(c2, c)

    def test_leap_year_nasie(self):
        # Coptic year 1739 is a leap year: (1739 + 1) % 4 == 0 -> not leap.
        # Wait, rule is (y + 1) % 4 == 3.  1739 + 1 = 1740, 1740 % 4 = 0,
        # so 1739 is not leap.  Year 1738 + 1 = 1739, 1739 % 4 = 3, so 1738
        # is leap.  Use 1738.
        leap = CopticDate(1738, 13, 6)
        self.assertEqual(leap.month, 13)
        self.assertEqual(leap.day, 6)
        # A non-leap year has only five days in Nasie.
        with self.assertRaises(ValueError):
            CopticDate(1739, 13, 6)

    def test_invalid_dates(self):
        for y, m, d in ((1, 0, 1), (1, 14, 1), (1, 1, 0), (1, 1, 31), (1, 13, 7)):
            with self.subTest(year=y, month=m, day=d):
                with self.assertRaises(ValueError):
                    CopticDate(y, m, d)

    def test_comparison_and_hash(self):
        a = CopticDate(1, 1, 1)
        b = CopticDate(1, 1, 2)
        self.assertLess(a, b)
        self.assertLessEqual(a, b)
        self.assertGreater(b, a)
        self.assertGreaterEqual(b, a)
        self.assertNotEqual(a, b)
        self.assertEqual(hash(a), hash(CopticDate(1, 1, 1)))
        self.assertNotEqual(a, object())

    def test_repr(self):
        self.assertEqual(repr(CopticDate(1739, 5, 12)), "CopticDate(1739, 5, 12)")

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            CopticDate.from_gregorian("2024-01-01")
        with self.assertRaises(TypeError):
            coptic_to_gregorian(datetime.date(2024, 1, 1))

    def test_gregorian_to_coptic_wrapper(self):
        d = datetime.date(2024, 1, 1)
        c = gregorian_to_coptic(d)
        self.assertIsInstance(c, CopticDate)
        self.assertEqual(c.to_gregorian(), d)

    def test_coptic_to_gregorian_wrapper(self):
        c = CopticDate(1740, 1, 1)
        g = coptic_to_gregorian(c)
        self.assertIsInstance(g, datetime.date)
        self.assertEqual(g, c.to_gregorian())

    def test_before_epoch(self):
        with self.assertRaises(ValueError):
            CopticDate.from_gregorian(datetime.date(284, 8, 28))

    def test_month_13_non_leap(self):
        c = CopticDate(1739, 13, 5)
        self.assertEqual(c.month, 13)
        self.assertEqual(c.day, 5)
        with self.assertRaises(ValueError):
            CopticDate(1739, 13, 6)


if __name__ == "__main__":
    unittest.main()
