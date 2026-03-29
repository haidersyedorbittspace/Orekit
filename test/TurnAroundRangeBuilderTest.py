import ctypes
from jpype.types import JLong
import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator, Well19937a  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements.generation import (  # noqa: E402
    EventBasedScheduler, Generator, GatheringSubscriber, SignSemantic, TurnAroundRangeBuilder,
)
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import FixedStepSelector, TimeScalesFactory  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from Force import POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON  # noqa: E402

SIGMA = 10.0
BIAS_VAL = -7.0


class TurnAroundRangeBuilderTest(unittest.TestCase):

    def _get_builder(self, random, primary, secondary, satellite):
        covariance = MatrixUtils.createRealDiagonalMatrix([SIGMA * SIGMA])
        rb = TurnAroundRangeBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            primary, secondary, SIGMA, 1.0, satellite
        )
        rb.addModifier(Bias(
            ["bias"], [BIAS_VAL], [1.0],
            [float('-inf')], [float('inf')]
        ))
        return rb

    def _build_propagator(self):
        return EstimationTestUtils.createPropagator(self.context.initialOrbit, self.propagatorBuilder)

    def _do_test(self, seed, start_period, end_period, tolerance):
        generator = Generator()
        step = 60.0

        entry = self.context.TARstations.entrySet().iterator().next()
        primary = entry.getKey()
        secondary = entry.getValue()

        generator.addPropagator(self._build_propagator())  # dummy 1
        generator.addPropagator(self._build_propagator())  # dummy 2
        satellite = generator.addPropagator(self._build_propagator())  # relevant 3
        generator.addPropagator(self._build_propagator())  # dummy 4

        from org.orekit.propagation.events import BooleanDetector  # noqa: E402
        generator.addScheduler(EventBasedScheduler(
            self._get_builder(Well19937a(JLong(ctypes.c_long(seed).value)), primary, secondary, satellite),
            FixedStepSelector(step, TimeScalesFactory.getUTC()),
            generator.getPropagator(satellite),
            BooleanDetector.andCombine(
                EstimationTestUtils.getElevationDetector(primary.getBaseFrame(), FastMath.toRadians(5.0)),
                EstimationTestUtils.getElevationDetector(secondary.getBaseFrame(), FastMath.toRadians(5.0))
            ),
            SignSemantic.FEASIBLE_MEASUREMENT_WHEN_POSITIVE
        ))

        gatherer = GatheringSubscriber()
        generator.addSubscriber(gatherer)

        period = self.context.initialOrbit.getKeplerianPeriod()
        t0 = self.context.initialOrbit.getDate().shiftedBy(start_period * period)
        t1 = self.context.initialOrbit.getDate().shiftedBy(end_period * period)
        generator.generate(t0, t1)

        measurements = gatherer.getGeneratedMeasurements()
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

    def test_forward(self):
        self._do_test(0xf50c0ce7c8c1dab2, 0.0, 1.2, 3.2 * SIGMA)

    def test_backward(self):
        self._do_test(0x453a681440d01832, 0.0, -1.0, 2.6 * SIGMA)


if __name__ == '__main__':
    unittest.main()
