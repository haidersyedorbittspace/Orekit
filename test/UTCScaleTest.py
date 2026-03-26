"""
Translated from Java UTCScaleTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import AbsoluteDate, DateComponents, DateTimeComponents, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402


class UTCScaleTest(unittest.TestCase):

    def setUp(self):
        self.utc = TimeScalesFactory.getUTC()

    def testAfter(self):
        d1 = AbsoluteDate(DateComponents(2020, 12, 31),
                          TimeComponents(23, 59, 59),
                          self.utc)
        self.assertEqual("2020-12-31T23:59:59.000Z", str(d1.toString()))

    def testNoLeap(self):
        self.assertEqual("UTC", str(self.utc.toString()))
        d1 = AbsoluteDate(DateComponents(1999, 12, 31),
                          TimeComponents(23, 59, 59),
                          self.utc)
        d2 = AbsoluteDate(DateComponents(2000, 1, 1),
                          TimeComponents(0, 0, 1),
                          self.utc)
        self.assertAlmostEqual(2.0, d2.durationFrom(d1), delta=1.0e-10)

    def testLeap2006(self):
        leap_date = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents.H00, self.utc)
        d1 = leap_date.shiftedBy(-1)
        d2 = leap_date.shiftedBy(+1)
        self.assertAlmostEqual(2.0, d2.durationFrom(d1), delta=1.0e-10)

        d3 = AbsoluteDate(DateComponents(2005, 12, 31),
                          TimeComponents(23, 59, 59),
                          self.utc)
        d4 = AbsoluteDate(DateComponents(2006, 1, 1),
                          TimeComponents(0, 0, 1),
                          self.utc)
        self.assertAlmostEqual(3.0, d4.durationFrom(d3), delta=1.0e-10)

    def testDuringLeap(self):
        d = AbsoluteDate(DateComponents(1983, 6, 30),
                         TimeComponents(23, 59, 59),
                         self.utc)
        self.assertEqual("1983-06-30T23:58:59.000", str(d.shiftedBy(-60).toString(self.utc)))
        self.assertEqual(60, self.utc.minuteDuration(d.shiftedBy(-60)))
        self.assertFalse(self.utc.insideLeap(d.shiftedBy(-60)))
        self.assertEqual("1983-06-30T23:59:59.000", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertFalse(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:59.251", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertFalse(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:59.502", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertFalse(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:59.753", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertFalse(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:60.004", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertTrue(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:60.255", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertTrue(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:60.506", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-06-30T23:59:60.757", str(d.toString(self.utc)))
        self.assertEqual(61, self.utc.minuteDuration(d))
        self.assertTrue(self.utc.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T00:00:00.008", str(d.toString(self.utc)))
        self.assertEqual(60, self.utc.minuteDuration(d))
        self.assertFalse(self.utc.insideLeap(d))

    def testWrapBeforeLeap(self):
        t = AbsoluteDate("2015-06-30T23:59:59.999999", self.utc)
        self.assertEqual("2015-06-30T23:59:60.000+00:00",
                         str(t.getComponents(self.utc).toString(self.utc.minuteDuration(t))))

    def testMinuteDuration(self):
        t0 = AbsoluteDate("1983-06-30T23:58:59.000", self.utc)
        dt = 0.0
        while dt < 63:
            if dt < 1.0:
                self.assertEqual(60, self.utc.minuteDuration(t0.shiftedBy(dt)))
            elif dt < 62.0:
                self.assertEqual(61, self.utc.minuteDuration(t0.shiftedBy(dt)))
            else:
                self.assertEqual(60, self.utc.minuteDuration(t0.shiftedBy(dt)))
            dt += 0.3

    def testSymmetry(self):
        scale = TimeScalesFactory.getGPS()
        dt = -10000.0
        while dt < 10000:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            dt1 = scale.offsetFromTAI(date).toDouble()
            components = date.getComponents(scale)
            dt2 = scale.offsetToTAI(components.getDate(), components.getTime()).toDouble()
            self.assertAlmostEqual(0.0, dt1 + dt2, delta=1.0e-10)
            dt += 123.456789

    def testOffsets(self):
        # Before UTC was defined, UTC == TAI
        self._check_offset(1950, 1, 1, 0)
        # Historic pre-1972 offsets
        self._check_offset(1961,  1,  2, -(1.422818 +   1 * 0.001296))
        self._check_offset(1961,  8,  2, -(1.372818 + 213 * 0.001296))
        self._check_offset(1962,  1,  2, -(1.845858 +   1 * 0.0011232))
        self._check_offset(1963, 11,  2, -(1.945858 + 670 * 0.0011232))
        self._check_offset(1964,  1,  2, -(3.240130 - 365 * 0.001296))
        self._check_offset(1964,  4,  2, -(3.340130 - 274 * 0.001296))
        self._check_offset(1964,  9,  2, -(3.440130 - 121 * 0.001296))
        self._check_offset(1965,  1,  2, -(3.540130 +   1 * 0.001296))
        self._check_offset(1965,  3,  2, -(3.640130 +  60 * 0.001296))
        self._check_offset(1965,  7,  2, -(3.740130 + 182 * 0.001296))
        self._check_offset(1965,  9,  2, -(3.840130 + 244 * 0.001296))
        self._check_offset(1966,  1,  2, -(4.313170 +   1 * 0.002592))
        self._check_offset(1968,  2,  2, -(4.213170 + 762 * 0.002592))
        # Post-1972: whole seconds
        self._check_offset(1972,  3,  5, -10)
        self._check_offset(1972,  7, 14, -11)
        self._check_offset(1979, 12, 31, -18)
        self._check_offset(1980,  1, 22, -19)
        self._check_offset(2006,  7,  7, -33)

    def _check_offset(self, year, month, day, offset):
        date = AbsoluteDate(year, month, day, self.utc)
        self.assertAlmostEqual(offset, self.utc.offsetFromTAI(date).toDouble(), delta=1.0e-10)

    def testCreatingInLeapDateUTC(self):
        previous = None
        step = 0.0625
        seconds = 59.0
        while seconds < 61.0:
            date = AbsoluteDate(2008, 12, 31, 23, 59, seconds, self.utc)
            if previous is not None:
                self.assertAlmostEqual(step, date.durationFrom(previous), delta=1.0e-12)
            previous = date
            seconds += step
        ad0 = AbsoluteDate("2008-12-31T23:59:60", self.utc)
        self.assertTrue(str(ad0.toString(self.utc)).startswith("2008-12-31T23:59:"))
        ad1 = AbsoluteDate("2008-12-31T23:59:59", self.utc).shiftedBy(1)
        self.assertAlmostEqual(0, ad1.durationFrom(ad0), delta=1.0e-15)
        self.assertAlmostEqual(1, AbsoluteDate("2009-01-01T00:00:00", self.utc).durationFrom(ad0),
                               delta=1.0e-15)
        self.assertAlmostEqual(2, AbsoluteDate("2009-01-01T00:00:01", self.utc).durationFrom(ad0),
                               delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
