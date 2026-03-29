import ctypes
from jpype.types import JLong
import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator, Well19937a  # noqa: E402
from org.orekit.estimation.measurements.generation import (  # noqa: E402
    ContinuousScheduler, Generator, GatheringSubscriber, PVBuilder,
)
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import BurstSelector, TimeScalesFactory  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from Force import POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON  # noqa: E402

SIGMA_P = 10.0
SIGMA_V = 0.01
BIAS_P  = 5.0
BIAS_V  = -0.003


class PVBuilderTest(unittest.TestCase):

    def _get_builder(self, random, satellite):
        covariance = MatrixUtils.createRealDiagonalMatrix([
            SIGMA_P * SIGMA_P, SIGMA_P * SIGMA_P, SIGMA_P * SIGMA_P,
            SIGMA_V * SIGMA_V, SIGMA_V * SIGMA_V, SIGMA_V * SIGMA_V,
        ])
        pvb = PVBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            SIGMA_P, SIGMA_V, 1.0, satellite
        )
        pvb.addModifier(Bias(
            ["pxBias", "pyBias", "pzBias", "vxBias", "vyBias", "vzBias"],
            [BIAS_P, BIAS_P, BIAS_P, BIAS_V, BIAS_V, BIAS_V],
            [1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
            [float('-inf')] * 6,
            [float('inf')]  * 6
        ))
        return pvb

    def _build_propagator(self):
        return EstimationTestUtils.createPropagator(self.context.initialOrbit, self.propagatorBuilder)

    def _do_test(self, seed, start_period, end_period, tolerance_p, tolerance_v):
        generator = Generator()
        max_burst_size = 10
        high_rate_step = 5.0
        burst_period   = 300.0

        generator.addPropagator(self._build_propagator())  # dummy 1
        generator.addPropagator(self._build_propagator())  # dummy 2
        satellite = generator.addPropagator(self._build_propagator())  # relevant 3
        generator.addPropagator(self._build_propagator())  # dummy 4

        generator.addScheduler(ContinuousScheduler(
            self._get_builder(Well19937a(JLong(ctypes.c_long(seed).value)), satellite),
            BurstSelector(max_burst_size, high_rate_step, burst_period, TimeScalesFactory.getUTC())
        ))

        gatherer = GatheringSubscriber()
        generator.addSubscriber(gatherer)

        period = self.context.initialOrbit.getKeplerianPeriod()
        t0 = self.context.initialOrbit.getDate().shiftedBy(start_period * period)
        t1 = self.context.initialOrbit.getDate().shiftedBy(end_period * period)
        generator.generate(t0, t1)

        measurements = gatherer.getGeneratedMeasurements()
        propagator = self._build_propagator()
        max_error_p = 0.0
        max_error_v = 0.0
        previous = None
        t_inf = t0 if t0.isBefore(t1) else t1
        t_sup = t1 if t0.isBefore(t1) else t0
        count = 0

        for measurement in measurements:
            date = measurement.getDate()
            m = measurement.getObservedValue()
            self.assertTrue(date.compareTo(t_inf) >= 0)
            self.assertTrue(date.compareTo(t_sup) <= 0)
            if previous is not None:
                expected = (burst_period - (max_burst_size - 1) * high_rate_step
                            if count % max_burst_size == 0 else high_rate_step)
                if t0.isBefore(t1):
                    self.assertAlmostEqual(expected, date.durationFrom(previous), delta=1.0e-10 * expected)
                else:
                    self.assertAlmostEqual(expected, previous.durationFrom(date), delta=1.0e-10 * expected)
            previous = date
            count += 1
            state = propagator.propagate(date)
            e = (measurement.getObservedMeasurement()
                 .estimateWithoutDerivatives([state])
                 .getEstimatedValue())
            for i in range(3):
                max_error_p = max(max_error_p, abs(e[i] - m[i]))
            for i in range(3, len(m)):
                max_error_v = max(max_error_v, abs(e[i] - m[i]))

        self.assertAlmostEqual(0.0, max_error_p, delta=tolerance_p)
        self.assertAlmostEqual(0.0, max_error_v, delta=tolerance_v)

    def setUp(self):
        self.context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        self.propagatorBuilder = self.context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True,
            1.0e-6, 300.0, 0.001,
            POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON
        )

    def test_forward(self):
        self._do_test(0x292b6e87436fe4c7, 0.0, 1.2, 3.7 * SIGMA_P, 3.3 * SIGMA_V)

    def test_backward(self):
        self._do_test(0x2f3285aa70b83c47, 0.0, -1.0, 3.1 * SIGMA_P, 3.3 * SIGMA_V)


if __name__ == '__main__':
    unittest.main()
