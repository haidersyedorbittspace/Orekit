# Python version translated from Java by Claude
# Original: org.orekit.time.TCGScaleTest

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
                              TimeComponents, DateTimeComponents, TimeOffset)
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


class TCGScaleTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testRatio(self):
        scale = TimeScalesFactory.getTCG()
        self.assertEqual("TCG", scale.toString())
        dtTT = 1e6
        t1 = AbsoluteDate.J2000_EPOCH
        t2 = t1.shiftedBy(dtTT)
        dtTCG = dtTT + scale.offsetFromTAI(t2).subtract(scale.offsetFromTAI(t1)).toDouble()
        self.assertAlmostEqual(1 - 6.969290134e-10, dtTT / dtTCG, delta=1.0e-15)

    def testSymmetry(self):
        scale = TimeScalesFactory.getTCG()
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
        scale = TimeScalesFactory.getTCG()
        before = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59), utc)
        during = before.shiftedBy(1.25)
        self.assertEqual(61, utc.minuteDuration(during))
        self.assertAlmostEqual(1.0, utc.getLeap(during).toDouble(), delta=1.0e-10)
        self.assertEqual(60, scale.minuteDuration(during))
        self.assertAlmostEqual(0.0, scale.getLeap(during).toDouble(), delta=1.0e-10)

    def testReference(self):
        referenceDate = DateComponents(1977, 1, 1)
        # TimeOffset(seconds, attoseconds): 32 seconds + 184000000000000000 attoseconds = 32.184 s
        thirtyTwo = TimeComponents(0, 0, TimeOffset(jpype.JLong(32), jpype.JLong(184000000000000000)))
        ttRef  = AbsoluteDate(referenceDate, thirtyTwo, TimeScalesFactory.getTT())
        tcgRef = AbsoluteDate(referenceDate, thirtyTwo, TimeScalesFactory.getTCG())
        taiRef = AbsoluteDate(referenceDate, TimeComponents.H00, TimeScalesFactory.getTAI())
        utcRef = AbsoluteDate(DateComponents(1976, 12, 31), TimeComponents(23, 59, 45.0),
                              TimeScalesFactory.getUTC())
        self.assertAlmostEqual(0, ttRef.durationFrom(tcgRef), delta=1.0e-20)
        self.assertAlmostEqual(0, ttRef.durationFrom(taiRef), delta=1.0e-20)
        self.assertAlmostEqual(0, ttRef.durationFrom(utcRef), delta=1.0e-20)

    def testSofa(self):
        tt = TimeScalesFactory.getTT()
        date = AbsoluteDate(2006, 1, 15, 21, 25, 10.5000096, tt)
        delta = TimeScalesFactory.getTCG().offsetFromTAI(date).subtract(tt.offsetFromTAI(date))
        self.assertAlmostEqual(Constants.JULIAN_DAY * (0.8924900312508587113 - 0.892482639),
                               delta.toDouble(), delta=5.0e-10)

    def test_aas06134(self):
        # Reference: Vallado et al., AAS-06-134
        set_loaders(IERSConventions.IERS_1996,
                    build_eop_list(IERSConventions.IERS_1996, ITRFVersion.ITRF_2008, EOP_DATA))
        setup_orekit_curdir("resources/regular-data")
        date = AbsoluteDate(2004, 4, 6, 7, 51, 28.386009, TimeScalesFactory.getUTC())
        components = date.getComponents(TimeScalesFactory.getTCG())
        self.assertEqual(2004, components.getDate().getYear())
        self.assertEqual(   4, components.getDate().getMonth())
        self.assertEqual(   6, components.getDate().getDay())
        self.assertEqual(   7, components.getTime().getHour())
        self.assertEqual(  52, components.getTime().getMinute())
        self.assertAlmostEqual(33.1695861742, components.getTime().getSecond(), delta=1.0e-10)


if __name__ == '__main__':
    unittest.main()
