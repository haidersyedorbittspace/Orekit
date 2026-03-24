# Python version translated from Java by Claude
# Original: org.orekit.time.GalileoScaleTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import (TimeScalesFactory, AbsoluteDate, DateComponents,
                              TimeComponents, DateTimeComponents, FieldAbsoluteDate)
from org.orekit.utils import Constants
from org.hipparchus.util import Binary64Field


class GalileoScaleTest(unittest.TestCase):

    def testT0(self):
        scale = TimeScalesFactory.getGST()
        self.assertEqual("GST", scale.toString())
        t0 = AbsoluteDate(DateComponents(1999, 8, 22), TimeComponents.H00, scale)
        self.assertEqual(AbsoluteDate.GALILEO_EPOCH, t0)

    def test2006(self):
        tGalileo = AbsoluteDate(DateComponents(2006, 1, 2), TimeComponents.H00,
                                TimeScalesFactory.getGST())
        tUTC = AbsoluteDate(DateComponents(2006, 1, 1), TimeComponents(23, 59, 46.0),
                            TimeScalesFactory.getUTC())
        self.assertEqual(tUTC, tGalileo)

    def testDuringLeap(self):
        utc = TimeScalesFactory.getUTC()
        scale = TimeScalesFactory.getGST()
        before = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59), utc)
        during = before.shiftedBy(1.25)
        self.assertEqual(61, utc.minuteDuration(during))
        self.assertAlmostEqual(1.0, utc.getLeap(during).toDouble(), delta=1.0e-10)
        self.assertEqual(60, scale.minuteDuration(during))
        self.assertAlmostEqual(0.0, scale.getLeap(during).toDouble(), delta=1.0e-10)

    def testConstant(self):
        scale = TimeScalesFactory.getGST()
        reference = scale.offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(reference, scale.offsetFromTAI(date).toDouble(), delta=1.0e-15)
            dt += 123.456789

    def testField(self):
        scale = TimeScalesFactory.getGST()
        reference = scale.offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble()
        field = Binary64Field.getInstance()
        dt = -10000.0
        while dt < 10000.0:
            date = FieldAbsoluteDate.getJ2000Epoch(field).shiftedBy(dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(reference, scale.offsetFromTAI(date).getReal(), delta=1.0e-15)
            dt += 123.456789

    def testSameAsGPS(self):
        gst = TimeScalesFactory.getGST()
        gps = TimeScalesFactory.getGPS()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(gps.offsetFromTAI(date).toDouble(),
                                   gst.offsetFromTAI(date).toDouble(), delta=1.0e-15)
            dt += 123.456789

    def testSymmetry(self):
        scale = TimeScalesFactory.getGST()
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
