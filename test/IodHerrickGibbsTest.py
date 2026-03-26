"""
Translated from Java IodHerrickGibbsTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.iod import IodHerrickGibbs  # noqa: E402
from org.orekit.estimation.measurements import ObservableSatellite, Position, PV  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402


class IodHerrickGibbsTest(unittest.TestCase):

    def testCompareWithVallado(self):
        """Test from Vallado 4th ed, Example 7-4, p467.
        NOTE: positions are in KILOMETERS, mu is in km³/s²."""
        # mu in km³/s²
        gibbs = IodHerrickGibbs(398600.4418)
        satellite = ObservableSatellite(0)

        # Positions in km
        r1 = Vector3D(3419.85564, 6019.82602, 2784.60022)
        r2 = Vector3D(2935.91195, 6326.18324, 2660.59584)
        r3 = Vector3D(2434.95202, 6597.38674, 2521.52311)

        t1 = AbsoluteDate.J2000_EPOCH
        t2 = t1.shiftedBy(76.48)
        t3 = t1.shiftedBy(153.04)

        # Reference velocity (km/s) from Vallado's GitHub validation
        referenceV2 = Vector3D(-6.441557227511062, 3.777559606719521, -1.7205675602414345)

        orbit = gibbs.estimate(FramesFactory.getEME2000(),
                               Position(t1, r1, 1.0, 1.0, satellite),
                               Position(t2, r2, 1.0, 1.0, satellite),
                               Position(t3, r3, 1.0, 1.0, satellite))

        self.assertAlmostEqual(0.0, orbit.durationFrom(t2), delta=1.0e-10)
        self.assertAlmostEqual(r2.getNorm(), orbit.getPosition().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(referenceV2.getNorm(), orbit.getVelocity().getNorm(), delta=1.0e-10)

    def testNonDifferentDatesForObservations(self):
        """pv1 and pv3 share the same date — should raise OrekitException."""
        utc = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2000, 2, 24, 11, 35, 47.0, utc)
        satellite = ObservableSatellite(0)
        pv1 = PV(date, Vector3D.PLUS_I, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv2 = PV(date.shiftedBy(1.0), Vector3D.PLUS_J, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv3 = PV(date, Vector3D.PLUS_K, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)

        with self.assertRaises(Exception):
            IodHerrickGibbs(Constants.WGS84_EARTH_MU).estimate(
                FramesFactory.getEME2000(), pv1, pv2, pv3)

    def testNonCoplanarPoints(self):
        """Three non-coplanar unit vectors should raise OrekitException."""
        utc = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2000, 2, 24, 11, 35, 47.0, utc)
        satellite = ObservableSatellite(0)
        pv1 = PV(date, Vector3D.PLUS_I, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv2 = PV(date.shiftedBy(1.0), Vector3D.PLUS_J, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)
        pv3 = PV(date.shiftedBy(2.0), Vector3D.PLUS_K, Vector3D.ZERO, 1.0, 1.0, 1.0, satellite)

        with self.assertRaises(Exception):
            IodHerrickGibbs(Constants.WGS84_EARTH_MU).estimate(
                FramesFactory.getEME2000(), pv1, pv2, pv3)


if __name__ == '__main__':
    unittest.main()
