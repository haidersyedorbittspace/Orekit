"""
Translated from Java IodGibbsTest.java (standalone tests that don't require EstimationTestUtils)
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.iod import IodGibbs  # noqa: E402
from org.orekit.estimation.measurements import ObservableSatellite, Position, PV  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402


class IodGibbsStandaloneTest(unittest.TestCase):

    def testGibbs3(self):
        """From Vallado, 3rd ed, Example 7-4, p463 — positions in meters."""
        mu = Constants.WGS84_EARTH_MU

        gibbs = IodGibbs(mu)

        posR1 = Vector3D(3419855.64, 6019826.02, 2784600.22)
        posR2 = Vector3D(2935911.95, 6326183.24, 2660595.84)
        posR3 = Vector3D(2434952.02, 6597386.74, 2521523.11)

        utc = TimeScalesFactory.getUTC()
        dateRef = AbsoluteDate(2000, 1, 1, 0, 0, 0.0, utc)
        date2 = dateRef.shiftedBy(76.48)
        date3 = dateRef.shiftedBy(153.04)

        # Reference result
        velR2 = Vector3D(-6441.632, 3777.625, -1720.582)

        orbit = gibbs.estimate(FramesFactory.getEME2000(),
                               posR1, dateRef, posR2, date2, posR3, date3)

        self.assertAlmostEqual(0.0, orbit.getVelocity().getNorm() - velR2.getNorm(), delta=1.0)

    def testIssue751(self):
        """Issue 751 — using Position measurements (meters) with WGS84 mu."""
        mu = Constants.WGS84_EARTH_MU
        satellite = ObservableSatellite(0)

        gibbs = IodGibbs(mu)

        posR1 = Vector3D(3419855.64, 6019826.02, 2784600.22)
        posR2 = Vector3D(2935911.95, 6326183.24, 2660595.84)
        posR3 = Vector3D(2434952.02, 6597386.74, 2521523.11)

        utc = TimeScalesFactory.getUTC()
        dateRef = AbsoluteDate(2000, 1, 1, 0, 0, 0.0, utc)
        date2 = dateRef.shiftedBy(76.48)
        date3 = dateRef.shiftedBy(153.04)

        # Reference result
        velR2 = Vector3D(-6441.632, 3777.625, -1720.582)

        orbit = gibbs.estimate(FramesFactory.getEME2000(),
                               Position(dateRef, posR1, 1.0, 1.0, satellite),
                               Position(date2, posR2, 1.0, 1.0, satellite),
                               Position(date3, posR3, 1.0, 1.0, satellite))

        self.assertAlmostEqual(0.0, orbit.getVelocity().getNorm() - velR2.getNorm(), delta=1.0)

    def testNonDifferentDatesForObservations(self):
        """Three observations at the same date should raise OrekitException."""
        mu = Constants.WGS84_EARTH_MU
        frame = FramesFactory.getEME2000()
        utc = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2000, 2, 24, 11, 35, 47.0, utc)
        satellite = ObservableSatellite(0)
        pv1 = PV(date, Vector3D.PLUS_I, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv2 = PV(date, Vector3D.PLUS_J, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv3 = PV(date, Vector3D.PLUS_K, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)

        gibbs = IodGibbs(mu)
        with self.assertRaises(Exception):
            gibbs.estimate(frame, pv1, pv2, pv3)

    def testNonCoplanarPoints(self):
        """Three non-coplanar unit vectors at different times should raise OrekitException."""
        mu = Constants.WGS84_EARTH_MU
        frame = FramesFactory.getEME2000()
        utc = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2000, 2, 24, 11, 35, 47.0, utc)
        satellite = ObservableSatellite(0)
        pv1 = PV(date, Vector3D.PLUS_I, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv2 = PV(date.shiftedBy(1.0), Vector3D.PLUS_J, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv3 = PV(date.shiftedBy(2.0), Vector3D.PLUS_K, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)

        gibbs = IodGibbs(mu)
        with self.assertRaises(Exception):
            gibbs.estimate(frame, pv1, pv2, pv3)


if __name__ == '__main__':
    unittest.main()
