import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator  # noqa: E402
from org.orekit.estimation.measurements.generation import RangeBuilder  # noqa: E402
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

sys.path.insert(0, '.')
from AbstractGroundMeasurementBuilderTest import AbstractGroundMeasurementBuilderTestBase  # noqa: E402

SIGMA = 10.0
BIAS_VAL = 3.0


class RangeBuilderTest(AbstractGroundMeasurementBuilderTestBase, unittest.TestCase):

    def get_builder(self, random, ground_station, satellite):
        covariance = MatrixUtils.createRealDiagonalMatrix([SIGMA * SIGMA])
        rb = RangeBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                         GaussianRandomGenerator(random)),
            ground_station, True, SIGMA, 1.0, satellite
        )
        rb.addModifier(Bias(
            ["bias"], [BIAS_VAL], [1.0],
            [float('-inf')], [float('inf')]
        ))
        return rb

    def test_forward(self):
        self.doTest(0x01e226dd859c2c9d, 0.4, 0.9, 128, 2.7 * SIGMA)

    def test_backward(self):
        self.doTest(0xd4e49e3716605903, -0.2, -0.6, 100, 3.2 * SIGMA)


if __name__ == '__main__':
    unittest.main()
