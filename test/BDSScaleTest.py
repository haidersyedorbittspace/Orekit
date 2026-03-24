# Python version translated from Java by Claude
# Original: org.orekit.time.BDSScaleTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import TimeScalesFactory, AbsoluteDate, DateComponents, TimeComponents, DateTimeComponents
from org.orekit.utils import Constants


class BDSScaleTest(unittest.TestCase):

    def testT0(self):
        scale = TimeScalesFactory.getBDT()
        self.assertEqual("BDT", scale.toString())
        t0 = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents(0, 0, 13.0), scale)
        expected = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents(0, 0, 13.0),
                                TimeScalesFactory.getUTC())
        self.assertEqual(expected, t0)

    def test2010(self):
        tBDT = AbsoluteDate(DateComponents(2010, 1, 2), TimeComponents.H00, TimeScalesFactory.getBDT())
        tUTC = AbsoluteDate(DateComponents(2010, 1, 1), TimeComponents(23, 59, 59.0),
                            TimeScalesFactory.getUTC())
        self.assertEqual(tUTC, tBDT)

    def testDuringLeap(self):
        utc = TimeScalesFactory.getUTC()
        scale = TimeScalesFactory.getBDT()
        before = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59), utc)
        during = before.shiftedBy(1.25)
        self.assertEqual(61, utc.minuteDuration(during))
        self.assertAlmostEqual(1.0, utc.getLeap(during).toDouble(), delta=1.0e-10)
        self.assertEqual(60, scale.minuteDuration(during))
        self.assertAlmostEqual(0.0, scale.getLeap(during).toDouble(), delta=1.0e-10)

    def testConstant(self):
        scale = TimeScalesFactory.getBDT()
        reference = scale.offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(reference, scale.offsetFromTAI(date).toDouble(), delta=1.0e-15)
            dt += 123.456789

    def testAwayFromGPS(self):
        bdt = TimeScalesFactory.getBDT()
        gps = TimeScalesFactory.getGPS()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(7 * Constants.JULIAN_YEAR + dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(gps.offsetFromTAI(date).toDouble() - 14,
                                   bdt.offsetFromTAI(date).toDouble(), delta=1.0e-15)
            dt += 123.456789

    def testSymmetry(self):
        scale = TimeScalesFactory.getBDT()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            dt1 = scale.offsetFromTAI(date).toDouble()
            components = date.getComponents(scale)
            dt2 = scale.offsetToTAI(components.getDate(), components.getTime()).toDouble()
            self.assertAlmostEqual(0.0, dt1 + dt2, delta=1.0e-10)
            dt += 123.456789


if __name__ == '__main__':
    unittest.main()
