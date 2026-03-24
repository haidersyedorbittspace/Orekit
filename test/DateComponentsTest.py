# Python version translated from Java by Claude
# Original: org.orekit.time.DateComponentsTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import DateComponents, Month

INT_MAX_VALUE =  2147483647
INT_MIN_VALUE = -2147483648


class DateComponentsTest(unittest.TestCase):

    def testReferenceDates(self):
        reference = [
            [-4713, 12, 31, -2451546], [-4712,  1,  1, -2451545],
            [    0, 12, 31,  -730122], [    1,  1,  1,  -730121],
            [ 1500,  2, 28,  -182554], [ 1500,  2, 29,  -182553],
            [ 1500,  3,  1,  -182552], [ 1582, 10,  4,  -152385],
            [ 1582, 10, 15,  -152384], [ 1600,  2, 28,  -146039],
            [ 1600,  2, 29,  -146038], [ 1600,  3,  1,  -146037],
            [ 1700,  2, 28,  -109514], [ 1700,  3,  1,  -109513],
            [ 1800,  2, 28,   -72990], [ 1800,  3,  1,   -72989],
            [ 1858, 11, 15,   -51546], [ 1858, 11, 16,   -51545],
            [ 1999, 12, 31,       -1], [ 2000,  1,  1,        0],
            [ 2000,  2, 28,       58], [ 2000,  2, 29,       59],
            [ 2000,  3,  1,       60],
        ]
        for ref in reference:
            day = ref[3]
            date = DateComponents(DateComponents.J2000_EPOCH, day)
            self.assertEqual(ref[0], date.getYear())
            self.assertEqual(ref[1], date.getMonth())
            self.assertEqual(ref[2], date.getDay())

    def _first_week_monday(self, year):
        """Return the Monday of the first calendar week of the given year."""
        i = 0
        while True:
            i += 1
            d = DateComponents(year, 1, i)
            if d.getDayOfWeek() == 4:
                # first Thursday of the year; Monday is 3 days before
                return DateComponents(d, -3)

    def testCalendarWeek(self):
        self.assertEqual(52, DateComponents(1995,  1,  1).getCalendarWeek())
        self.assertEqual(52, DateComponents(1996, 12, 29).getCalendarWeek())
        self.assertEqual( 1, DateComponents(1996, 12, 30).getCalendarWeek())
        self.assertEqual( 1, DateComponents(1997,  1,  5).getCalendarWeek())
        self.assertEqual(52, DateComponents(1997, 12, 28).getCalendarWeek())
        self.assertEqual( 1, DateComponents(1997, 12, 29).getCalendarWeek())
        self.assertEqual( 1, DateComponents(1998,  1,  4).getCalendarWeek())
        self.assertEqual( 2, DateComponents(1998,  1,  5).getCalendarWeek())
        self.assertEqual(52, DateComponents(1998, 12, 27).getCalendarWeek())
        self.assertEqual(53, DateComponents(1998, 12, 28).getCalendarWeek())
        self.assertEqual(53, DateComponents(1999,  1,  3).getCalendarWeek())
        self.assertEqual( 1, DateComponents(1999,  1,  4).getCalendarWeek())

        first_week_mondays = [self._first_week_monday(1599 + i) for i in range(502)]
        start_day = first_week_mondays[0].getJ2000Day()
        end_day   = first_week_mondays[-1].getJ2000Day()
        index = 0
        day = start_day
        while day < end_day:
            d = DateComponents(day)
            if first_week_mondays[index + 1].compareTo(d) <= 0:
                index += 1
            delta = d.getJ2000Day() - first_week_mondays[index].getJ2000Day()
            self.assertEqual(1 + delta // 7, d.getCalendarWeek())
            day += 1

    def testWeekComponents(self):
        reference = [
            [1994, 52, 7, 1995,  1,  1],
            [1996, 52, 7, 1996, 12, 29],
            [1997,  1, 1, 1996, 12, 30],
            [1997,  1, 7, 1997,  1,  5],
            [1997, 52, 7, 1997, 12, 28],
            [1998,  1, 1, 1997, 12, 29],
            [1998,  1, 7, 1998,  1,  4],
            [1998,  2, 1, 1998,  1,  5],
            [1998, 52, 7, 1998, 12, 27],
            [1998, 53, 1, 1998, 12, 28],
            [1998, 53, 7, 1999,  1,  3],
            [1999,  1, 1, 1999,  1,  4],
            [1582, 40, 4, 1582, 10,  4],
            [1582, 40, 5, 1582, 10, 15],
            [1582, 51, 5, 1582, 12, 31],
            [1582, 51, 6, 1583,  1,  1],
            [1582, 51, 7, 1583,  1,  2],
            [1583,  1, 1, 1583,  1,  3],
        ]
        for ref in reference:
            date = DateComponents.createFromWeekComponents(ref[0], ref[1], ref[2])
            self.assertEqual(ref[3], date.getYear())
            self.assertEqual(ref[4], date.getMonth())
            self.assertEqual(ref[5], date.getDay())

    def testDayOfWeek(self):
        self.assertEqual(7, DateComponents(-4713, 12, 31).getDayOfWeek())
        self.assertEqual(1, DateComponents(-4712,  1,  1).getDayOfWeek())
        self.assertEqual(4, DateComponents( 1582, 10,  4).getDayOfWeek())
        self.assertEqual(5, DateComponents( 1582, 10, 15).getDayOfWeek())
        self.assertEqual(5, DateComponents( 1999, 12, 31).getDayOfWeek())
        self.assertEqual(6, DateComponents( 2000,  1,  1).getDayOfWeek())

    def testDayOfYear(self):
        self.assertEqual(  1, DateComponents(2003,  1,  1).getDayOfYear())
        self.assertEqual(365, DateComponents(2003, 12, 31).getDayOfYear())
        self.assertEqual(366, DateComponents(2004, 12, 31).getDayOfYear())
        self.assertEqual( 59, DateComponents(2003,  2, 28).getDayOfYear())
        self.assertEqual( 60, DateComponents(2003,  3,  1).getDayOfYear())
        self.assertEqual( 59, DateComponents(2004,  2, 28).getDayOfYear())
        self.assertEqual( 60, DateComponents(2004,  2, 29).getDayOfYear())
        self.assertEqual( 61, DateComponents(2004,  3,  1).getDayOfYear())
        self.assertEqual(269, DateComponents(2003,  9, 26).getDayOfYear())

    def testParse(self):
        self.assertEqual(-2451546, DateComponents.parseDate("-47131231").getJ2000Day())
        self.assertEqual(-2451546, DateComponents.parseDate("-4713-12-31").getJ2000Day())
        self.assertEqual(-2451545, DateComponents.parseDate("-47120101").getJ2000Day())
        self.assertEqual(-2451545, DateComponents.parseDate("-4712-01-01").getJ2000Day())
        self.assertEqual( -730122, DateComponents.parseDate("00001231").getJ2000Day())
        self.assertEqual( -730122, DateComponents.parseDate("0000-12-31").getJ2000Day())
        self.assertEqual( -730121, DateComponents.parseDate("00010101").getJ2000Day())
        self.assertEqual( -730121, DateComponents.parseDate("0001-01-01").getJ2000Day())
        self.assertEqual( -182554, DateComponents.parseDate("15000228").getJ2000Day())
        self.assertEqual( -182554, DateComponents.parseDate("1500-02-28").getJ2000Day())
        self.assertEqual( -182553, DateComponents.parseDate("15000229").getJ2000Day())
        self.assertEqual( -182553, DateComponents.parseDate("1500-02-29").getJ2000Day())
        self.assertEqual( -182552, DateComponents.parseDate("15000301").getJ2000Day())
        self.assertEqual( -182552, DateComponents.parseDate("1500-03-01").getJ2000Day())
        self.assertEqual( -152385, DateComponents.parseDate("15821004").getJ2000Day())
        self.assertEqual( -152385, DateComponents.parseDate("1582-10-04").getJ2000Day())
        self.assertEqual( -152385, DateComponents.parseDate("1582W404").getJ2000Day())
        self.assertEqual( -152385, DateComponents.parseDate("1582-W40-4").getJ2000Day())
        self.assertEqual( -152384, DateComponents.parseDate("15821015").getJ2000Day())
        self.assertEqual( -152384, DateComponents.parseDate("1582-10-15").getJ2000Day())
        self.assertEqual( -152384, DateComponents.parseDate("1582W405").getJ2000Day())
        self.assertEqual( -152384, DateComponents.parseDate("1582-W40-5").getJ2000Day())
        self.assertEqual( -146039, DateComponents.parseDate("16000228").getJ2000Day())
        self.assertEqual( -146039, DateComponents.parseDate("1600-02-28").getJ2000Day())
        self.assertEqual( -146038, DateComponents.parseDate("16000229").getJ2000Day())
        self.assertEqual( -146038, DateComponents.parseDate("1600-02-29").getJ2000Day())
        self.assertEqual( -146037, DateComponents.parseDate("1600-03-01").getJ2000Day())
        self.assertEqual( -109514, DateComponents.parseDate("17000228").getJ2000Day())
        self.assertEqual( -109514, DateComponents.parseDate("1700-02-28").getJ2000Day())
        self.assertEqual( -109513, DateComponents.parseDate("17000301").getJ2000Day())
        self.assertEqual( -109513, DateComponents.parseDate("1700-03-01").getJ2000Day())
        self.assertEqual(  -72990, DateComponents.parseDate("18000228").getJ2000Day())
        self.assertEqual(  -72990, DateComponents.parseDate("1800-02-28").getJ2000Day())
        self.assertEqual(  -72989, DateComponents.parseDate("18000301").getJ2000Day())
        self.assertEqual(  -72989, DateComponents.parseDate("1800-03-01").getJ2000Day())
        self.assertEqual(  -51546, DateComponents.parseDate("18581115").getJ2000Day())
        self.assertEqual(  -51546, DateComponents.parseDate("1858-11-15").getJ2000Day())
        self.assertEqual(  -51545, DateComponents.parseDate("18581116").getJ2000Day())
        self.assertEqual(  -51545, DateComponents.parseDate("1858-11-16").getJ2000Day())
        self.assertEqual(      -1, DateComponents.parseDate("19991231").getJ2000Day())
        self.assertEqual(      -1, DateComponents.parseDate("1999-12-31").getJ2000Day())
        self.assertEqual(       0, DateComponents.parseDate("20000101").getJ2000Day())
        self.assertEqual(       0, DateComponents.parseDate("2000-01-01").getJ2000Day())
        self.assertEqual(       0, DateComponents.parseDate("2000001").getJ2000Day())
        self.assertEqual(       0, DateComponents.parseDate("2000-001").getJ2000Day())
        self.assertEqual(       0, DateComponents.parseDate("1999-W52-6").getJ2000Day())
        self.assertEqual(       0, DateComponents.parseDate("1999W526").getJ2000Day())
        self.assertEqual(      58, DateComponents.parseDate("20000228").getJ2000Day())
        self.assertEqual(      58, DateComponents.parseDate("2000-02-28").getJ2000Day())
        self.assertEqual(      59, DateComponents.parseDate("20000229").getJ2000Day())
        self.assertEqual(      59, DateComponents.parseDate("2000-02-29").getJ2000Day())
        self.assertEqual(      60, DateComponents.parseDate("20000301").getJ2000Day())
        self.assertEqual(      60, DateComponents.parseDate("2000-03-01").getJ2000Day())

    def testMonth(self):
        self.assertEqual(-51546, DateComponents(1858, Month.NOVEMBER, 15).getJ2000Day())
        self.assertEqual(-51546, DateComponents(1858, Month.parseMonth("Nov"), 15).getJ2000Day())
        self.assertEqual(Month.NOVEMBER, DateComponents.MODIFIED_JULIAN_EPOCH.getMonthEnum())
        self.assertEqual(Month.JANUARY, DateComponents.J2000_EPOCH.getMonthEnum())

    def testISO8601Examples(self):
        self.assertEqual(-5377, DateComponents.parseDate("19850412").getJ2000Day())
        self.assertEqual(-5377, DateComponents.parseDate("1985-04-12").getJ2000Day())
        self.assertEqual(-5377, DateComponents.parseDate("1985102").getJ2000Day())
        self.assertEqual(-5377, DateComponents.parseDate("1985-102").getJ2000Day())
        self.assertEqual(-5377, DateComponents.parseDate("1985W155").getJ2000Day())
        self.assertEqual(-5377, DateComponents.parseDate("1985-W15-5").getJ2000Day())

    def testComparisons(self):
        dates = [
            [DateComponents(2003,  1,  1), DateComponents(2003,   1)],
            [DateComponents(2003,  2, 28), DateComponents(2003,  59)],
            [DateComponents(2003,  3,  1), DateComponents(2003,  60)],
            [DateComponents(2003,  9, 26), DateComponents(2003, 269)],
            [DateComponents(2003, 12, 31), DateComponents(2003, 365)],
            [DateComponents(2004,  2, 28), DateComponents(2004,  59)],
            [DateComponents(2004,  2, 29), DateComponents(2004,  60)],
            [DateComponents(2004,  3,  1), DateComponents(2004,  61)],
            [DateComponents(2004, 12, 31), DateComponents(2004, 366)],
        ]
        for i in range(len(dates)):
            for j in range(len(dates)):
                if dates[i][0].compareTo(dates[j][1]) < 0:
                    self.assertGreater(dates[j][1].compareTo(dates[i][0]), 0)
                    self.assertNotEqual(dates[i][0], dates[j][1])
                    self.assertNotEqual(dates[j][1], dates[i][0])
                    self.assertLess(i, j)
                elif dates[i][0].compareTo(dates[j][1]) > 0:
                    self.assertLess(dates[j][1].compareTo(dates[i][0]), 0)
                    self.assertNotEqual(dates[i][0], dates[j][1])
                    self.assertNotEqual(dates[j][1], dates[i][0])
                    self.assertGreater(i, j)
                else:
                    self.assertEqual(0, dates[j][1].compareTo(dates[i][0]))
                    self.assertEqual(dates[i][0], dates[j][1])
                    self.assertEqual(dates[j][1], dates[i][0])
                    self.assertEqual(dates[i][0].hashCode(), dates[j][1].hashCode())
                    self.assertEqual(i, j)

    def testSymmetry(self):
        self._check_symmetry(-2460000,  20000)
        self._check_symmetry( -740000,  20000)
        self._check_symmetry( -185000, 200000)

    def _check_symmetry(self, start, n):
        for i in range(start, start + n):
            date1 = DateComponents(DateComponents.J2000_EPOCH, i)
            self.assertEqual(i, date1.getJ2000Day())
            date2 = DateComponents(date1.getYear(), date1.getMonth(), date1.getDay())
            self.assertEqual(i, date2.getJ2000Day())

    def testString(self):
        self.assertEqual("2000-01-01",   DateComponents(DateComponents.J2000_EPOCH, 0).toString())
        self.assertEqual("-4713-12-31",  DateComponents(DateComponents.J2000_EPOCH, -2451546).toString())

    def testConstructorDoYYearBoundaries(self):
        self.assertIsNotNone(DateComponents(2003,   1))
        self.assertIsNotNone(DateComponents(2003, 365))
        self.assertIsNotNone(DateComponents(2004,   1))
        self.assertIsNotNone(DateComponents(2004, 366))

    def testConstructorBadDayA(self):
        with self.assertRaises(Exception):
            DateComponents(2003, 0)

    def testConstructorBadDayB(self):
        with self.assertRaises(Exception):
            DateComponents(2003, 366)

    def testConstructorBadDayC(self):
        with self.assertRaises(Exception):
            DateComponents(2004, 0)

    def testConstructorBadDayE(self):
        with self.assertRaises(Exception):
            DateComponents(2004, 367)

    def testConstructorBadWeek(self):
        with self.assertRaises(Exception):
            DateComponents.createFromWeekComponents(2008, 53, 1)

    def testConstructorBadDayOfWeek1(self):
        with self.assertRaises(Exception):
            DateComponents.createFromWeekComponents(2008, 43, 0)

    def testConstructorBadDayOfWeek2(self):
        with self.assertRaises(Exception):
            DateComponents.createFromWeekComponents(2008, 43, 8)

    def testConstructorBadString(self):
        with self.assertRaises(Exception):
            DateComponents.parseDate("197-05-01")

    def testWellFormed(self):
        self._check_well_formed(-4800, -4700, -2483687, -2446797)
        self._check_well_formed(   -5,     5,  -732313,  -728296)
        self._check_well_formed( 1580,  1605,  -153392,  -143906)
        self._check_well_formed( 1695,  1705,  -111398,  -107382)
        self._check_well_formed( 1795,  1805,   -74874,   -70858)
        self._check_well_formed( 1895,  1905,   -38350,   -34334)
        self._check_well_formed( 1995,  2005,    -1826,     2191)

    def _check_well_formed(self, start_year, end_year, start_j2000, end_j2000):
        common_length = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        leap_length   = [0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

        k = start_j2000
        for year in range(start_year, end_year + 1):
            for month in range(0, 14):
                for day in range(0, 33):
                    expected_ill_formed = False
                    if month < 1 or month > 12:
                        expected_ill_formed = True
                    elif year == 1582 and month == 10 and 4 < day < 15:
                        expected_ill_formed = True
                    elif year < 1582 and year % 4 == 0:
                        if day < 1 or day > leap_length[month]:
                            expected_ill_formed = True
                    elif year >= 1582 and year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
                        if day < 1 or day > leap_length[month]:
                            expected_ill_formed = True
                    else:
                        if day < 1 or day > common_length[month]:
                            expected_ill_formed = True

                    try:
                        date = DateComponents(year, month, day)
                        self.assertEqual(k, date.getJ2000Day())
                        k += 1
                        self.assertFalse(expected_ill_formed)
                    except Exception:
                        self.assertTrue(expected_ill_formed)

        self.assertEqual(end_j2000, k - 1)

    def testMJD(self):
        self.assertEqual(    0, DateComponents.MODIFIED_JULIAN_EPOCH.getMJD())
        self.assertEqual(37665, DateComponents(1962,  1,  1).getMJD())
        self.assertEqual(54600, DateComponents(2008,  5, 14).getMJD())

    def testMaxDate(self):
        self.assertEqual(5881610,      DateComponents.MAX_EPOCH.getYear())
        self.assertEqual(      7,      DateComponents.MAX_EPOCH.getMonth())
        self.assertEqual(     11,      DateComponents.MAX_EPOCH.getDay())
        self.assertEqual(INT_MAX_VALUE, DateComponents.MAX_EPOCH.getJ2000Day())
        self.assertEqual(5881610,      DateComponents(5881610, 7, 11).getYear())
        self.assertEqual(      7,      DateComponents(5881610, 7, 11).getMonth())
        self.assertEqual(     11,      DateComponents(5881610, 7, 11).getDay())
        self.assertEqual(INT_MAX_VALUE, DateComponents(5881610, 7, 11).getJ2000Day())
        self.assertEqual(5881610,      DateComponents(INT_MAX_VALUE).getYear())
        self.assertEqual(      7,      DateComponents(INT_MAX_VALUE).getMonth())
        self.assertEqual(     11,      DateComponents(INT_MAX_VALUE).getDay())
        self.assertEqual(INT_MAX_VALUE, DateComponents(INT_MAX_VALUE).getJ2000Day())

    def testMinDate(self):
        self.assertEqual(-5877490,     DateComponents.MIN_EPOCH.getYear())
        self.assertEqual(       3,     DateComponents.MIN_EPOCH.getMonth())
        self.assertEqual(       3,     DateComponents.MIN_EPOCH.getDay())
        self.assertEqual(INT_MIN_VALUE, DateComponents.MIN_EPOCH.getJ2000Day())
        self.assertEqual(-5877490,     DateComponents(-5877490, 3, 3).getYear())
        self.assertEqual(       3,     DateComponents(-5877490, 3, 3).getMonth())
        self.assertEqual(       3,     DateComponents(-5877490, 3, 3).getDay())
        self.assertEqual(INT_MIN_VALUE, DateComponents(-5877490, 3, 3).getJ2000Day())
        self.assertEqual(-5877490,     DateComponents(INT_MIN_VALUE).getYear())
        self.assertEqual(       3,     DateComponents(INT_MIN_VALUE).getMonth())
        self.assertEqual(       3,     DateComponents(INT_MIN_VALUE).getDay())
        self.assertEqual(INT_MIN_VALUE, DateComponents(INT_MIN_VALUE).getJ2000Day())


if __name__ == '__main__':
    unittest.main()
