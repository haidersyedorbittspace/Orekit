# Python version translated from Java by Claude
# Original: org.orekit.time.TTScaleTest

import math
import sys
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.orekit.frames import ITRFVersion  # noqa: E402
from org.orekit.time import TimeScalesFactory, AbsoluteDate, DateComponents, TimeComponents, DateTimeComponents  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402

sys.path.insert(0, '.')
from OrekitTestUtils import build_eop_list, set_loaders  # noqa: E402

NAN = float('nan')

EOP_DATA = [
    [53098, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53099, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53100, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53101, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53102, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53103, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53104, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
    [53105, -0.439962, 0.0015563, -0.140682, 0.333309, -0.052195, -0.003875, NAN, NAN],
]


class TTScaleTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testConstant(self):
        scale = TimeScalesFactory.getTT()
        self.assertEqual("TT", scale.toString())
        reference = scale.offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(reference, scale.offsetFromTAI(date).toDouble(), delta=1.0e-15)
            dt += 123.456789

    def testSymmetry(self):
        scale = TimeScalesFactory.getTT()
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            dt1 = scale.offsetFromTAI(date).toDouble()
            components = date.getComponents(scale)
            dt2 = scale.offsetToTAI(components.getDate(), components.getTime()).toDouble()
            self.assertAlmostEqual(0.0, dt1 + dt2, delta=1.0e-10)
            dt += 123.456789

    def testDuringLeap(self):
        utc = TimeScalesFactory.getUTC()
        scale = TimeScalesFactory.getTT()
        before = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59), utc)
        during = before.shiftedBy(1.25)
        self.assertEqual(61, utc.minuteDuration(during))
        self.assertAlmostEqual(1.0, utc.getLeap(during).toDouble(), delta=1.0e-10)
        self.assertEqual(60, scale.minuteDuration(during))
        self.assertAlmostEqual(0.0, scale.getLeap(during).toDouble(), delta=1.0e-10)

    def test_aas06134(self):
        # Reference: Vallado et al., AAS-06-134
        set_loaders(IERSConventions.IERS_1996,
                    build_eop_list(IERSConventions.IERS_1996, ITRFVersion.ITRF_2008, EOP_DATA))
        setup_orekit_curdir("resources/regular-data")
        date = AbsoluteDate(2004, 4, 6, 7, 51, 28.386009, TimeScalesFactory.getUTC())
        components = date.getComponents(TimeScalesFactory.getTT())
        self.assertEqual(2004, components.getDate().getYear())
        self.assertEqual(   4, components.getDate().getMonth())
        self.assertEqual(   6, components.getDate().getDay())
        self.assertEqual(   7, components.getTime().getHour())
        self.assertEqual(  52, components.getTime().getMinute())
        self.assertAlmostEqual(32.570009, components.getTime().getSecond(), delta=1.0e-10)


if __name__ == '__main__':
    unittest.main()
