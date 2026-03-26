"""
Translated from Java NegateDetectorTest.java
testInitBackward/testInitForward are omitted: they require SpacecraftState mocking
which is not feasible since SpacecraftState is a concrete Java class.
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from jpype import JImplements, JOverride

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.events import DateDetector, NegateDetector, EventDetectionSettings  # noqa: E402
from org.orekit.propagation.events.handlers import EventHandler  # noqa: E402
from org.hipparchus.ode.events import Action  # noqa: E402


def make_mock_event_detector(g_value):
    """Create a Python object implementing EventDetector returning a fixed g value."""
    @JImplements('org.orekit.propagation.events.EventDetector')
    class _MockDetector:
        @JOverride
        def init(self, s0, t):
            pass

        @JOverride
        def g(self, s):
            return g_value[0]

        @JOverride
        def getDetectionSettings(self):
            return EventDetectionSettings.getDefaultEventDetectionSettings()

        @JOverride
        def getHandler(self):
            @JImplements('org.orekit.propagation.events.handlers.EventHandler')
            class _H:
                @JOverride
                def eventOccurred(self, s, d, inc):
                    return Action.CONTINUE

                @JOverride
                def init(self, s0, t, detector):
                    pass

                @JOverride
                def resetState(self, detector, old_state):
                    return old_state

            return _H()

    return _MockDetector()


class NegateDetectorTest(unittest.TestCase):

    def testGetDetector(self):
        expected_detector = DateDetector()
        detector = NegateDetector(expected_detector)
        self.assertEqual(expected_detector, detector.getDetector())
        self.assertEqual(expected_detector, detector.getOriginal())

    def testG(self):
        g_value = [1.0]
        a = make_mock_event_detector(g_value)
        detector = NegateDetector(a)

        # verify + to -
        g_value[0] = 1.0
        self.assertAlmostEqual(-1.0, detector.g(None), delta=0.0)

        # verify - to +
        g_value[0] = -1.0
        self.assertAlmostEqual(1.0, detector.g(None), delta=0.0)

    def testCreate(self):
        g_value = [0.0]
        a = make_mock_event_detector(g_value)
        detector = NegateDetector(a)

        actual = detector.withMaxCheck(100.0)
        self.assertAlmostEqual(100.0, actual.getMaxCheckInterval().currentInterval(None, True), delta=0.0)
        self.assertIs(actual.getOriginal(), a)


if __name__ == '__main__':
    unittest.main()
