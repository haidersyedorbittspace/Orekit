# FieldProbabilityOfCollisionTest.py
# Python translation of org.orekit.ssa.metrics.FieldProbabilityOfCollisionTest
# Tests FieldProbabilityOfCollision constructor and accessors with Binary64.

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.util import Binary64  # noqa: E402
from org.orekit.ssa.metrics import FieldProbabilityOfCollision  # noqa: E402
from org.orekit.ssa.collision.shorttermencounter.probability.twod import Laas2015  # noqa: E402


class FieldProbabilityOfCollisionTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testCreateExpectedProbabilityOfCollisionInstance(self):
        # GIVEN
        value = Binary64(0.1)
        upper_limit = Binary64(0.2)
        lower_limit = Binary64(0.05)
        method = Laas2015()

        # WHEN
        poc = FieldProbabilityOfCollision(value, lower_limit, upper_limit,
                                          method.getName(),
                                          method.isAMaximumProbabilityOfCollisionMethod())

        # THEN
        self.assertAlmostEqual(0.1, float(poc.getValue().getReal()), delta=0.0)
        self.assertAlmostEqual(0.2, float(poc.getUpperLimit().getReal()), delta=0.0)
        self.assertAlmostEqual(0.05, float(poc.getLowerLimit().getReal()), delta=0.0)
        self.assertEqual(Laas2015().getName(), poc.getProbabilityOfCollisionMethodName())
        self.assertFalse(bool(poc.isMaxProbability()))

    def testCreateProbabilityOfCollisionWithDefaultUpperAndLowerLimit(self):
        # GIVEN
        value = Binary64(0.1)
        method = Laas2015()

        # WHEN
        poc = FieldProbabilityOfCollision(value, method.getName())

        # THEN
        self.assertAlmostEqual(0.1, float(poc.getValue().getReal()), delta=0.0)
        self.assertAlmostEqual(0.0, float(poc.getUpperLimit().getReal()), delta=0.0)
        self.assertAlmostEqual(0.0, float(poc.getLowerLimit().getReal()), delta=0.0)
        self.assertEqual(Laas2015().getName(), poc.getProbabilityOfCollisionMethodName())


if __name__ == '__main__':
    unittest.main()
