import unittest
from jpype import JArray, JDouble, JImplements, JOverride
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.ode.events import Action  # noqa: E402
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import EquinoctialOrbit  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.events import AdapterDetector, DateDetector, DetectorModifier  # noqa: E402
from org.orekit.propagation.numerical import NumericalPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402


@JImplements('org.orekit.propagation.events.DetectorModifier')
class TestDetectorModifier:
    def __init__(self, detector):
        self._detector = detector

    @JOverride
    def getDetector(self):
        return self._detector

    @JOverride
    def g(self, state):
        return self._detector.g(state)

    @JOverride
    def getHandler(self):
        return self._detector.getHandler()

    @JOverride
    def getDetectionSettings(self):
        return self._detector.getDetectionSettings()

    @JOverride
    def init(self, s0, t):
        self._detector.init(s0, t)

    @JOverride
    def finish(self, final_state):
        self._detector.finish(final_state)

    @JOverride
    def dependsOnTimeOnly(self):
        return self._detector.dependsOnTimeOnly()

    @JOverride
    def reset(self, state, target):
        return self._detector.reset(state, target)


@JImplements('org.orekit.propagation.events.handlers.EventHandler')
class CountingResetHandler:
    def __init__(self):
        self.count = 0

    @JOverride
    def eventOccurred(self, s, detector, increasing):
        self.count += 1
        return Action.RESET_STATE

    @JOverride
    def init(self, s0, t, detector):
        pass

    @JOverride
    def finish(self, final_state, detector):
        pass

    @JOverride
    def resetState(self, detector, old_state):
        return old_state


@JImplements('org.orekit.propagation.events.DetectorModifier')
class OverrideHandlerModifier:
    def __init__(self, detector, handler):
        self._detector = detector
        self._handler = handler

    @JOverride
    def getDetector(self):
        return self._detector

    @JOverride
    def getHandler(self):
        return self._handler

    @JOverride
    def g(self, state):
        return self._detector.g(state)

    @JOverride
    def getDetectionSettings(self):
        return self._detector.getDetectionSettings()

    @JOverride
    def init(self, s0, t):
        self._detector.init(s0, t)

    @JOverride
    def finish(self, final_state):
        self._detector.finish(final_state)

    @JOverride
    def dependsOnTimeOnly(self):
        return self._detector.dependsOnTimeOnly()

    @JOverride
    def reset(self, state, target):
        return self._detector.reset(state, target)


def _make_propagator():
    mu = 3.9860047e14
    position = Vector3D(-6142438.668, 3492467.560, -25767.25680)
    velocity = Vector3D(505.8479685, 942.7809215, 7435.922231)
    ini_date = AbsoluteDate(1969, 7, 28, 4, 0, 0.0, TimeScalesFactory.getTT())
    ini_orbit = EquinoctialOrbit(PVCoordinates(position, velocity),
                                 FramesFactory.getEME2000(), ini_date, mu)
    initial_state = SpacecraftState(ini_orbit)
    abs_tol = JArray(JDouble)([0.001, 1.0e-9, 1.0e-9, 1.0e-6, 1.0e-6, 1.0e-6, 0.001])
    rel_tol = JArray(JDouble)([1.0e-7, 1.0e-4, 1.0e-4, 1.0e-7, 1.0e-7, 1.0e-7, 1.0e-7])
    integrator = DormandPrince853Integrator(0.001, 1000.0, abs_tol, rel_tol)
    integrator.setInitialStepSize(60.0)
    propagator = NumericalPropagator(integrator)
    propagator.setInitialState(initial_state)
    return propagator, ini_date


_DT = 60.0
_MAX_CHECK = 10.0
_THRESHOLD = 10.0e-10


class DetectorModifierTest(unittest.TestCase):

    def setUp(self):
        self.propagator, self.ini_date = _make_propagator()

    def test_simple_timer(self):
        date_detector = (DateDetector(self.ini_date.shiftedBy(2.0 * _DT))
                         .withMaxCheck(_MAX_CHECK)
                         .withThreshold(_THRESHOLD))
        adapter = TestDetectorModifier(date_detector)
        self.assertEqual(date_detector, adapter.getDetector())
        self.assertAlmostEqual(2.0 * _DT, date_detector.getDate().durationFrom(self.ini_date),
                               delta=1.0e-10)
        self.propagator.addEventDetector(adapter)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(100.0 * _DT))
        self.assertAlmostEqual(2.0 * _DT, final_state.getDate().durationFrom(self.ini_date),
                               delta=_THRESHOLD)

    def test_override_handler(self):
        date_detector = (DateDetector(self.ini_date.shiftedBy(2.0 * _DT))
                         .withMaxCheck(_MAX_CHECK)
                         .withThreshold(_THRESHOLD))
        handler = CountingResetHandler()
        adapter = OverrideHandlerModifier(date_detector, handler)
        self.assertEqual(date_detector, adapter.getDetector())
        self.propagator.addEventDetector(adapter)
        self.assertEqual(0, handler.count)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(100.0 * _DT))
        self.assertEqual(1, handler.count)
        self.assertAlmostEqual(100.0 * _DT, final_state.getDate().durationFrom(self.ini_date),
                               delta=_THRESHOLD)

    def test_adapter_detector(self):
        detector = DateDetector()
        adapter_detector = AdapterDetector(detector)
        modifier = TestDetectorModifier(detector)
        self.assertEqual(modifier.getDetector(), adapter_detector.getDetector())


if __name__ == '__main__':
    unittest.main()
