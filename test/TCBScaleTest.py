# Python version translated from Java by Claude
# Original: org.orekit.time.TCBScaleTest
#
# Note: testAAS06134 is omitted — it uses Utils.setLoaders() / Utils.buildEOPList()
# which are Java-test-only utilities with no Python equivalent.

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import TimeScalesFactory, AbsoluteDate, DateComponents, TimeComponents, DateTimeComponents
from org.orekit.utils import Constants


class TCBScaleTest(unittest.TestCase):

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


if __name__ == '__main__':
    unittest.main()
