# Base class for ground-station measurement builder tests.
# Not a unittest.TestCase itself — concrete subclasses mix this in with TestCase.

import ctypes
from jpype.types import JLong
import sys
import math

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.random import Well19937a  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements.generation import (  # noqa: E402
    EventBasedScheduler, Generator, GatheringSubscriber, SignSemantic,
)
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation.events.handlers import ContinueOnEvent  # noqa: E402
from org.orekit.time import FixedStepSelector, TimeScalesFactory  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from Force import POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON  # noqa: E402


class AbstractGroundMeasurementBuilderTestBase:
    """
    Shared setUp / doTest logic for all single-station ground measurement builder tests.
    Mix this into a unittest.TestCase subclass.
    """

    def get_builder(self, random, ground_station, satellite):
        raise NotImplementedError("Subclasses must implement get_builder()")

    def _build_propagator(self):
        return EstimationTestUtils.createPropagator(self.context.initialOrbit, self.propagatorBuilder)

    def doTest(self, seed, start_period, end_period, expected_measurements, tolerance):
        generator = Generator()
        step = 60.0
        generator.addPropagator(self._build_propagator())  # dummy 1
        generator.addPropagator(self._build_propagator())  # dummy 2
        satellite = generator.addPropagator(self._build_propagator())  # relevant 3
        generator.addPropagator(self._build_propagator())  # dummy 4

        generator.addScheduler(EventBasedScheduler(
            self.get_builder(Well19937a(JLong(ctypes.c_long(seed).value)), self.context.stations.get(0), satellite),
            FixedStepSelector(step, TimeScalesFactory.getUTC()),
            generator.getPropagator(satellite),
            EstimationTestUtils.getElevationDetector(
                self.context.stations.get(0).getBaseFrame(),
                FastMath.toRadians(5.0)
            ).withHandler(ContinueOnEvent()),
            SignSemantic.FEASIBLE_MEASUREMENT_WHEN_POSITIVE
        ))

        gatherer = GatheringSubscriber()
        generator.addSubscriber(gatherer)

        period = self.context.initialOrbit.getKeplerianPeriod()
        t0 = self.context.initialOrbit.getDate().shiftedBy(start_period * period)
        t1 = self.context.initialOrbit.getDate().shiftedBy(end_period * period)
        generator.generate(t0, t1)

        measurements = gatherer.getGeneratedMeasurements()
        self.assertEqual(expected_measurements, measurements.size())

        propagator = self._build_propagator()
        max_error = 0.0
        previous = None
        t_inf = t0 if t0.isBefore(t1) else t1
        t_sup = t1 if t0.isBefore(t1) else t0

        for measurement in measurements:
            date = measurement.getDate()
            m = measurement.getObservedValue()
            self.assertTrue(date.compareTo(t_inf) >= 0)
            self.assertTrue(date.compareTo(t_sup) <= 0)
            if previous is not None:
                if t0.isBefore(t1):
                    self.assertTrue(date.durationFrom(previous) >= 0.999999 * step)
                else:
                    self.assertTrue(previous.durationFrom(date) >= 0.999999 * step)
            previous = date

            from org.orekit.propagation import SpacecraftState  # noqa: E402
            state = propagator.propagate(date)
            e = (measurement.getObservedMeasurement()
                 .estimateWithoutDerivatives([state])
                 .getEstimatedValue())
            for i in range(len(m)):
                max_error = max(max_error, abs(e[i] - m[i]))

        self.assertAlmostEqual(0.0, max_error, delta=tolerance)

    def setUp(self):
        self.context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        self.propagatorBuilder = self.context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True,
            1.0e-6, 300.0, 0.001,
            POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON
        )
