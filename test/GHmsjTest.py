# Python version translated from Java by Claude
# Original: org.orekit.propagation.semianalytical.dsst.utilities.GHmsjTest

import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.hipparchus.complex import Complex  # noqa: E402
from org.hipparchus.random import MersenneTwister  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.propagation.semianalytical.dsst.utilities import GHmsjPolynomials  # noqa: E402

EPS = 1e-10


def _sgn(i):
    return -1 if i < 0 else 1


def _get_gh_msj(k, h, a, b, m, s, j):
    kh = Complex(k, h * _sgn(s - j)).pow(abs(s - j))
    if abs(s) < m:
        ab = Complex(a, b).pow(m - s)
    else:
        ab = Complex(a, -b * _sgn(s - m)).pow(abs(s - m))
    khab = kh.multiply(ab)
    return [khab.getReal(), khab.getImaginary()]


def _get_dgh_dk(k, h, a, b, m, s, j):
    kh = Complex(k, h * _sgn(s - j)).pow(abs(s - j) - 1).multiply(abs(s - j))
    if abs(s) < m:
        ab = Complex(a, b).pow(m - s)
    else:
        ab = Complex(a, -b * _sgn(s - m)).pow(abs(s - m))
    khab = kh.multiply(ab)
    return [khab.getReal(), khab.getImaginary()]


def _get_dgh_dh(k, h, a, b, m, s, j):
    kh1 = Complex(k, h * _sgn(s - j)).pow(abs(s - j) - 1)
    kh2 = Complex(0.0, abs(s - j) * _sgn(s - j))
    kh = kh1.multiply(kh2)
    if abs(s) < m:
        ab = Complex(a, b).pow(m - s)
    else:
        ab = Complex(a, -b * _sgn(s - m)).pow(abs(s - m))
    khab = kh.multiply(ab)
    return [khab.getReal(), khab.getImaginary()]


def _get_dgh_da(k, h, a, b, m, s, j):
    kh = Complex(k, h * _sgn(s - j)).pow(abs(s - j))
    if abs(s) < m:
        ab = Complex(a, b).pow(m - s - 1).multiply(m - s)
    else:
        ab = Complex(a, -b * _sgn(s - m)).pow(abs(s - m) - 1).multiply(abs(s - m))
    khab = kh.multiply(ab)
    return [khab.getReal(), khab.getImaginary()]


def _get_dgh_db(k, h, a, b, m, s, j):
    kh = Complex(k, h * _sgn(s - j)).pow(abs(s - j))
    if abs(s) < m:
        ab1 = Complex(a, b).pow(m - s - 1)
        ab2 = Complex(0.0, m - s)
        ab = ab1.multiply(ab2)
    else:
        ab1 = Complex(a, -b * _sgn(s - m)).pow(abs(s - m) - 1)
        ab2 = Complex(0.0, abs(s - m) * _sgn(m - s))
        ab = ab1.multiply(ab2)
    khab = kh.multiply(ab)
    return [khab.getReal(), khab.getImaginary()]


class GHmsjTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_gh_msj(self):
        s_max = 30
        m_max = 20
        random = MersenneTwister(123456)
        for _ in range(10):
            k = random.nextDouble()
            h = random.nextDouble()
            a = random.nextDouble()
            b = random.nextDouble()
            g_msj = GHmsjPolynomials(k, h, a, b, 1)
            for s in range(-s_max, s_max + 1):
                for m in range(2, m_max + 1, 2):
                    j = m // 2
                    gh = _get_gh_msj(k, h, a, b, m, s, j)
                    self.assertAlmostEqual(gh[0], g_msj.getGmsj(m, s, j),
                                           delta=abs(EPS * gh[0]))
                    self.assertAlmostEqual(gh[1], g_msj.getHmsj(m, s, j),
                                           delta=abs(EPS * gh[1]))

    def test_dgh_dk(self):
        s_max = 30
        m_max = 20
        random = MersenneTwister(456789)
        for _ in range(10):
            k = random.nextDouble()
            h = random.nextDouble()
            a = random.nextDouble()
            b = random.nextDouble()
            g_msj = GHmsjPolynomials(k, h, a, b, 1)
            for s in range(-s_max, s_max + 1):
                for m in range(2, m_max + 1, 2):
                    j = m // 2
                    dgh = _get_dgh_dk(k, h, a, b, m, s, j)
                    self.assertAlmostEqual(dgh[0], g_msj.getdGmsdk(m, s, j),
                                           delta=abs(EPS * dgh[0]))
                    self.assertAlmostEqual(dgh[1], g_msj.getdHmsdk(m, s, j),
                                           delta=abs(EPS * dgh[1]))

    def test_dgh_dh(self):
        s_max = 30
        m_max = 20
        random = MersenneTwister(123789)
        for _ in range(10):
            k = random.nextDouble()
            h = random.nextDouble()
            a = random.nextDouble()
            b = random.nextDouble()
            g_msj = GHmsjPolynomials(k, h, a, b, 1)
            for s in range(-s_max, s_max + 1):
                for m in range(2, m_max + 1, 2):
                    j = m // 2
                    dgh = _get_dgh_dh(k, h, a, b, m, s, j)
                    self.assertAlmostEqual(dgh[0], g_msj.getdGmsdh(m, s, j),
                                           delta=abs(EPS * dgh[0]))
                    self.assertAlmostEqual(dgh[1], g_msj.getdHmsdh(m, s, j),
                                           delta=abs(EPS * dgh[1]))

    def test_dgh_d_alpha(self):
        s_max = 30
        m_max = 20
        random = MersenneTwister(123456789)
        for _ in range(10):
            k = random.nextDouble()
            h = random.nextDouble()
            a = random.nextDouble()
            b = random.nextDouble()
            g_msj = GHmsjPolynomials(k, h, a, b, 1)
            for s in range(-s_max, s_max + 1):
                for m in range(2, m_max + 1, 2):
                    j = m // 2
                    dgh = _get_dgh_da(k, h, a, b, m, s, j)
                    self.assertAlmostEqual(dgh[0], g_msj.getdGmsdAlpha(m, s, j),
                                           delta=abs(EPS * dgh[0]))
                    self.assertAlmostEqual(dgh[1], g_msj.getdHmsdAlpha(m, s, j),
                                           delta=abs(EPS * dgh[1]))

    def test_dgh_d_beta(self):
        s_max = 30
        m_max = 20
        random = MersenneTwister(987654321)
        for _ in range(10):
            k = random.nextDouble()
            h = random.nextDouble()
            a = random.nextDouble()
            b = random.nextDouble()
            g_msj = GHmsjPolynomials(k, h, a, b, 1)
            for s in range(-s_max, s_max + 1):
                for m in range(2, m_max + 1, 2):
                    j = m // 2
                    dgh = _get_dgh_db(k, h, a, b, m, s, j)
                    self.assertAlmostEqual(dgh[0], g_msj.getdGmsdBeta(m, s, j),
                                           delta=abs(EPS * dgh[0]))
                    self.assertAlmostEqual(dgh[1], g_msj.getdHmsdBeta(m, s, j),
                                           delta=abs(EPS * dgh[1]))


if __name__ == '__main__':
    unittest.main()
