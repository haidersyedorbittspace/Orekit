# Python version translated from Java by Claude
# Original: org.orekit.time.TDBScaleTest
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

from org.orekit.time import (TimeScalesFactory, AbsoluteDate, DateComponents,
                              TimeComponents, DateTimeComponents)


class TDBScaleTest(unittest.TestCase):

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


if __name__ == '__main__':
    unittest.main()
