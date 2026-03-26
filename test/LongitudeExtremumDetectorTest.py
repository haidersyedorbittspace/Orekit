"""
Translated from Java LongitudeExtremumDetectorTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.bodies import OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import EquinoctialOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation.analytical import EcksteinHechlerPropagator, KeplerianPropagator  # noqa: E402
from org.orekit.propagation.events import AbstractDetector, LongitudeExtremumDetector, EventsLogger  # noqa: E402
from org.orekit.propagation.events.handlers import ContinueOnEvent  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions, PVCoordinates  # noqa: E402


class LongitudeExtremumDetectorTest(unittest.TestCase):

    def testNoCrossing(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))

        d = (LongitudeExtremumDetector(earth)
             .withMaxCheck(60.0)
             .withThreshold(1.e-6)
             .withHandler(ContinueOnEvent()))

        self.assertAlmostEqual(60.0, d.getMaxCheckInterval().currentInterval(None, True), delta=1.0e-15)
        self.assertAlmostEqual(1.0e-6, d.getThreshold(), delta=1.0e-15)
        self.assertEqual(AbstractDetector.DEFAULT_MAX_ITER, d.getMaxIterationCount())
        self.assertEqual(earth, d.getBody())

        utc = TimeScalesFactory.getUTC()
        position = Vector3D(-6142438.668, 3492467.56, -25767.257)
        velocity = Vector3D(505.848, 942.781, 7435.922)
        date = AbsoluteDate(2003, 9, 16, utc)
        orbit = EquinoctialOrbit(PVCoordinates(position, velocity),
                                 FramesFactory.getEME2000(), date,
                                 Constants.EIGEN5C_EARTH_MU)

        propagator = EcksteinHechlerPropagator(
            orbit,
            Constants.EIGEN5C_EARTH_EQUATORIAL_RADIUS,
            Constants.EIGEN5C_EARTH_MU,
            Constants.EIGEN5C_EARTH_C20,
            Constants.EIGEN5C_EARTH_C30,
            Constants.EIGEN5C_EARTH_C40,
            Constants.EIGEN5C_EARTH_C50,
            Constants.EIGEN5C_EARTH_C60)

        logger = EventsLogger()
        propagator.addEventDetector(logger.monitorDetector(d))
        propagator.propagate(date.shiftedBy(Constants.JULIAN_DAY))
        self.assertEqual(0, logger.getLoggedEvents().size())

    def testZigZag(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))

        d = (LongitudeExtremumDetector(600.0, 1.e-6, earth)
             .withHandler(ContinueOnEvent()))

        self.assertAlmostEqual(600.0, d.getMaxCheckInterval().currentInterval(None, True), delta=1.0e-15)
        self.assertAlmostEqual(1.0e-6, d.getThreshold(), delta=1.0e-15)
        self.assertEqual(AbstractDetector.DEFAULT_MAX_ITER, d.getMaxIterationCount())

        orbit = KeplerianOrbit(24464560.0, 0.7311, 0.122138, 3.10686, 1.00681,
                               0.048363, PositionAngleType.MEAN,
                               FramesFactory.getEME2000(),
                               AbsoluteDate.J2000_EPOCH,
                               Constants.EIGEN5C_EARTH_MU)

        propagator = KeplerianPropagator(orbit)
        logger = EventsLogger()
        propagator.addEventDetector(logger.monitorDetector(d))
        propagator.propagate(orbit.getDate().shiftedBy(Constants.JULIAN_DAY))

        expected_longitudes = [74.8511595865, 39.5103244928, -84.2572907247,
                                -119.598124966, 116.6342589464]
        expected_latitudes = [-3.840425646067, 3.423723606556, -3.84041982822,
                               3.423721448341, -3.84041336057]

        self.assertEqual(5, logger.getLoggedEvents().size())
        angular_tolerance = 1e-2
        for i in range(5):
            state = logger.getLoggedEvents().get(i).getState()
            gp = earth.transform(state.getPosition(earth.getBodyFrame()),
                                 earth.getBodyFrame(), None)
            self.assertAlmostEqual(expected_longitudes[i],
                                   FastMath.toDegrees(gp.getLongitude()), delta=angular_tolerance)
            self.assertAlmostEqual(expected_latitudes[i],
                                   FastMath.toDegrees(gp.getLatitude()), delta=angular_tolerance)


if __name__ == '__main__':
    unittest.main()
