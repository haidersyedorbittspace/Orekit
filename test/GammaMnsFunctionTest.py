# Python version translated from Java by Claude
# Original: org.orekit.propagation.semianalytical.dsst.utilities.GammaMnsFunctionTest
# Note: reflection-based tests (testIndex, testPrecomputedRatios, testReallocate) are skipped
# as they test private Java implementation details not accessible from Python.

import math
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.hipparchus.util import CombinatoricsUtils, FastMath  # noqa: E402
from org.orekit.propagation.semianalytical.dsst.utilities import GammaMnsFunction  # noqa: E402


def _naive_ratio(m, n, s):
    return (CombinatoricsUtils.factorialDouble(n + m) * CombinatoricsUtils.factorialDouble(n - m) /
            (CombinatoricsUtils.factorialDouble(n + s) * CombinatoricsUtils.factorialDouble(n - s)))


def _naive_value(big_i, gamma, m, n, s):
    f = 1 + big_i * gamma
    if s <= -m:
        return FastMath.pow(-1, m - s) * FastMath.pow(2, s) * FastMath.pow(f, -big_i * m)
    elif s < m:
        return (FastMath.pow(-1, m - s) * FastMath.pow(2, -m) *
                _naive_ratio(m, n, s) * FastMath.pow(f, big_i * s))
    else:
        return FastMath.pow(2, -s) * FastMath.pow(f, big_i * m)


class GammaMnsFunctionTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.n_max = 12

    def test_value(self):
        for big_i in [-1, +1]:
            gamma = 0.0
            while gamma <= 1.0:
                gamma_mns = GammaMnsFunction(self.n_max, gamma, big_i)
                for n in range(self.n_max + 1):
                    for m in range(n + 1):
                        for s in range(-n, n + 1):
                            v = _naive_value(big_i, gamma, m, n, s)
                            g = gamma_mns.getValue(m, n, s)
                            if math.isinf(v):
                                self.assertTrue(math.isinf(g))
                                self.assertGreater(v * g, 0)
                            else:
                                self.assertAlmostEqual(v, g, delta=2.0e-14 * abs(v))
                gamma += 1.0 / 64.0


if __name__ == '__main__':
    unittest.main()
