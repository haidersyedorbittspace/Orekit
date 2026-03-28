# ProbabilityOfCollisionTest.py
# Python translation of org.orekit.ssa.metrics.ProbabilityOfCollisionTest
# Tests ProbabilityOfCollision constructor and accessors.

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.ssa.metrics import ProbabilityOfCollision  # noqa: E402
from org.orekit.ssa.collision.shorttermencounter.probability.twod import Laas2015  # noqa: E402


class ProbabilityOfCollisionTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testCreateExpectedProbabilityOfCollisionInstance(self):
        # GIVEN
        value = 0.1
        upper_limit = 0.2
        lower_limit = 0.05
        method = Laas2015()

        # WHEN
        poc = ProbabilityOfCollision(value, lower_limit, upper_limit,
                                     method.getName(),
                                     method.isAMaximumProbabilityOfCollisionMethod())

        # THEN
        self.assertAlmostEqual(0.1, float(poc.getValue()), delta=0.0)
        self.assertAlmostEqual(0.2, float(poc.getUpperLimit()), delta=0.0)
        self.assertAlmostEqual(0.05, float(poc.getLowerLimit()), delta=0.0)
        self.assertEqual(Laas2015().getName(), poc.getProbabilityOfCollisionMethodName())
        self.assertFalse(bool(poc.isMaxProbability()))

    def testCreateProbabilityOfCollisionWithDefaultUpperAndLowerLimit(self):
        # GIVEN
        value = 0.1
        method = Laas2015()

        # WHEN
        poc = ProbabilityOfCollision(value, method.getName())

        # THEN
        self.assertAlmostEqual(0.1, float(poc.getValue()), delta=0.0)
        self.assertAlmostEqual(0.0, float(poc.getUpperLimit()), delta=0.0)
        self.assertAlmostEqual(0.0, float(poc.getLowerLimit()), delta=0.0)
        self.assertEqual(Laas2015().getName(), poc.getProbabilityOfCollisionMethodName())


if __name__ == '__main__':
    unittest.main()
