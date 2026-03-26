"""
Translated from Java TimeIntervalDetectorTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from jpype import JImplements, JOverride

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.ode.events import Action  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.events import TimeIntervalDetector  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeInterval  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402


def make_state(date):
    """Create a minimal SpacecraftState at the given date."""
    pv = PVCoordinates(Vector3D(7000000., 0., 0.), Vector3D(0., 7500., 0.))
    orbit = CartesianOrbit(pv, FramesFactory.getGCRF(), date, 3.9860047e14)
    return SpacecraftState(orbit)


@JImplements('org.orekit.propagation.events.handlers.EventHandler')
class MockHandler:
    @JOverride
    def eventOccurred(self, s, detector, increasing):
        return Action.CONTINUE

    @JOverride
    def init(self, s0, t, detector):
        pass

    @JOverride
    def finish(self, final_state, detector):
        pass

    @JOverride
    def resetState(self, detector, old_state):
        return old_state


class TimeIntervalDetectorTest(unittest.TestCase):

    def testGetter(self):
        start_date = AbsoluteDate.ARBITRARY_EPOCH
        interval = TimeInterval.of(start_date, start_date.shiftedBy(1.0))
        detector = TimeIntervalDetector(MockHandler(), interval)
        actual_interval = detector.getTimeInterval()
        self.assertEqual(interval, actual_interval)

    def testDependsOnlyOnTime(self):
        start_date = AbsoluteDate.ARBITRARY_EPOCH
        interval = TimeInterval.of(start_date, start_date.shiftedBy(1.0))
        detector = TimeIntervalDetector(MockHandler(), interval)
        self.assertTrue(detector.dependsOnTimeOnly())

    def testGValue(self):
        start_date = AbsoluteDate.ARBITRARY_EPOCH
        interval = TimeInterval.of(start_date, start_date.shiftedBy(1.0))
        detector = TimeIntervalDetector(MockHandler(), interval)
        expected_g = 0.0
        self.assertAlmostEqual(expected_g,
                               detector.g(make_state(interval.getStartDate())), delta=1.0e-15)
        self.assertAlmostEqual(expected_g,
                               detector.g(make_state(interval.getEndDate())), delta=1.0e-15)

    def testGSign(self):
        start_date = AbsoluteDate.ARBITRARY_EPOCH
        dt = 1.0
        interval = TimeInterval.of(start_date, start_date.shiftedBy(dt))
        detector = TimeIntervalDetector(MockHandler(), interval)
        self.assertLess(detector.g(make_state(interval.getStartDate().shiftedBy(-dt))), 0.0)
        self.assertGreater(detector.g(make_state(interval.getStartDate().shiftedBy(dt / 2))), 0.0)
        self.assertLess(detector.g(make_state(interval.getEndDate().shiftedBy(dt))), 0.0)


if __name__ == '__main__':
    unittest.main()
