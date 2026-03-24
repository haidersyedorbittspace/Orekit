# Python version translated from Java by Claude
# Original: org.orekit.time.TimeComponentsTest
#
# Notes:
# - testFromSeconds and testTimeComponentsIntDouble658 use TimeOffset constructors and
#   OrekitIllegalArgumentException.getSpecifier() — translated using basic exception checks
# - testTimeComponentsDouble658 uses FastMath.nextDown/nextUp — translated with math.nextafter
# - Hamcrest MatcherAssert.assertThat → self.assertEqual

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import TimeComponents, TimeOffset
from org.hipparchus.util import FastMath


class TimeComponentsTest(unittest.TestCase):

    def testOutOfRangeA(self):
        with self.assertRaises(Exception):
            TimeComponents(-1, 10, 10.0)

    def testOutOfRangeB(self):
        with self.assertRaises(Exception):
            TimeComponents(24, 10, 10.0)

    def testOutOfRangeC(self):
        with self.assertRaises(Exception):
            TimeComponents(10, -1, 10.0)

    def testOutOfRangeD(self):
        with self.assertRaises(Exception):
            TimeComponents(10, 60, 10.0)

    def testOutOfRangeE(self):
        with self.assertRaises(Exception):
            TimeComponents(10, 10, -1.0)

    def testOutOfRangeF(self):
        with self.assertRaises(Exception):
            TimeComponents(10, 10, 62.0)

    def testOutOfRangeG(self):
        with self.assertRaises(Exception):
            TimeComponents(86399, 4.5)

    def testOutOfRangeH(self):
        with self.assertRaises(Exception):
            TimeComponents(0, -1.0)

    def testInRange(self):
        time = TimeComponents(10, 10, 10.0)
        self.assertEqual(10, time.getHour())
        self.assertEqual(10, time.getMinute())
        self.assertAlmostEqual(10.0, time.getSecond(), delta=1.0e-10)

        time = TimeComponents(0.0)
        self.assertAlmostEqual(0.0, time.getSecondsInUTCDay(), delta=1.0e-10)

        time = TimeComponents(10, 10, 60.999)
        self.assertEqual(10, time.getHour())
        self.assertEqual(10, time.getMinute())
        self.assertAlmostEqual(60.999, time.getSecond(), delta=1.0e-10)

        time = TimeComponents(43200.0)
        self.assertAlmostEqual(43200.0, time.getSecondsInUTCDay(), delta=1.0e-10)

        time = TimeComponents(86399.999)
        self.assertAlmostEqual(86399.999, time.getSecondsInUTCDay(), delta=1.0e-10)

        time = TimeComponents(2, 30, 0, 180)
        self.assertAlmostEqual(+9000.0, time.getSecondsInLocalDay(), delta=1.0e-5)
        self.assertAlmostEqual(-1800.0, time.getSecondsInUTCDay(), delta=1.0e-5)

    def testValues(self):
        self.assertAlmostEqual(0.0,     TimeComponents(0, 0, 0.0).getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(21600.0, TimeComponents(6, 0, 0.0).getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(43200.0, TimeComponents(12, 0, 0.0).getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(64800.0, TimeComponents(18, 0, 0.0).getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents(23, 59, 59.9).getSecondsInLocalDay(), delta=1.0e-10)

    def testString(self):
        self.assertEqual("00:00:00.000+00:00", TimeComponents(0).toString())
        self.assertEqual("06:00:00.000+00:00", TimeComponents(21600).toString())
        self.assertEqual("12:00:00.000+00:00", TimeComponents(43200).toString())
        self.assertEqual("18:00:00.000+00:00", TimeComponents(64800).toString())
        self.assertEqual("23:59:59.899999999994179232+00:00", TimeComponents(86399.9).toString())
        self.assertEqual("00:00:00.000+10:00", TimeComponents(0, 0, 0.0, 600).toString())
        self.assertEqual("06:00:00.000+10:00", TimeComponents(6, 0, 0.0, 600).toString())
        self.assertEqual("12:00:00.000-04:30", TimeComponents(12, 0, 0.0, -270).toString())
        self.assertEqual("18:00:00.000-04:30", TimeComponents(18, 0, 0.0, -270).toString())
        self.assertEqual("23:59:59.900-04:30",
                         TimeComponents(23, 59,
                                        TimeOffset(jpype.JLong(59), TimeOffset.SECOND,
                                                   jpype.JLong(900), TimeOffset.MILLISECOND),
                                        -270).toString())
        # test leap seconds
        self.assertEqual("23:59:60.500+00:00",
                         TimeComponents(TimeOffset(86399).add(TimeOffset(0.5)),
                                        TimeOffset.SECOND, 61).toString())
        # leap second on 1961 is between 1 and 2 seconds in duration
        self.assertEqual("23:59:61.322817980157729984+00:00",
                         TimeComponents(TimeOffset(86399).add(TimeOffset(0.32281798015773)),
                                        TimeOffset.SECOND.multiply(2), 62).toString())
        # test rounding
        self.assertEqual("23:59:59.999999999985448085+00:00", TimeComponents(86399.99999999999).toString())
        self.assertEqual("23:59:59.999999999999999889+00:00",
                         TimeComponents(TimeOffset(86399).add(TimeOffset(math.nextafter(1.0, 0.0))),
                                        TimeOffset.ZERO, 60).toString())

    def testParse(self):
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("235959.900").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("23:59:59.900").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("23:59:59,900").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("235959.900Z").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("23:59:59.900Z").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("235959.900+10").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("23:59:59.900+00").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("235959.900-00:12").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86399.9, TimeComponents.parseTime("23:59:59.900+00:00").getSecondsInLocalDay(), delta=1.0e-10)
        self.assertAlmostEqual(86340.0, TimeComponents.parseTime("23:59").getSecondsInLocalDay(), delta=1.0e-10)

    def testBadFormat(self):
        with self.assertRaises(Exception):
            TimeComponents.parseTime("23h59m59s")

    def testLocalTime(self):
        self.assertEqual(60, TimeComponents.parseTime("23:59:59+01:00").getMinutesFromUTC())

    def testComparisons(self):
        times = [
            TimeComponents(0, 0, 0.0),
            TimeComponents(0, 0, 1.0e-15),
            TimeComponents(0, 12, 3.0),
            TimeComponents(15, 9, 3.0),
            TimeComponents(23, 59, 59.0),
            TimeComponents(23, 59, 60.0 - math.ulp(60.0)),
        ]
        for i in range(len(times)):
            for j in range(len(times)):
                if times[i].compareTo(times[j]) < 0:
                    self.assertGreater(times[j].compareTo(times[i]), 0)
                    self.assertNotEqual(times[i], times[j])
                    self.assertNotEqual(times[j], times[i])
                    self.assertLess(i, j)
                elif times[i].compareTo(times[j]) > 0:
                    self.assertLess(times[j].compareTo(times[i]), 0)
                    self.assertNotEqual(times[i], times[j])
                    self.assertNotEqual(times[j], times[i])
                    self.assertGreater(i, j)
                else:
                    self.assertEqual(0, times[j].compareTo(times[i]))
                    self.assertEqual(times[i], times[j])
                    self.assertEqual(times[j], times[i])
                    self.assertEqual(times[i].hashCode(), times[j].hashCode())
                    self.assertEqual(i, j)

    def testNaN(self):
        self.assertEqual("01:02:NaN+00:00", TimeComponents(1, 2, TimeOffset.NaN).toString())

    def testTimeComponentsDouble658(self):
        zeroUlp = math.nextafter(0.0, float('inf'))
        dayUlp = math.ulp(86400.0)

        self._check(TimeComponents(0.0), 0, 0, 0.0)
        self._check(TimeComponents(zeroUlp), 0, 0, 0.0)
        self._check(TimeComponents(86399.5), 23, 59, 59.5)
        self._check(TimeComponents(math.nextafter(86400.0, 0.0)), 23, 59, 60 - dayUlp)
        self._check(TimeComponents(86400), 23, 59, 60.0)
        self._check(TimeComponents(math.nextafter(86400.0, float('inf'))), 23, 59, 60 + dayUlp)
        self._check(TimeComponents(86400.5), 23, 59, 60.5)
        self._check(TimeComponents(math.nextafter(86401.0, 0.0)), 23, 59, 61 - dayUlp)
        with self.assertRaises(Exception):
            TimeComponents(86401)
        with self.assertRaises(Exception):
            TimeComponents(-zeroUlp)

    def testTimeComponentsIntDouble658(self):
        zeroUlp = math.nextafter(0.0, float('inf'))
        sixtyUlp = math.ulp(60.0)
        one = 1.0 - sixtyUlp
        sixty = 60.0 - sixtyUlp
        sixtyOne = 61.0 - sixtyUlp

        self._check(TimeComponents(0, 0.0), 0, 0, 0.0)
        self._check(TimeComponents(0, zeroUlp), 0, 0, 0.0)
        self._check(TimeComponents(86399, 0.5), 23, 59, 59.5)
        self._check(TimeComponents(86399, one), 23, 59, sixty)
        self._check(TimeComponents(86400, 0.0), 23, 59, 60.0)
        self._check(TimeComponents(86400, sixtyUlp), 23, 59, 60 + sixtyUlp)
        self._check(TimeComponents(86400, 0.5), 23, 59, 60.5)
        self._check(TimeComponents(86400, one), 23, 59, sixtyOne)
        with self.assertRaises(Exception):
            TimeComponents(86401, 0.0)
        with self.assertRaises(Exception):
            TimeComponents(86400, 1.0)
        with self.assertRaises(Exception):
            TimeComponents(0, -1.0e-18)
        with self.assertRaises(Exception):
            TimeComponents(-1, 0.0)

    def testFromSeconds(self):
        zeroUlp = math.nextafter(0.0, float('inf'))
        sixtyUlp = math.ulp(60.0)
        one = 1.0 - sixtyUlp
        sixty = 60.0 - sixtyUlp
        sixtyOne = 61.0 - sixtyUlp

        self.assertEqual(0.0, TimeComponents(TimeOffset(0).add(TimeOffset(0)), TimeOffset.ZERO, 60).getSecond())
        self.assertEqual(0.0, TimeComponents(TimeOffset(0).add(TimeOffset(zeroUlp)), TimeOffset.ZERO, 60).getSecond())
        self.assertEqual(sixty, TimeComponents(TimeOffset(86399).add(TimeOffset(one)), TimeOffset.ZERO, 60).getSecond())
        self.assertEqual(sixtyOne, TimeComponents(TimeOffset(86399).add(TimeOffset(one)), TimeOffset.SECOND, 61).getSecond())
        # NaN behavior
        self.assertTrue(math.isnan(TimeComponents(TimeOffset(86399).add(TimeOffset(float('nan'))), TimeOffset.ZERO, 60).getSecond()))
        self.assertEqual(0, TimeComponents(TimeOffset(86399).add(TimeOffset(float('nan'))), TimeOffset.ZERO, 60).getMinute())
        self.assertTrue(math.isnan(TimeComponents(TimeOffset(86399).add(TimeOffset(float('nan'))), TimeOffset.SECOND, 61).getSecond()))
        self.assertEqual(0, TimeComponents(TimeOffset(86399).add(TimeOffset(float('nan'))), TimeOffset.SECOND, 61).getMinute())
        # check errors
        with self.assertRaises(Exception):
            TimeComponents(TimeOffset(math.nextafter(0.0, -float('inf'))), TimeOffset.ZERO, 60)
        with self.assertRaises(Exception):
            TimeComponents(TimeOffset(86399).add(TimeOffset(1)), TimeOffset.ZERO, 60)
        with self.assertRaises(Exception):
            TimeComponents(TimeOffset(86399).add(TimeOffset(1)), TimeOffset.SECOND, 61)
        with self.assertRaises(Exception):
            TimeComponents(TimeOffset(0).add(TimeOffset(0)), TimeOffset.SECOND.negate(), 59)
        with self.assertRaises(Exception):
            TimeComponents(TimeOffset(0).add(TimeOffset(0)), TimeOffset.SECOND, 59)

    def _check(self, tc, hour, minute, second):
        self.assertEqual(hour, tc.getHour())
        self.assertEqual(minute, tc.getMinute())
        self.assertEqual(second, tc.getSecond())


if __name__ == '__main__':
    unittest.main()
