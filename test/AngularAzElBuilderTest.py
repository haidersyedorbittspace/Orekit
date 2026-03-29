import sys
import math
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements.generation import AngularAzElBuilder  # noqa: E402
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402

sys.path.insert(0, '.')
from AbstractGroundMeasurementBuilderTest import AbstractGroundMeasurementBuilderTestBase  # noqa: E402

SIGMA = 1.0e-3
BIAS_VAL = 1.0e-4


class AngularAzElBuilderTest(AbstractGroundMeasurementBuilderTestBase, unittest.TestCase):

    def get_builder(self, random, ground_station, satellite):
        covariance = MatrixUtils.createRealDiagonalMatrix([SIGMA * SIGMA, SIGMA * SIGMA])
        ab = AngularAzElBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            ground_station, [SIGMA, SIGMA], [1.0, 1.0], satellite
        )
        ab.addModifier(Bias(
            ["aBias", "eBias"],
            [BIAS_VAL, BIAS_VAL],
            [1.0, 1.0],
            [-FastMath.PI, -0.5 * FastMath.PI],
            [FastMath.PI,  +0.5 * FastMath.PI]
        ))
        return ab

    def test_forward(self):
        self.doTest(0x527ebeb15d630624, 0.4, 0.9, 128, 2.9 * SIGMA)

    def test_backward(self):
        self.doTest(0x5300b1314adab8cb, -0.2, -0.6, 100, 2.6 * SIGMA)


if __name__ == '__main__':
    unittest.main()
