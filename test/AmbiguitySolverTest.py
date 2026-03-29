import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.orekit.estimation.measurements.gnss import (  # noqa: E402
    AmbiguityCache, AmbiguitySolver, LambdaMethod, SimpleRatioAmbiguityAcceptance)
from org.orekit.gnss import PredefinedGnssSignal  # noqa: E402

import java.util.ArrayList as ArrayList  # noqa: E402


class AmbiguitySolverTest(unittest.TestCase):

    def test_joosten_tiberius_faq(self):
        # this test corresponds to the "LAMBDA: FAQs" paper by Peter Joosten and Christian Tiberius
        ambiguities_drivers = self._create_ambiguities(5.450, 3.100, 2.970)
        covariance = MatrixUtils.createRealMatrix([
            [6.290, 5.978, 0.544],
            [5.978, 6.292, 2.340],
            [0.544, 2.340, 6.288]
        ])

        # acceptance ratio not met
        result = AmbiguitySolver(ambiguities_drivers, LambdaMethod(),
                                 SimpleRatioAmbiguityAcceptance(0.5)) \
            .fixIntegerAmbiguities(0, ambiguities_drivers, covariance)
        self.assertTrue(result.isEmpty())

        fixed = AmbiguitySolver(ambiguities_drivers, LambdaMethod(),
                                SimpleRatioAmbiguityAcceptance(0.8)) \
            .fixIntegerAmbiguities(0, ambiguities_drivers, covariance)
        self.assertEqual(3, fixed.size())
        self.assertAlmostEqual(5, fixed.get(0).getValue(), delta=1.0e-15)
        self.assertAlmostEqual(3, fixed.get(1).getValue(), delta=1.0e-15)
        self.assertAlmostEqual(4, fixed.get(2).getValue(), delta=1.0e-15)

    def _create_ambiguities(self, *float_values):
        cache = AmbiguityCache()
        drivers = ArrayList()
        for i, val in enumerate(float_values):
            driver = cache.getAmbiguity("emitter-" + str(i), "receiver",
                                        PredefinedGnssSignal.E01.getWavelength())
            driver.setValue(val)
            driver.setSelected(True)
            drivers.add(driver)
        return drivers


if __name__ == '__main__':
    unittest.main()
