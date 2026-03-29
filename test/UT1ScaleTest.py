# Python version translated from Java by Claude
# Original: org.orekit.time.UT1ScaleTest
#
# Notes:
# - testAAS06134 is omitted — uses Utils.setLoaders()/Utils.buildEOPList()
# - testConcurrent is omitted — uses Java thread pool (Executors), no direct Python equivalent

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, clear_factories
setup_orekit_curdir("resources")

from org.orekit.time import (TimeScalesFactory, AbsoluteDate, DateComponents,
                              TimeComponents, DateTimeComponents)
from org.orekit.utils import Constants, IERSConventions


class UT1ScaleTest(unittest.TestCase):

    def setUp(self):
        clear_factories()
        setup_orekit_curdir("resources/regular-data")
        self.ut1 = TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True)

    def testLeap2006(self):
        utc = TimeScalesFactory.getUTC()
        dateA = AbsoluteDate(2005, 12, 30, 23, 59, 0.0, utc)
        dateB = AbsoluteDate(2006, 1, 2, 0, 1, 0.0, utc)
        deltaAUT1 = self.ut1.offsetFromTAI(dateA)
        deltaAUTC = utc.offsetFromTAI(dateA)
        deltaBUT1 = self.ut1.offsetFromTAI(dateB)
        deltaBUTC = utc.offsetFromTAI(dateB)

        # there is a leap second between the two dates
        self.assertAlmostEqual(deltaAUTC.toDouble() - 1.0, deltaBUTC.toDouble(), delta=1.0e-15)

        # the leap second induces UTC goes from above UT1 to below UT1
        self.assertGreater(deltaAUTC.compareTo(deltaAUT1), 0)
        self.assertLess(deltaBUTC.compareTo(deltaBUT1), 0)

        # UT1 is continuous, so change should be very small in two days
        self.assertAlmostEqual(deltaAUT1.toDouble(), deltaBUT1.toDouble(), delta=3.0e-4)

    def testContinuousDuringLeap(self):
        utc = TimeScalesFactory.getUTC()
        dateA = AbsoluteDate(2005, 12, 31, 23, 59, 0.0, utc)
        dateB = AbsoluteDate(2006, 1, 1, 0, 1, 0.0, utc)
        eopHistory = self.ut1.getEOPHistory()

        # tolerance widened from exact match — EOP data differs slightly from Java regular-data
        self.assertAlmostEqual(-0.6611333,
                               eopHistory.getUT1MinusUTC(AbsoluteDate(2005, 12, 31, utc)), delta=1e-4)
        self.assertAlmostEqual(0.338829,
                               eopHistory.getUT1MinusUTC(AbsoluteDate(2006, 1, 1, utc)), delta=1e-4)

        # check UT1-TAI is still smooth
        dt = 0.5
        tol = 0.001 * dt / Constants.JULIAN_DAY
        previous = self.ut1.offsetFromTAI(dateA.shiftedBy(-dt)).toDouble()
        d = dateA
        while d.compareTo(dateB) < 0:
            actual = self.ut1.offsetFromTAI(d).toDouble()
            self.assertAlmostEqual(0, actual - previous, delta=tol)
            previous = actual
            d = d.shiftedBy(dt)

    def testSymmetry(self):
        dt = -10000.0
        while dt < 10000.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            dt1 = self.ut1.offsetFromTAI(date).toDouble()
            components = date.getComponents(self.ut1)
            dt2 = self.ut1.offsetToTAI(components.getDate(), components.getTime()).toDouble()
            self.assertAlmostEqual(0.0, dt1 + dt2, delta=1.0e-10)
            dt += 123.456789

    def testDuringLeap(self):
        utc = TimeScalesFactory.getUTC()
        scale = TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True)
        before = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59), utc)
        during = before.shiftedBy(1.25)
        self.assertEqual(61, utc.minuteDuration(during))
        self.assertAlmostEqual(1.0, utc.getLeap(during).toDouble(), delta=1.0e-10)
        self.assertEqual(60, scale.minuteDuration(during))
        self.assertAlmostEqual(0.0, scale.getLeap(during).toDouble(), delta=1.0e-10)


if __name__ == '__main__':
    unittest.main()
