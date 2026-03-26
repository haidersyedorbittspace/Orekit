"""
Translated from Java OrDetectorTest.java
testInit is omitted: requires Mockito-style verification of method calls on Java interfaces.
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from jpype import JImplements, JOverride

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.ode.events import Action  # noqa: E402
from org.orekit.propagation.events import BooleanDetector, EventDetectionSettings  # noqa: E402
from org.orekit.propagation.events.handlers import EventHandler  # noqa: E402


def make_mock_detector(state):
    """Create a Python EventDetector whose g() returns state['g']."""
    @JImplements('org.orekit.propagation.events.EventDetector')
    class _MockDetector:
        @JOverride
        def init(self, s0, t):
            pass

        @JOverride
        def g(self, s):
            return state['g']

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


class OrDetectorTest(unittest.TestCase):

    def setUp(self):
        self.state_a = {'g': 0.0}
        self.state_b = {'g': 0.0}
        self.a = make_mock_detector(self.state_a)
        self.b = make_mock_detector(self.state_b)
        self.or_detector = BooleanDetector.orCombine(self.a, self.b)

    def testG(self):
        # zero cases
        self.state_a['g'] = 0.0; self.state_b['g'] = 0.0
        self.assertAlmostEqual(0.0, self.or_detector.g(None), delta=0)
        self.state_a['g'] = -1.0; self.state_b['g'] = 0.0
        self.assertAlmostEqual(0.0, self.or_detector.g(None), delta=0)
        self.state_a['g'] = 0.0; self.state_b['g'] = -1.0
        self.assertAlmostEqual(0.0, self.or_detector.g(None), delta=0)

        # negative case
        self.state_a['g'] = -1.0; self.state_b['g'] = -1.0
        self.assertLess(self.or_detector.g(None), 0)

        # positive cases
        self.state_a['g'] = 0.0; self.state_b['g'] = 1.0
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = 1.0; self.state_b['g'] = -1.0
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = 1.0; self.state_b['g'] = 0.0
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = -1.0; self.state_b['g'] = 1.0
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = 1.0; self.state_b['g'] = 1.0
        self.assertGreater(self.or_detector.g(None), 0)

    def testCancellation(self):
        self.state_a['g'] = -1e-10; self.state_b['g'] = -1e10
        self.assertLess(self.or_detector.g(None), 0)
        self.state_a['g'] = -1e10; self.state_b['g'] = -1e-10
        self.assertLess(self.or_detector.g(None), 0)
        self.state_a['g'] = -1e10; self.state_b['g'] = 1e-10
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = 1e-10; self.state_b['g'] = -1e10
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = 1e10; self.state_b['g'] = -1e-10
        self.assertGreater(self.or_detector.g(None), 0)
        self.state_a['g'] = -1e-10; self.state_b['g'] = 1e10
        self.assertGreater(self.or_detector.g(None), 0)

    def testZeroDetectors(self):
        from java.util import Collections
        with self.assertRaises(Exception):
            BooleanDetector.orCombine(Collections.emptyList())


if __name__ == '__main__':
    unittest.main()
