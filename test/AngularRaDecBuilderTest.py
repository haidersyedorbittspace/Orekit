import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import CorrelatedRandomVectorGenerator, GaussianRandomGenerator  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements.generation import AngularRaDecBuilder  # noqa: E402
from org.orekit.estimation.measurements.modifiers import Bias  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402

sys.path.insert(0, '.')
from AbstractGroundMeasurementBuilderTest import AbstractGroundMeasurementBuilderTestBase  # noqa: E402

SIGMA = 1.0e-3
BIAS_VAL = 1.0e-4


class AngularRaDecBuilderTest(AbstractGroundMeasurementBuilderTestBase, unittest.TestCase):

    def get_builder(self, random, ground_station, satellite):
        covariance = MatrixUtils.createRealDiagonalMatrix([SIGMA * SIGMA, SIGMA * SIGMA])
        ab = AngularRaDecBuilder(
            None if random is None else CorrelatedRandomVectorGenerator(covariance, 1.0e-10,
                                                                          GaussianRandomGenerator(random)),
            ground_station, FramesFactory.getEME2000(),
            [SIGMA, SIGMA], [1.0, 1.0], satellite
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
        self.doTest(0x5c845a8e6a11f7b3, 0.4, 0.9, 128, 3.1 * SIGMA)

    def test_backward(self):
        self.doTest(0x24f750901da8cd2c, -0.2, -0.6, 100, 2.7 * SIGMA)


if __name__ == '__main__':
    unittest.main()
