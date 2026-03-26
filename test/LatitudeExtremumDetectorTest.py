"""
Translated from Java LatitudeExtremumDetectorTest.java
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
from org.orekit.orbits import EquinoctialOrbit  # noqa: E402
from org.orekit.propagation.analytical import EcksteinHechlerPropagator  # noqa: E402
from org.orekit.propagation.events import AbstractDetector, LatitudeExtremumDetector, EventsLogger  # noqa: E402
from org.orekit.propagation.events.handlers import ContinueOnEvent  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions, PVCoordinates  # noqa: E402


class LatitudeExtremumDetectorTest(unittest.TestCase):

    def testLEO(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))

        d = (LatitudeExtremumDetector(earth)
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

        for e in logger.getLoggedEvents():
            state = e.getState()
            latitude = earth.transform(state.getPosition(earth.getBodyFrame()),
                                       earth.getBodyFrame(), None).getLatitude()
            if e.isIncreasing():
                self.assertAlmostEqual(-81.863, FastMath.toDegrees(latitude), delta=0.001)
            else:
                self.assertAlmostEqual(+81.863, FastMath.toDegrees(latitude), delta=0.001)

        self.assertEqual(29, logger.getLoggedEvents().size())


if __name__ == '__main__':
    unittest.main()
