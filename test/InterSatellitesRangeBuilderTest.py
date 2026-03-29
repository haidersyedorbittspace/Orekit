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
    EventBasedScheduler, Generator, GatheringSubscriber, InterSatellitesRangeBuilder, SignSemantic,
)
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.propagation.events import InterSatDirectViewDetector  # noqa: E402
from org.orekit.time import FixedStepSelector, TimeScalesFactory  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from Force import POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON  # noqa: E402

SIGMA = 0.5
BIAS_VAL = -0.01


class InterSatellitesRangeBuilderTest(unittest.TestCase):

    def _get_builder(self, random, receiver, remote):
        covariance = MatrixUtils.createRealDiagonalMatrix([SIGMA * SIGMA])
        isrb = InterSatellitesRangeBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            receiver, remote, True, SIGMA, 1.0
        )
        isrb.addModifier(Bias(
            ["bias"], [BIAS_VAL], [1.0],
            [float('-inf')], [float('inf')]
        ))
        return isrb

    def _build_propagator(self):
        return EstimationTestUtils.createPropagator(self.context.initialOrbit, self.propagatorBuilder)

    def _do_test(self, seed, start_period, end_period, filter_fn,
                 expected_count, expected_min, expected_max, tolerance):
        o1 = self.context.initialOrbit
        o2 = KeplerianOrbit(
            PVCoordinates(o1.getPosition(), o1.getVelocity().negate()),
            o1.getFrame(), o1.getDate(), o1.getMu()
        )

        generator = Generator()
        generator.addPropagator(self._build_propagator())  # dummy 1
        generator.addPropagator(self._build_propagator())  # dummy 2
        receiver = generator.addPropagator(self._build_propagator())  # relevant 3
        generator.addPropagator(self._build_propagator())  # dummy 4
        remote = generator.addPropagator(KeplerianPropagator(o2))  # relevant 5
        step = 60.0

        generator.addScheduler(EventBasedScheduler(
            self._get_builder(Well19937a(JLong(ctypes.c_long(seed).value)), receiver, remote),
            FixedStepSelector(step, TimeScalesFactory.getUTC()),
            filter_fn,
            generator.getPropagator(receiver),
            InterSatDirectViewDetector(self.context.earth, KeplerianPropagator(o2)),
            SignSemantic.FEASIBLE_MEASUREMENT_WHEN_POSITIVE
        ))

        gatherer = GatheringSubscriber()
        generator.addSubscriber(gatherer)

        period = o1.getKeplerianPeriod()
        t0 = o1.getDate().shiftedBy(start_period * period)
        t1 = o1.getDate().shiftedBy(end_period * period)
        generator.generate(t0, t1)

        measurements = gatherer.getGeneratedMeasurements()
        self.assertEqual(expected_count, measurements.size())

        propagator1 = self._build_propagator()
        propagator2 = KeplerianPropagator(o2)

        max_error = 0.0
        val_min = float('inf')
        val_max = float('-inf')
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
            e = (measurement.getObservedMeasurement()
                 .estimateWithoutDerivatives([propagator1.propagate(date), propagator2.propagate(date)])
                 .getEstimatedValue())
            for i in range(len(m)):
                max_error = max(max_error, abs(e[i] - m[i]))
                val_min = min(val_min, e[i])
                val_max = max(val_max, e[i])

        self.assertAlmostEqual(0.0, max_error, delta=tolerance)
        self.assertAlmostEqual(expected_min, val_min, delta=tolerance)
        self.assertAlmostEqual(expected_max, val_max, delta=tolerance)

    def setUp(self):
        self.context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        self.propagatorBuilder = self.context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True,
            1.0e-6, 300.0, 0.001,
            POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON
        )

    def test_forward_all(self):
        self._do_test(0xc82a56322345dc25, 0.0, 1.2, lambda e: True,
                      264, 73485.963, 28386637.208, 2.8 * SIGMA)

    def test_forward_ignore_small(self):
        self._do_test(0xc82a56322345dc25, 0.0, 1.2,
                      lambda e: e.getEstimatedValue()[0] > 10000000.0,
                      182, 10111578.965, 28386637.208, 2.8 * SIGMA)

    def test_forward_ignore_large(self):
        self._do_test(0xc82a56322345dc25, 0.0, 1.2,
                      lambda e: e.getEstimatedValue()[0] <= 10000000.0,
                      82, 73485.963, 9969288.418, 2.8 * SIGMA)

    def test_backward_all(self):
        self._do_test(0x95c10149c4891232, 0.0, -1.0, lambda e: True,
                      219, 243749.068, 28279283.197, 2.6 * SIGMA)

    def test_backward_ignore_small(self):
        self._do_test(0x95c10149c4891232, 0.0, -1.0,
                      lambda e: e.getEstimatedValue()[0] > 10000000.0,
                      153, 10131712.178, 28279283.197, 2.6 * SIGMA)

    def test_backward_ignore_large(self):
        self._do_test(0x95c10149c4891232, 0.0, -1.0,
                      lambda e: e.getEstimatedValue()[0] <= 10000000.0,
                      66, 243749.068, 9950029.194, 2.6 * SIGMA)


if __name__ == '__main__':
    unittest.main()
