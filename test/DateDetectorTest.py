"""
Translated from Java DateDetectorTest.java
"""
import unittest
from datetime import datetime, timezone

import orekit_jpype
orekit_jpype.initVM()

from jpype import JImplements, JOverride

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JArray, JDouble  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.ode.events import Action  # noqa: E402
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import EquinoctialOrbit, OrbitType  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical.tle import TLE, TLEPropagator  # noqa: E402
from org.orekit.propagation.events import DateDetector, NodeDetector  # noqa: E402
from org.orekit.propagation.events.handlers import StopOnEvent  # noqa: E402
from org.orekit.propagation.integration import AdditionalDerivativesProvider, CombinedDerivatives  # noqa: E402
from org.orekit.propagation.numerical import NumericalPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402


def get_absolute_date_from_timestamp(timestamp):
    utc_dt = datetime.fromtimestamp(timestamp / 1000.0, tz=timezone.utc)
    year = utc_dt.year
    month = utc_dt.month
    day = utc_dt.day
    hour = utc_dt.hour
    minute = utc_dt.minute
    second = float(utc_dt.second)
    millis = utc_dt.microsecond / 1e6
    return AbsoluteDate(year, month, day, hour, minute, second,
                        TimeScalesFactory.getUTC()).shiftedBy(millis)


class DateDetectorTest(unittest.TestCase):

    def setUp(self):
        mu = 3.9860047e14
        position = Vector3D(-6142438.668, 3492467.560, -25767.25680)
        velocity = Vector3D(505.8479685, 942.7809215, 7435.922231)
        self.ini_date = AbsoluteDate(1969, 7, 28, 4, 0, 0.0, TimeScalesFactory.getTT())
        self.ini_orbit = EquinoctialOrbit(PVCoordinates(position, velocity),
                                          FramesFactory.getEME2000(), self.ini_date, mu)
        initial_state = SpacecraftState(self.ini_orbit)
        abs_tolerance = [0.001, 1.0e-9, 1.0e-9, 1.0e-6, 1.0e-6, 1.0e-6, 0.001]
        rel_tolerance = [1.0e-7, 1.0e-4, 1.0e-4, 1.0e-7, 1.0e-7, 1.0e-7, 1.0e-7]
        integrator = DormandPrince853Integrator(0.001, 1000, abs_tolerance, rel_tolerance)
        integrator.setInitialStepSize(60.0)
        self.propagator = NumericalPropagator(integrator)
        self.propagator.setInitialState(initial_state)
        self.dt = 60.0
        self.max_check = 10.0
        self.threshold = 10.e-10
        self.evtno = 0
        self.node_date = None
        self.date_detector = None

    def testIssue1676(self):
        expected_min_gap = 0.001
        self.assertAlmostEqual(expected_min_gap,
                               DateDetector(expected_min_gap, self.ini_date).getMinGap(),
                               delta=1.0e-10)

    def testSimpleTimer(self):
        date_detector = (DateDetector(self.ini_date.shiftedBy(2.0 * self.dt))
                         .withMaxCheck(self.max_check)
                         .withThreshold(self.threshold))
        self.assertAlmostEqual(2 * self.dt, date_detector.getDate().durationFrom(self.ini_date), delta=1.0e-10)

        @JImplements('org.orekit.propagation.integration.AdditionalDerivativesProvider')
        class DummyProvider:
            @JOverride
            def getName(self):
                return "dummy"

            @JOverride
            def getDimension(self):
                return 1

            @JOverride
            def combinedDerivatives(self, s):
                return CombinedDerivatives(JArray(JDouble)([0.0]), None)

            @JOverride
            def yields(self, s):
                return False

            @JOverride
            def init(self, s0, t):
                pass

        self.propagator.addAdditionalDerivativesProvider(DummyProvider())
        self.propagator.setInitialState(
            self.propagator.getInitialState().addAdditionalData("dummy",
                                                                 JArray(JDouble)([0.0])))
        self.propagator.setOrbitType(OrbitType.EQUINOCTIAL)
        self.propagator.addEventDetector(date_detector)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(100.0 * self.dt))
        self.assertAlmostEqual(2.0 * self.dt, final_state.getDate().durationFrom(self.ini_date),
                               delta=self.threshold)

    def testDefaultDetectionSettings(self):
        detector = DateDetector()
        self.assertEqual(DateDetector.DEFAULT_MAX_ITER, detector.getDetectionSettings().getMaxIterationCount())
        self.assertAlmostEqual(DateDetector.DEFAULT_THRESHOLD, detector.getDetectionSettings().getThreshold(),
                               delta=0.0)

    def testEmbeddedTimer(self):
        self.date_detector = DateDetector()
        self.assertIsNone(self.date_detector.getDate())
        test_self = self

        @JImplements('org.orekit.propagation.events.handlers.EventHandler')
        class NodeHandler:
            @JOverride
            def eventOccurred(self, s, nd, increasing):
                if increasing:
                    test_self.node_date = s.getDate()
                    test_self.date_detector.addEventDate(test_self.node_date.shiftedBy(test_self.dt))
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

        node_detector = (NodeDetector(self.ini_orbit, self.ini_orbit.getFrame())
                         .withHandler(NodeHandler()))
        self.propagator.addEventDetector(node_detector)
        self.propagator.addEventDetector(self.date_detector)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(100.0 * self.dt))
        self.assertAlmostEqual(self.dt, final_state.getDate().durationFrom(self.node_date),
                               delta=self.threshold)

    def testAutoEmbeddedTimer(self):
        test_self = self

        @JImplements('org.orekit.propagation.events.handlers.EventHandler')
        class AutoHandler:
            @JOverride
            def eventOccurred(self, s, dd, increasing):
                next_date = s.getDate().shiftedBy(-test_self.dt)
                dd.addEventDate(next_date)
                test_self.evtno += 1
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

        self.date_detector = (DateDetector(self.ini_date.shiftedBy(-self.dt))
                              .withMaxCheck(self.max_check)
                              .withThreshold(self.threshold)
                              .withHandler(AutoHandler()))
        self.propagator.addEventDetector(self.date_detector)
        self.propagator.propagate(self.ini_date.shiftedBy(-100.0 * self.dt))
        self.assertEqual(100, self.evtno)

    def testExceptionTimer(self):
        test_self = self

        @JImplements('org.orekit.propagation.events.handlers.EventHandler')
        class ExcHandler:
            @JOverride
            def eventOccurred(self, s, dd, increasing):
                step = (2.0 * test_self.max_check) if (test_self.evtno % 2 == 0) else (test_self.max_check / 2.0)
                next_date = s.getDate().shiftedBy(step)
                dd.addEventDate(next_date)
                test_self.evtno += 1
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

        with self.assertRaises(Exception):
            self.date_detector = (DateDetector(self.ini_date.shiftedBy(self.dt))
                                  .withMaxCheck(self.max_check)
                                  .withMinGap(self.max_check)
                                  .withThreshold(self.threshold)
                                  .withHandler(ExcHandler()))
            self.propagator.addEventDetector(self.date_detector)
            self.propagator.propagate(self.ini_date.shiftedBy(100.0 * self.dt))

    def testGenericHandler(self):
        self.date_detector = (DateDetector(self.ini_date.shiftedBy(self.dt))
                              .withMaxCheck(self.max_check)
                              .withThreshold(self.threshold))

        @JImplements('org.orekit.propagation.events.handlers.EventHandler')
        class GenericHandler:
            @JOverride
            def eventOccurred(self, s, detector, increasing):
                return Action.STOP

            @JOverride
            def init(self, s0, t, detector):
                pass

            @JOverride
            def finish(self, final_state, detector):
                pass

            @JOverride
            def resetState(self, detector, old_state):
                raise RuntimeError("Should not be called")

        self.date_detector = self.date_detector.withHandler(GenericHandler())
        self.propagator.addEventDetector(self.date_detector)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(100 * self.dt))
        self.assertAlmostEqual(self.dt, final_state.getDate().durationFrom(self.ini_date),
                               delta=self.threshold)

    def testIssue935(self):
        start = 1570802400000
        end   = 1570838399000

        tle = TLE("1 43197U 18015F   19284.07336221  .00000533  00000-0  24811-4 0  9998",
                  "2 43197  97.4059  50.1428 0017543 265.5429 181.0400 15.24136761 93779")
        propagator = TLEPropagator.selectExtrapolator(tle)

        max_check = int((end - start) / 2000)
        date_detector = (DateDetector(get_absolute_date_from_timestamp(start))
                         .withMaxCheck(float(max_check))
                         .withThreshold(1.0e-6)
                         .withHandler(StopOnEvent()))
        date_detector.addEventDate(get_absolute_date_from_timestamp(end))
        propagator.addEventDetector(date_detector)

        start_date = get_absolute_date_from_timestamp(start)
        end_date   = get_absolute_date_from_timestamp(end)
        last_state = propagator.propagate(start_date, end_date.shiftedBy(1.0))
        self.assertAlmostEqual(0.0, last_state.getDate().durationFrom(end_date), delta=1.0e-15)

    def testDependsOnlyOnTime(self):
        detector = DateDetector()
        self.assertTrue(detector.dependsOnTimeOnly())


if __name__ == '__main__':
    unittest.main()
