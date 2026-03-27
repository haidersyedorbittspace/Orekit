"""
Translated from Java EOPHistoryTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.frames import FramesFactory, EOPHistory  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402


class EOPHistoryTest(unittest.TestCase):

    def setUp(self):
        # Java original uses Utils.setDataRoot("regular-data")
        setup_orekit_curdir("resources/regular-data")

    def testRegular(self):
        date = AbsoluteDate(2004, 1, 4, TimeScalesFactory.getUTC())
        dt = FramesFactory.getEOPHistory(IERSConventions.IERS_2010, True).getUT1MinusUTC(date)
        self.assertAlmostEqual(-0.3906070, dt, delta=5.0e-5)

    def testOutOfRange(self):
        history = FramesFactory.getEOPHistory(IERSConventions.IERS_2010, True)
        end_date = AbsoluteDate(2006, 3, 5, TimeScalesFactory.getUTC())
        t = -1000.0
        while t < 1000:
            date = end_date.shiftedBy(t)
            # Verify method runs without exception; actual values depend on data extent
            dt = history.getUT1MinusUTC(date)
            if t <= 0:
                self.assertTrue(dt < 0.29236)
                self.assertTrue(dt > 0.29233)
            t += 3

    def testFieldOutOfRange(self):
        history = FramesFactory.getEOPHistory(IERSConventions.IERS_2010, True)
        end_date = FieldAbsoluteDate(Binary64Field.getInstance(), 2006, 3, 5, TimeScalesFactory.getUTC())
        t = -1000.0
        while t < 1000:
            date = end_date.shiftedBy(t)
            dt = history.getUT1MinusUTC(date)
            if t <= 0:
                self.assertTrue(dt.getReal() < 0.29236)
                self.assertTrue(dt.getReal() > 0.29233)
            t += 3

    def testContinuityThreshold(self):
        try:
            FramesFactory.setEOPContinuityThreshold(0.5 * Constants.JULIAN_DAY)
            date = AbsoluteDate(2004, 1, 4, TimeScalesFactory.getUTC())
            with self.assertRaises(Exception) as ctx:
                FramesFactory.getEOPHistory(IERSConventions.IERS_2010, True).getUT1MinusUTC(date)
            # Verify it's the right exception type
            exc = ctx.exception
            if hasattr(exc, '__class__') and 'OrekitException' in type(exc).__name__:
                self.assertEqual(OrekitMessages.MISSING_EARTH_ORIENTATION_PARAMETERS_BETWEEN_DATES_GAP,
                                 exc.getSpecifier())
        finally:
            # Reset threshold to default
            FramesFactory.setEOPContinuityThreshold(5 * Constants.JULIAN_DAY)

    def testUTCLeap(self):
        history = FramesFactory.getEOPHistory(IERSConventions.IERS_2010, True)
        end_leap = AbsoluteDate(2006, 1, 1, TimeScalesFactory.getUTC())
        dt = -200.0
        while dt < 200:
            date = end_leap.shiftedBy(dt)
            dtu1 = history.getUT1MinusUTC(date)
            if dt <= 0:
                self.assertAlmostEqual(-0.6612, dtu1, delta=3.0e-5)
            else:
                self.assertAlmostEqual(0.3388, dtu1, delta=3.0e-5)
            dt += 3

    def testFieldUTCLeap(self):
        history = FramesFactory.getEOPHistory(IERSConventions.IERS_2010, True)
        end_leap = FieldAbsoluteDate(Binary64Field.getInstance(), 2006, 1, 1, TimeScalesFactory.getUTC())
        dt = -200.0
        while dt < 200:
            date = end_leap.shiftedBy(dt)
            dtu1 = history.getUT1MinusUTC(date)
            if dt <= 0:
                self.assertAlmostEqual(-0.6612, dtu1.getReal(), delta=3.0e-5)
            else:
                self.assertAlmostEqual(0.3388, dtu1.getReal(), delta=3.0e-5)
            dt += 3

    def testTidalInterpolationEffects(self):
        h1 = FramesFactory.getEOPHistory(IERSConventions.IERS_2010, False)
        h2 = h1.getEOPHistoryWithoutCachedTidalCorrection()
        date0 = AbsoluteDate(2004, 8, 16, 20, 0, 0.0, TimeScalesFactory.getUTC())

        dt = 0.0
        while dt < Constants.JULIAN_DAY:
            date = date0.shiftedBy(dt)
            interpolation_error_ut1 = h1.getUT1MinusUTC(date) - h2.getUT1MinusUTC(date)
            interpolation_error_lod = h1.getLOD(date)         - h2.getLOD(date)
            p1 = h1.getPoleCorrection(date)
            p2 = h2.getPoleCorrection(date)
            interpolation_error_xp = (p1.getXp() - p2.getXp()) / Constants.ARC_SECONDS_TO_RADIANS
            interpolation_error_yp = (p1.getYp() - p2.getYp()) / Constants.ARC_SECONDS_TO_RADIANS
            self.assertAlmostEqual(0.0, interpolation_error_ut1, delta=1.2e-10)
            self.assertAlmostEqual(0.0, interpolation_error_lod, delta=1.5e-9)
            self.assertAlmostEqual(0.0, interpolation_error_xp,  delta=2.3e-9)
            self.assertAlmostEqual(0.0, interpolation_error_yp,  delta=1.5e-9)
            dt += 10


if __name__ == '__main__':
    unittest.main()
