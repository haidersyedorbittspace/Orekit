"""
Translated from Java ApsideDetectorTest.java
"""
import math
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit, KeplerianOrbit, OrbitType  # noqa: E402
from org.orekit.propagation.analytical import EcksteinHechlerPropagator  # noqa: E402
from org.orekit.propagation.events import ApsideDetector, AbstractDetector, EventsLogger  # noqa: E402
from org.orekit.propagation.events.handlers import ContinueOnEvent  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402


class ApsideDetectorTest(unittest.TestCase):

    def setUp(self):
        utc = TimeScalesFactory.getUTC()
        position = Vector3D(-6142438.668, 3492467.56, -25767.257)
        velocity = Vector3D(506.0, 943.0, 7450)
        date = AbsoluteDate(2003, 9, 16, utc)
        orbit = CartesianOrbit(PVCoordinates(position, velocity),
                               FramesFactory.getEME2000(), date,
                               Constants.EIGEN5C_EARTH_MU)
        self.propagator = EcksteinHechlerPropagator(
            orbit,
            Constants.EIGEN5C_EARTH_EQUATORIAL_RADIUS,
            Constants.EIGEN5C_EARTH_MU,
            Constants.EIGEN5C_EARTH_C20,
            Constants.EIGEN5C_EARTH_C30,
            Constants.EIGEN5C_EARTH_C40,
            Constants.EIGEN5C_EARTH_C50,
            Constants.EIGEN5C_EARTH_C60)

    def testSimple(self):
        detector = (ApsideDetector(self.propagator.getInitialState().getOrbit())
                    .withMaxCheck(600.0)
                    .withThreshold(1.0e-12)
                    .withHandler(ContinueOnEvent()))

        self.assertAlmostEqual(600.0, detector.getMaxCheckInterval().currentInterval(None, True),
                               delta=1.0e-15)
        self.assertAlmostEqual(1.0e-12, detector.getThreshold(), delta=1.0e-15)
        self.assertEqual(AbstractDetector.DEFAULT_MAX_ITER, detector.getMaxIterationCount())

        logger = EventsLogger()
        self.propagator.addEventDetector(logger.monitorDetector(detector))
        self.propagator.propagate(
            self.propagator.getInitialState().getOrbit().getDate().shiftedBy(Constants.JULIAN_DAY))

        self.assertEqual(30, logger.getLoggedEvents().size())
        for e in logger.getLoggedEvents():
            o = OrbitType.KEPLERIAN.convertType(e.getState().getOrbit())
            kep = KeplerianOrbit(o)
            expected = 0.0 if e.isIncreasing() else math.pi
            # Normalize mean anomaly around expected value
            anomaly = kep.getMeanAnomaly()
            # Normalize to [-pi, pi] around expected
            diff = anomaly - expected
            while diff > math.pi:
                diff -= 2 * math.pi
            while diff < -math.pi:
                diff += 2 * math.pi
            self.assertAlmostEqual(0.0, diff, delta=4.0e-14)


if __name__ == '__main__':
    unittest.main()
