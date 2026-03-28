# Python version translated from Java by Claude
# Original: org.orekit.propagation.semianalytical.dsst.utilities.JacobiPolynomialsTest

import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from jpype import JLong  # noqa: E402
from org.hipparchus.analysis.differentiation import Gradient  # noqa: E402
from org.hipparchus.random import UniformRandomGenerator, Well1024a  # noqa: E402
from org.hipparchus.util import FastMath, Precision  # noqa: E402
from org.orekit.propagation.semianalytical.dsst.utilities import JacobiPolynomials  # noqa: E402

EPS_VALUE = 1.0e-20
EPS_DERIVATIVE = 1.09e-12  # Order 16 tesseral terms


class JacobiPolynomialsTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_value_and_derivative(self):
        """Test value and 1st-order derivative of Jacobi polynomials.

        Designed to reproduce the behavior of a 16th order tesseral gravity field.
        Values for the polynomials are uniformly drawn between [-1, 1] to reproduce a random cos.
        """
        max_m = 16
        max_ecc_pow = 4

        gen = UniformRandomGenerator(Well1024a(JLong(0x366a26b94e520f41)))
        sqrt3 = FastMath.sqrt(3.0)

        n_test = 0
        for m in range(1, max_m + 1):
            for s in range(max_ecc_pow + 1):
                n_min = max(max(2, m), abs(s))
                v = abs(m - s)
                w = abs(m + s)
                for n in range(n_min, max_m + 1):
                    l = min(n - m, n - abs(s))
                    x = gen.nextNormalizedDouble() / sqrt3
                    self._do_test_one_point(l, v, w, x)
                    n_test += 1

        self.assertEqual(668, n_test)

    def _do_test_one_point(self, l, v, w, x):
        test = JacobiPolynomials.getValueAndDerivative(l, v, w, x)
        ref = JacobiPolynomials.getValue(l, v, w, Gradient.variable(1, 0, x))

        ref_value = ref.getValue()
        test_value = float(test[0])

        ref_der = ref.getPartialDerivative(0)
        test_der = float(test[1])

        # Value: absolute difference should be essentially 0
        self.assertAlmostEqual(ref_value, test_value, delta=EPS_VALUE)

        # Derivative: relative if ref != 0, absolute otherwise
        if abs(ref_der) > Precision.SAFE_MIN:
            diff_der = abs((test_der - ref_der) / ref_der)
            self.assertAlmostEqual(0.0, diff_der, delta=EPS_DERIVATIVE)
        else:
            self.assertAlmostEqual(0.0, abs(test_der - ref_der), delta=EPS_VALUE)


if __name__ == '__main__':
    unittest.main()
