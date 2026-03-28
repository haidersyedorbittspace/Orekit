# Python version translated from Java by Claude
# Original: org.orekit.time.TCBScaleTest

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


class TCBScaleTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testReference(self):
        tcb = TimeScalesFactory.getTCB()
        tdb = TimeScalesFactory.getTDB()
        self.assertEqual("TCB", tcb.toString())
        refTCB = AbsoluteDate("1977-01-01T00:00:32.184", tcb)
        refTDB = AbsoluteDate("1977-01-01T00:00:32.184", tdb)
        self.assertAlmostEqual(0.0, refTCB.durationFrom(refTDB), delta=1.0e-12)

    def testRate(self):
        tcb = TimeScalesFactory.getTCB()
        tdb = TimeScalesFactory.getTDB()
        t0 = AbsoluteDate.J2000_EPOCH
        deltaT = 1.0
        while deltaT < 10.0:
            t1 = t0.shiftedBy(deltaT)
            tdbRate = t1.offsetFrom(t0, tdb) / deltaT
            tcbRate = t1.offsetFrom(t0, tcb) / deltaT
            self.assertAlmostEqual(tdbRate + 1.550519768e-8, tcbRate, delta=1.0e-14)
            deltaT += 0.3

    def testSymmetry(self):
        scale = TimeScalesFactory.getTCB()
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
        scale = TimeScalesFactory.getTCB()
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
        components = date.getComponents(TimeScalesFactory.getTCB())
        self.assertEqual(2004, components.getDate().getYear())
        self.assertEqual(   4, components.getDate().getMonth())
        self.assertEqual(   6, components.getDate().getDay())
        self.assertEqual(   7, components.getTime().getHour())
        self.assertEqual(  52, components.getTime().getMinute())
        # TDB model is approximated; paper accuracy is 50 µs
        self.assertAlmostEqual(45.9109901113, components.getTime().getSecond(), delta=1.2e-8)


if __name__ == '__main__':
    unittest.main()
