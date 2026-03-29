import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements.generation import (  # noqa: E402
    AngularAzElBuilder, MultiplexedMeasurementBuilder, RangeBuilder,
)
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402
from java.util import Arrays  # noqa: E402

sys.path.insert(0, '.')
from AbstractGroundMeasurementBuilderTest import AbstractGroundMeasurementBuilderTestBase  # noqa: E402

RANGE_SIGMA = 10.0
RANGE_BIAS  = 3.0
AZEL_SIGMA  = 1.0e-3
AZEL_BIAS   = 1.0e-4


class MultiplexedMeasurementBuilderTest(AbstractGroundMeasurementBuilderTestBase, unittest.TestCase):

    def get_builder(self, random, ground_station, satellite):
        range_cov = MatrixUtils.createRealDiagonalMatrix([RANGE_SIGMA * RANGE_SIGMA])
        rb = RangeBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(range_cov, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            ground_station, True, RANGE_SIGMA, 1.0, satellite
        )

        azel_cov = MatrixUtils.createRealDiagonalMatrix([AZEL_SIGMA * AZEL_SIGMA, AZEL_SIGMA * AZEL_SIGMA])
        ab = AngularAzElBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(azel_cov, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            ground_station, [AZEL_SIGMA, AZEL_SIGMA], [1.0, 1.0], satellite
        )

        mb = MultiplexedMeasurementBuilder(Arrays.asList([rb, ab]))
        mb.addModifier(Bias(
            ["rBias", "aBias", "eBias"],
            [RANGE_BIAS, AZEL_BIAS, AZEL_BIAS],
            [1.0, 1.0, 1.0],
            [float('-inf'), -FastMath.PI, -0.5 * FastMath.PI],
            [float('inf'),  +FastMath.PI, +0.5 * FastMath.PI]
        ))
        return mb

    def test_forward(self):
        self.doTest(0xb715507647d63318, 0.4, 0.9, 128, 2.7 * RANGE_SIGMA)

    def test_backward(self):
        self.doTest(0xceac6c6c358e95d0, -0.2, -0.6, 100, 2.8 * RANGE_SIGMA)


if __name__ == '__main__':
    unittest.main()
