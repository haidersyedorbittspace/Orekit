# Python version translated from Java by Claude
# Original: org.orekit.propagation.semianalytical.dsst.utilities.CoefficientFactoryTest

import math
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.hipparchus.analysis.polynomials import PolynomialsUtils  # noqa: E402
from org.hipparchus.complex import Complex  # noqa: E402
from org.hipparchus.random import MersenneTwister  # noqa: E402
from org.hipparchus.util import CombinatoricsUtils, FastMath  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.propagation.semianalytical.dsst.utilities import CoefficientsFactory  # noqa: E402

NSKey = CoefficientsFactory.NSKey

EPS0 = 0.0
EPS10 = 1e-10
EPS12 = 1e-12

# Cache for Qns polynomial derivatives, keyed by (n, s)
_QNS_CACHE = {}


def _get_qns_polynomial_value(gamma, n, s):
    """Compute Qns via Legendre polynomial derivative evaluated at gamma."""
    key = (n, s)
    if key not in _QNS_CACHE:
        legendre = PolynomialsUtils.createLegendrePolynomial(n)
        deriv = legendre
        for _ in range(s):
            deriv = deriv.polynomialDerivative()
        _QNS_CACHE[key] = deriv
    return float(_QNS_CACHE[key].value(gamma))


def _get_gs_hs(k, h, a, b, s):
    """Directly compute Gs and Hs from equation 3.1-(4) using Complex arithmetic."""
    kh = Complex(k, h).pow(s)
    ab = Complex(a, -b).pow(s)
    result = kh.multiply(ab)
    return [result.getReal(), result.getImaginary()]


def _get_vmns2(m, n, s):
    """Direct computation of Vmns from equation 2.7.1-(6)."""
    if (n - s) % 2 != 0:
        return 0.0
    coef = 1 if (s > 0 or s % 2 == 0) else -1
    ss = abs(s)
    num = (FastMath.pow(-1, (n - ss) // 2) *
           CombinatoricsUtils.factorialDouble(n + ss) *
           CombinatoricsUtils.factorialDouble(n - ss))
    den = (FastMath.pow(2, n) *
           CombinatoricsUtils.factorialDouble(n - m) *
           CombinatoricsUtils.factorialDouble((n + ss) // 2) *
           CombinatoricsUtils.factorialDouble((n - ss) // 2))
    return coef * num / den


class CoefficientFactoryTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_vns(self):
        order = 100
        vns = CoefficientsFactory.computeVns(order)

        # Odd terms (n-s odd) are zero
        for i in range(order):
            for j in range(i + 1):
                if (i - j) % 2 != 0:
                    self.assertAlmostEqual(0.0, float(vns.get(NSKey(i, j))), delta=EPS0)

        # Check first coefficients
        self.assertAlmostEqual(1.0,       float(vns.get(NSKey(0, 0))), delta=EPS0)
        self.assertAlmostEqual(0.5,       float(vns.get(NSKey(1, 1))), delta=EPS0)
        self.assertAlmostEqual(-0.5,      float(vns.get(NSKey(2, 0))), delta=EPS0)
        self.assertAlmostEqual(1/8,       float(vns.get(NSKey(2, 2))), delta=EPS0)
        self.assertAlmostEqual(-1/8,      float(vns.get(NSKey(3, 1))), delta=EPS0)
        self.assertAlmostEqual(1/48,      float(vns.get(NSKey(3, 3))), delta=EPS0)
        self.assertAlmostEqual(3/8,       float(vns.get(NSKey(4, 0))), delta=EPS0)
        self.assertAlmostEqual(-1/48,     float(vns.get(NSKey(4, 2))), delta=EPS0)
        self.assertAlmostEqual(1/384,     float(vns.get(NSKey(4, 4))), delta=EPS0)
        self.assertAlmostEqual(1/16,      float(vns.get(NSKey(5, 1))), delta=EPS0)
        self.assertAlmostEqual(-1/384,    float(vns.get(NSKey(5, 3))), delta=EPS0)
        self.assertAlmostEqual(1/3840,    float(vns.get(NSKey(5, 5))), delta=EPS0)

        last = vns.lastKey()
        self.assertEqual(order - 1, last.getN())
        self.assertEqual(order - 1, last.getS())

    def test_vmns(self):
        self.assertAlmostEqual(_get_vmns2(0, 0, 0),   CoefficientsFactory.getVmns(0, 0, 0),   delta=EPS0)
        self.assertAlmostEqual(_get_vmns2(0, 1, 1),   CoefficientsFactory.getVmns(0, 1, 1),   delta=EPS0)
        self.assertAlmostEqual(_get_vmns2(0, 2, 2),   CoefficientsFactory.getVmns(0, 2, 2),   delta=EPS0)
        self.assertAlmostEqual(_get_vmns2(0, 3, 1),   CoefficientsFactory.getVmns(0, 3, 1),   delta=EPS0)
        self.assertAlmostEqual(_get_vmns2(0, 3, 3),   CoefficientsFactory.getVmns(0, 3, 3),   delta=EPS0)
        self.assertAlmostEqual(_get_vmns2(2, 2, 2),   CoefficientsFactory.getVmns(2, 2, 2),   delta=EPS0)

        vmnsp = _get_vmns2(12, 26, 20)
        self.assertAlmostEqual(vmnsp, CoefficientsFactory.getVmns(12, 26, 20),
                               delta=abs(EPS12 * vmnsp))

        vmnsm = _get_vmns2(12, 27, -21)
        self.assertAlmostEqual(vmnsm, CoefficientsFactory.getVmns(12, 27, -21),
                               delta=abs(EPS12 * vmnsm))

    def test_vmns_error(self):
        with self.assertRaises(Exception):  # OrekitException when m > n
            CoefficientsFactory.getVmns(3, 2, 1)

    def test_key(self):
        key21 = NSKey(2, 1)
        self.assertEqual(key21, key21)
        self.assertEqual(key21, NSKey(2, 1))
        self.assertNotEqual(key21, NSKey(2, 0))
        self.assertNotEqual(key21, NSKey(3, 1))
        self.assertEqual(-1719365209, key21.hashCode())
        self.assertEqual(-1719365465, NSKey(3, 1).hashCode())

    def test_qns(self):
        self.assertAlmostEqual(1.0, _get_qns_polynomial_value(0, 0, 0), delta=0.0)

        n_max = 10
        s_max = 10
        random = MersenneTwister(123456789)

        for _ in range(1000):
            gamma = random.nextDouble()
            qns = CoefficientsFactory.computeQns(gamma, n_max, s_max)
            for n in range(n_max + 1):
                s_dim = min(s_max + 2, n)
                for s in range(s_dim + 1):
                    qp = _get_qns_polynomial_value(gamma, n, s)
                    self.assertAlmostEqual(float(qns[n][s]), qp,
                                           delta=abs(EPS10 * float(qns[n][s])))

    def test_gs_hs(self):
        s = 50
        random = MersenneTwister(123456789)

        for _ in range(10):
            k = random.nextDouble()
            h = random.nextDouble()
            a = random.nextDouble()
            b = random.nextDouble()
            gh = CoefficientsFactory.computeGsHs(k, h, a, b, s)
            for j in range(1, s):
                gs_hs = _get_gs_hs(k, h, a, b, j)
                self.assertAlmostEqual(gs_hs[0], float(gh[0][j]),
                                       delta=abs(EPS12 * gs_hs[0]))
                self.assertAlmostEqual(gs_hs[1], float(gh[1][j]),
                                       delta=abs(EPS12 * gs_hs[1]))


if __name__ == '__main__':
    unittest.main()
