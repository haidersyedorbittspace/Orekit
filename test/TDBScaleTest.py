# Python version translated from Java by Claude
# Original: org.orekit.time.TDBScaleTest

import math
import sys
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.orekit.frames import ITRFVersion  # noqa: E402
from org.orekit.time import (TimeScalesFactory, AbsoluteDate, DateComponents,  # noqa: E402
                              TimeComponents, DateTimeComponents)
from org.orekit.utils import IERSConventions  # noqa: E402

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


class TDBScaleTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testReference(self):
        scale = TimeScalesFactory.getTDB()
        self.assertEqual("TDB", scale.toString())
        self.assertAlmostEqual(32.183927340791372839,
                               scale.offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble(),
                               delta=1.0e-15)

    def testDate5000000(self):
        scale = TimeScalesFactory.getTDB()
        date = AbsoluteDate.J2000_EPOCH.shiftedBy(5000000)
        self.assertAlmostEqual(32.185364155950634549,
                               scale.offsetFromTAI(date).toDouble(),
                               delta=1.0e-13)

    def testToTAI5000000(self):
        scale = TimeScalesFactory.getTDB()
        date = AbsoluteDate(2000, 2, 28, 8, 53, 20.001364155950634549, scale)
        dt = AbsoluteDate.J2000_EPOCH.shiftedBy(5000000).durationFrom(date)
        self.assertAlmostEqual(0.0, dt, delta=1.0e-13)

    def testToTAI(self):
        scale = TimeScalesFactory.getTDB()
        date = AbsoluteDate(2000, 1, 1, 11, 59, 59.999927340791372839, scale)
        dt = AbsoluteDate.J2000_EPOCH.durationFrom(date)
        self.assertAlmostEqual(0.0, dt, delta=1.0e-13)

    def testSofa(self):
        date = AbsoluteDate(1992, 11, 13, 2, 57, 7.2, TimeScalesFactory.getTAI())
        delta = TimeScalesFactory.getTDB().offsetFromTAI(date).subtract(
                TimeScalesFactory.getTT().offsetFromTAI(date))
        self.assertAlmostEqual(-0.001279984433218163669, delta.toDouble(), delta=1.0e-5)

    def testDuringLeap(self):
        utc = TimeScalesFactory.getUTC()
        scale = TimeScalesFactory.getTDB()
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
        components = date.getComponents(TimeScalesFactory.getTDB())
        self.assertEqual(2004, components.getDate().getYear())
        self.assertEqual(   4, components.getDate().getMonth())
        self.assertEqual(   6, components.getDate().getDay())
        self.assertEqual(   7, components.getTime().getHour())
        self.assertEqual(  52, components.getTime().getMinute())
        # TDB model is approximated; paper accuracy is 50 µs
        self.assertAlmostEqual(32.5716651154, components.getTime().getSecond(), delta=1.4e-8)


if __name__ == '__main__':
    unittest.main()
