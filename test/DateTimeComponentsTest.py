"""
Translated from Java DateTimeComponentsTest.java
"""
import math
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from java.util.concurrent import TimeUnit  # noqa: E402
from org.orekit.time import DateTimeComponents, DateComponents, TimeComponents, Month  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402


class DateTimeComponentsTest(unittest.TestCase):

    def testComparisons(self):
        dates = [
            DateTimeComponents(2003,  1,  1, 7, 15, 33.0),
            DateTimeComponents(2003,  1,  1, 7, 15, 34.0),
            DateTimeComponents(2003,  1,  1, 7, 16, 34.0),
            DateTimeComponents(2003,  1,  1, 8, 16, 34.0),
            DateTimeComponents(2003,  1,  2, 8, 16, 34.0),
            DateTimeComponents(2003,  2,  2, 8, 16, 34.0),
            DateTimeComponents(2004,  2,  2, 8, 16, 34.0),
        ]
        for i in range(len(dates)):
            for j in range(len(dates)):
                self.assertEqual(i  < j, dates[i].compareTo(dates[j])  < 0)
                self.assertEqual(i  > j, dates[j].compareTo(dates[i])  < 0)
                self.assertEqual(i == j, dates[i].compareTo(dates[j]) == 0)
                self.assertEqual(i  > j, dates[i].compareTo(dates[j])  > 0)
                self.assertEqual(i  < j, dates[j].compareTo(dates[i])  > 0)

    def testOffset(self):
        reference = DateTimeComponents(2005, 12, 31, 23, 59, 59.0)
        expected  = DateTimeComponents(2006,  1,  1,  0,  0,  0.0)
        self.assertEqual(expected, DateTimeComponents(reference, 1.0))

    def testSymmetry(self):
        reference1 = DateTimeComponents(2005, 12, 31, 12, 0, 0.0)
        reference2 = DateTimeComponents(2006,  1,  1,  1, 2, 3.0)
        dt = -100000.0
        while dt < 100000:
            self.assertAlmostEqual(dt, DateTimeComponents(reference1, dt).offsetFrom(reference1), delta=1.0e-15)
            self.assertAlmostEqual(dt, DateTimeComponents(reference2, dt).offsetFrom(reference2), delta=1.0e-15)
            dt += 100

    def testString(self):
        date = DateTimeComponents(DateComponents.J2000_EPOCH, TimeComponents.H12)
        self.assertEqual("2000-01-01T12:00:00.000+00:00", date.toString())

    def testMonth(self):
        self.assertEqual(DateTimeComponents(2011, 2, 23),
                         DateTimeComponents(2011, Month.FEBRUARY, 23))
        self.assertEqual(DateTimeComponents(2011, 2, 23, 1, 2, 3.4),
                         DateTimeComponents(2011, Month.FEBRUARY, 23, 1, 2, 3.4))

    def testParse(self):
        s = "2000-01-02T03:04:05.000"
        self.assertEqual(s, DateTimeComponents.parseDateTime(s).toStringWithoutUtcOffset())
        s = "2000-01-02T03:04:05.000+00:00"
        self.assertEqual(s, DateTimeComponents.parseDateTime(s).toString())

    def testBadDay(self):
        with self.assertRaises(Exception):
            DateTimeComponents.parseDateTime("2000-02-30T03:04:05.000+00:00")

    def testLocalTime(self):
        dtc = DateTimeComponents.parseDateTime("2000-02-29T03:04:05.000+00:01")
        self.assertEqual(1, dtc.getTime().getMinutesFromUTC())

    def testToStringRfc3339(self):
        m = 779  # 12 hours, 59 minutes
        sixty_one = FastMath.nextDown(61.0)

        self._check_rfc(2009, 1, 1, 12, 0, 0.0, m, "2009-01-01T12:00:00+12:59")
        self._check_rfc(2009, 1, 1, 12, 0, 0.0, -m, "2009-01-01T12:00:00-12:59")
        self._check_rfc(2009, 1, 1, 12, 0, 0.0, 1, "2009-01-01T12:00:00+00:01")
        self._check_rfc(2009, 1, 1, 12, 0, 0.0, -1, "2009-01-01T12:00:00-00:01")
        self._check_rfc(2009, 1, 1, 0, 0, 0.0, 59, "2009-01-01T00:00:00+00:59")
        self._check_rfc(2009, 1, 1, 0, 0, 0.0, -59, "2009-01-01T00:00:00-00:59")
        self._check_rfc(2009, 1, 1, 0, 0, 0.0, 0, "2009-01-01T00:00:00Z")
        self._check_rfc(2009, 1, 2, 1, 0, 0.0, 60, "2009-01-02T01:00:00+01:00")
        self._check_rfc(2009, 1, 1, 23, 0, 0.0, -60, "2009-01-01T23:00:00-01:00")
        self._check_rfc(2009, 12, 31, 23, 59, sixty_one, m, "2009-12-31T23:59:60.999999999999992895+12:59")
        self._check_rfc(2009, 12, 31, 23, 59, sixty_one, -m, "2009-12-31T23:59:60.999999999999992895-12:59")
        self._check_rfc(9999, 2, 3, 4, 5, 60.5, 60, "9999-02-03T04:05:60.5+01:00")
        self._check_rfc(9999, 2, 3, 4, 5, 60.5, -60, "9999-02-03T04:05:60.5-01:00")
        self._check_rfc(2009, 1, 1, 12, 0, 0.0, 100*60, "2009-01-01T12:00:00+100:00")
        self._check_rfc(2009, 1, 1, 12, 0, 0.0, -100*60, "2009-01-01T12:00:00-100:00")
        self._check_rfc(-1, 1, 1, 12, 0, 0.0, m, "-001-01-01T12:00:00+12:59")
        self._check_rfc(-1, 1, 1, 12, 0, 0.0, -m, "-001-01-01T12:00:00-12:59")
        self._check_rfc(-1000, 1, 1, 12, 0, 0.0, m, "-1000-01-01T12:00:00+12:59")
        self._check_rfc(-1000, 1, 1, 12, 0, 0.0, -m, "-1000-01-01T12:00:00-12:59")

    def _check_rfc(self, year, month, day, hour, minute, second, minutes_from_utc, expected):
        actual = DateTimeComponents(
            DateComponents(year, month, day),
            TimeComponents(hour, minute, second, minutes_from_utc))
        self.assertEqual(expected, actual.toStringRfc3339())

    def testToStringRounding(self):
        self._check_rounding(2015, 9, 30, 7, 54, 60 - 9.094947e-13, 60,
                             "2015-09-30T07:54:59.99999999999909+00:00",
                             "2015-09-30T07:55:00.000+00:00",
                             "2015-09-30T07:55:00+00:00")
        self._check_rounding(2008, 2, 29, 23, 59, 59.9994, 60,
                             "2008-02-29T23:59:59.99940000000000+00:00",
                             "2008-02-29T23:59:59.999+00:00",
                             "2008-03-01T00:00:00+00:00")
        self._check_rounding(2008, 2, 29, 23, 59, 59.9996, 60,
                             "2008-02-29T23:59:59.99960000000000+00:00",
                             "2008-03-01T00:00:00.000+00:00",
                             "2008-03-01T00:00:00+00:00")
        self._check_rounding(2015, 6, 30, 23, 59, 59.999999, 61,
                             "2015-06-30T23:59:59.99999900000000+00:00",
                             "2015-06-30T23:59:60.000+00:00",
                             "2015-06-30T23:59:60+00:00")
        self._check_rounding(2015, 6, 30, 23, 59, 60.5, 61,
                             "2015-06-30T23:59:60.50000000000000+00:00",
                             "2015-06-30T23:59:60.500+00:00",
                             "2015-07-01T00:00:00+00:00")

    def _check_rounding(self, year, month, day, hour, minute, second,
                        minute_duration, full, medium, shor):
        dtc = DateTimeComponents(year, month, day, hour, minute, second)
        self.assertEqual(medium, dtc.toString(minute_duration))
        self.assertEqual(medium, dtc.toString(minute_duration, 3))
        self.assertEqual(shor,   dtc.toString(minute_duration, 0))
        self.assertEqual(full,   dtc.toString(minute_duration, 14))

    def testToStringRoundingUtcOffset(self):
        dtc = DateTimeComponents(DateComponents(2000, 12, 31), TimeComponents(23, 59, 59.9, -92))
        self.assertEqual("2000-12-31T23:59:59.900-01:32", dtc.toString(60))
        self.assertEqual("2000-12-31T23:59:59.900-01:32", dtc.toString(60, 3))
        self.assertEqual("2001-01-01T00:00:00-01:32",     dtc.toString(60, 0))
        self.assertEqual("2000-12-31T23:59:59.90000000000000-01:32", dtc.toString(60, 14))

    def testToStringWithoutUtcOffsetRoundingUtcOffset(self):
        dtc = DateTimeComponents(DateComponents(2000, 12, 31), TimeComponents(23, 59, 59.9, -92))
        self.assertEqual("2000-12-31T23:59:59.900",   dtc.toStringWithoutUtcOffset(60, 3))
        self.assertEqual("2001-01-01T00:00:00",        dtc.toStringWithoutUtcOffset(60, 0))
        self.assertEqual("2000-12-31T23:59:59.90000000000000", dtc.toStringWithoutUtcOffset(60, 14))

    def testOffsetFromWithTimeUnit(self):
        reference = DateTimeComponents(2023, 1, 1, 23, 13, 59.12334567)
        for time_unit in TimeUnit.values():
            self.assertEqual(0, reference.offsetFrom(reference, time_unit))

            day_in_time_unit = time_unit.convert(int(Constants.JULIAN_DAY), TimeUnit.SECONDS)
            for i in range(1, 366):
                minus_days = DateTimeComponents(reference, -i, TimeUnit.DAYS)
                plus_days  = DateTimeComponents(reference,  i, TimeUnit.DAYS)
                self.assertEqual( i * day_in_time_unit, reference.offsetFrom(minus_days, time_unit))
                self.assertEqual(-i * day_in_time_unit, reference.offsetFrom(plus_days,  time_unit))

            ns = 1
            while ns <= 1_000_000_000:
                minus = DateTimeComponents(reference, -ns, TimeUnit.NANOSECONDS)
                plus  = DateTimeComponents(reference,  ns, TimeUnit.NANOSECONDS)

                delta_in_time_unit = ns / float(time_unit.toNanos(1))
                self.assertEqual(FastMath.round(delta_in_time_unit),
                                 reference.offsetFrom(minus, time_unit),
                                 msg="TimeUnit: {}, ns: {}".format(time_unit, ns))
                self.assertEqual(FastMath.round(-delta_in_time_unit),
                                 reference.offsetFrom(plus,  time_unit),
                                 msg="TimeUnit: {}, ns: {}".format(time_unit, ns))
                ns += 1_000_000


if __name__ == '__main__':
    unittest.main()
