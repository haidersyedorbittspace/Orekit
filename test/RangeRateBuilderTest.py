import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator  # noqa: E402
from org.orekit.estimation.measurements.generation import RangeRateBuilder  # noqa: E402
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402

sys.path.insert(0, '.')
from AbstractGroundMeasurementBuilderTest import AbstractGroundMeasurementBuilderTestBase  # noqa: E402

SIGMA = 0.01
BIAS_VAL = 0.002


class RangeRateBuilderTest(AbstractGroundMeasurementBuilderTestBase, unittest.TestCase):

    def get_builder(self, random, ground_station, satellite):
        covariance = MatrixUtils.createRealDiagonalMatrix([SIGMA * SIGMA])
        rrb = RangeRateBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            ground_station, True, SIGMA, 1.0, satellite
        )
        rrb.addModifier(Bias(
            ["bias"], [BIAS_VAL], [1.0],
            [float('-inf')], [float('inf')]
        ))
        return rrb

    def test_forward(self):
        self.doTest(0x02c925b8812d8992, 0.4, 0.9, 128, 2.4 * SIGMA)

    def test_backward(self):
        self.doTest(0x34ce85d26d51cd91, -0.2, -0.6, 100, 3.3 * SIGMA)


if __name__ == '__main__':
    unittest.main()
