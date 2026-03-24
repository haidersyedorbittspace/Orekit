# Python version translated from Java by Claude
# Original: org.orekit.time.GLONASSScaleTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import (TimeScalesFactory, AbsoluteDate, DateComponents,
                              TimeComponents, DateTimeComponents)
from org.orekit.utils import Constants


class GLONASSScaleTest(unittest.TestCase):

    def setUp(self):
        self.glonass = TimeScalesFactory.getGLONASS()

    def testT0(self):
        scale = TimeScalesFactory.getGLONASS()
        self.assertEqual("GLONASS", scale.toString())
        t0 = AbsoluteDate(DateComponents(1996, 1, 1), TimeComponents.H00, scale)
        self.assertEqual(AbsoluteDate.GLONASS_EPOCH, t0)

    def testArbitrary(self):
        tGLONASS = AbsoluteDate(DateComponents(1999, 3, 4), TimeComponents.H00, self.glonass)
        tUTC = AbsoluteDate(DateComponents(1999, 3, 3), TimeComponents(21, 0, 0.0),
                            TimeScalesFactory.getUTC())
        self.assertEqual(tUTC, tGLONASS)

    def testLeap2006(self):
        utc = TimeScalesFactory.getUTC()
        leapDate = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents.H00, utc)
        d1 = leapDate.shiftedBy(-1)
        d2 = leapDate.shiftedBy(+1)
        self.assertAlmostEqual(2.0, d2.durationFrom(d1), delta=1.0e-10)

        d3 = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents(2, 59, 59.0), self.glonass)
        self.assertEqual(AbsoluteDate(DateComponents(2005, 12, 31),
                                      TimeComponents(23, 59, 59.0), utc), d3)

        d4 = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents(3, 0, 1.0), self.glonass)
        self.assertEqual(AbsoluteDate(DateComponents(2006, 1, 1),
                                      TimeComponents(0, 0, 1.0), utc), d4)
        self.assertAlmostEqual(3.0, d4.durationFrom(d3), delta=1.0e-10)

    def testDuringLeap(self):
        d = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59),
                         TimeScalesFactory.getUTC())
        self.assertEqual("1983-07-01T02:58:59.000", d.shiftedBy(-60).toString(self.glonass))
        self.assertEqual(60, self.glonass.minuteDuration(d.shiftedBy(-60)))
        self.assertFalse(self.glonass.insideLeap(d.shiftedBy(-60)))
        self.assertEqual("1983-07-01T02:59:59.000", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertFalse(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:59.251", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertFalse(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:59.502", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertFalse(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:59.753", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertFalse(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:60.004", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertTrue(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:60.255", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertTrue(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:60.506", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertTrue(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T02:59:60.757", d.toString(self.glonass))
        self.assertEqual(61, self.glonass.minuteDuration(d))
        self.assertTrue(self.glonass.insideLeap(d))
        d = d.shiftedBy(0.251)
        self.assertEqual("1983-07-01T03:00:00.008", d.toString(self.glonass))
        self.assertEqual(60, self.glonass.minuteDuration(d))
        self.assertFalse(self.glonass.insideLeap(d))

    def testSymmetry(self):
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            dt1 = self.glonass.offsetFromTAI(date).toDouble()
            components = date.getComponents(self.glonass)
            dt2 = self.glonass.offsetToTAI(components.getDate(), components.getTime()).toDouble()
            self.assertAlmostEqual(0.0, dt1 + dt2, delta=1.0e-10)
            dt += 123.456789

    def testWrapBeforeLeap(self):
        t = AbsoluteDate("2015-07-01T02:59:59.999999", self.glonass)
        self.assertEqual("2015-07-01T02:59:60.000+00:00",
                         t.getComponents(self.glonass).toString(self.glonass.minuteDuration(t)))

    def testMinuteDuration(self):
        t0 = AbsoluteDate("1983-07-01T02:58:59.000", self.glonass)
        dt = 0.0
        while dt < 63.0:
            if dt < 1.0:
                self.assertEqual(60, self.glonass.minuteDuration(t0.shiftedBy(dt)))
            elif dt < 62.0:
                self.assertEqual(61, self.glonass.minuteDuration(t0.shiftedBy(dt)))
            else:
                self.assertEqual(60, self.glonass.minuteDuration(t0.shiftedBy(dt)))
            dt += 0.3


if __name__ == '__main__':
    unittest.main()
