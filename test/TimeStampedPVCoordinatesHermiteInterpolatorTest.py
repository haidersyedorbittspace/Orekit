"""Python translation of org.orekit.utils.TimeStampedPVCoordinatesHermiteInterpolatorTest by Codex."""

import random
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from jpype import JArray, JDouble  # noqa: E402
from org.hipparchus.analysis.polynomials import PolynomialFunction  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.time import AbsoluteDate, AbstractTimeInterpolator  # noqa: E402
from org.orekit.utils import (  # noqa: E402
    CartesianDerivativesFilter,
    TimeStampedPVCoordinates,
    TimeStampedPVCoordinatesHermiteInterpolator,
)


def _random_polynomial(degree, rng):
    coeff = [0.0] * (degree + 1)
    for j in range(degree):
        coeff[j] = rng.random()
    return PolynomialFunction(JArray(JDouble)(coeff))


class TimeStampedPVCoordinatesHermiteInterpolatorTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_interpolate_polynomial_pva(self):
        rng = random.Random(0xfe3945fcb8bf47ce)
        t0 = AbsoluteDate.J2000_EPOCH
        for _ in range(20):
            px = _random_polynomial(5, rng)
            py = _random_polynomial(5, rng)
            pz = _random_polynomial(5, rng)
            px_dot = px.polynomialDerivative()
            py_dot = py.polynomialDerivative()
            pz_dot = pz.polynomialDerivative()
            px_dot_dot = px_dot.polynomialDerivative()
            py_dot_dot = py_dot.polynomialDerivative()
            pz_dot_dot = pz_dot.polynomialDerivative()

            sample = []
            for dt in [0.0, 0.5, 1.0]:
                position = Vector3D(px.value(dt), py.value(dt), pz.value(dt))
                velocity = Vector3D(px_dot.value(dt), py_dot.value(dt), pz_dot.value(dt))
                acceleration = Vector3D(px_dot_dot.value(dt), py_dot_dot.value(dt), pz_dot_dot.value(dt))
                sample.append(TimeStampedPVCoordinates(t0.shiftedBy(dt), position, velocity, acceleration))

            interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_PVA)
            dt = 0.0
            while dt < 1.0:
                interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
                p = interpolated.getPosition()
                v = interpolated.getVelocity()
                a = interpolated.getAcceleration()
                self.assertAlmostEqual(px.value(dt), p.getX(), delta=6.0e-16 * p.getNorm())
                self.assertAlmostEqual(py.value(dt), p.getY(), delta=6.0e-16 * p.getNorm())
                self.assertAlmostEqual(pz.value(dt), p.getZ(), delta=6.0e-16 * p.getNorm())
                self.assertAlmostEqual(px_dot.value(dt), v.getX(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(py_dot.value(dt), v.getY(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(pz_dot.value(dt), v.getZ(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(px_dot_dot.value(dt), a.getX(), delta=9.0e-15 * a.getNorm())
                self.assertAlmostEqual(py_dot_dot.value(dt), a.getY(), delta=9.0e-15 * a.getNorm())
                self.assertAlmostEqual(pz_dot_dot.value(dt), a.getZ(), delta=9.0e-15 * a.getNorm())
                dt += 0.01

    def test_interpolate_polynomial_pv(self):
        rng = random.Random(0xae7771c9933407bd)
        t0 = AbsoluteDate.J2000_EPOCH
        for _ in range(20):
            px = _random_polynomial(5, rng)
            py = _random_polynomial(5, rng)
            pz = _random_polynomial(5, rng)
            px_dot = px.polynomialDerivative()
            py_dot = py.polynomialDerivative()
            pz_dot = pz.polynomialDerivative()
            px_dot_dot = px_dot.polynomialDerivative()
            py_dot_dot = py_dot.polynomialDerivative()
            pz_dot_dot = pz_dot.polynomialDerivative()

            sample = []
            for dt in [0.0, 0.5, 1.0]:
                position = Vector3D(px.value(dt), py.value(dt), pz.value(dt))
                velocity = Vector3D(px_dot.value(dt), py_dot.value(dt), pz_dot.value(dt))
                sample.append(TimeStampedPVCoordinates(t0.shiftedBy(dt), position, velocity, Vector3D.ZERO))

            interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_PV)
            dt = 0.0
            while dt < 1.0:
                interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
                p = interpolated.getPosition()
                v = interpolated.getVelocity()
                a = interpolated.getAcceleration()
                self.assertAlmostEqual(px.value(dt), p.getX(), delta=5.0e-16 * p.getNorm())
                self.assertAlmostEqual(py.value(dt), p.getY(), delta=5.0e-16 * p.getNorm())
                self.assertAlmostEqual(pz.value(dt), p.getZ(), delta=5.0e-16 * p.getNorm())
                self.assertAlmostEqual(px_dot.value(dt), v.getX(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(py_dot.value(dt), v.getY(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(pz_dot.value(dt), v.getZ(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(px_dot_dot.value(dt), a.getX(), delta=1.2e-14 * a.getNorm())
                self.assertAlmostEqual(py_dot_dot.value(dt), a.getY(), delta=1.2e-14 * a.getNorm())
                self.assertAlmostEqual(pz_dot_dot.value(dt), a.getZ(), delta=1.2e-14 * a.getNorm())
                dt += 0.01

    def test_interpolate_polynomial_position_only(self):
        rng = random.Random(0x88740a12e4299003)
        t0 = AbsoluteDate.J2000_EPOCH
        for _ in range(20):
            px = _random_polynomial(5, rng)
            py = _random_polynomial(5, rng)
            pz = _random_polynomial(5, rng)
            px_dot = px.polynomialDerivative()
            py_dot = py.polynomialDerivative()
            pz_dot = pz.polynomialDerivative()
            px_dot_dot = px_dot.polynomialDerivative()
            py_dot_dot = py_dot.polynomialDerivative()
            pz_dot_dot = pz_dot.polynomialDerivative()

            sample = []
            for dt in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
                position = Vector3D(px.value(dt), py.value(dt), pz.value(dt))
                sample.append(TimeStampedPVCoordinates(t0.shiftedBy(dt), position, Vector3D.ZERO, Vector3D.ZERO))

            interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_P)
            dt = 0.0
            while dt < 1.0:
                interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
                p = interpolated.getPosition()
                v = interpolated.getVelocity()
                a = interpolated.getAcceleration()
                self.assertAlmostEqual(px.value(dt), p.getX(), delta=7.0e-16 * p.getNorm())
                self.assertAlmostEqual(py.value(dt), p.getY(), delta=7.0e-16 * p.getNorm())
                self.assertAlmostEqual(pz.value(dt), p.getZ(), delta=7.0e-16 * p.getNorm())
                self.assertAlmostEqual(px_dot.value(dt), v.getX(), delta=3.0e-14 * v.getNorm())
                self.assertAlmostEqual(py_dot.value(dt), v.getY(), delta=3.0e-14 * v.getNorm())
                self.assertAlmostEqual(pz_dot.value(dt), v.getZ(), delta=3.0e-14 * v.getNorm())
                self.assertAlmostEqual(px_dot_dot.value(dt), a.getX(), delta=2.0e-13 * a.getNorm())
                self.assertAlmostEqual(py_dot_dot.value(dt), a.getY(), delta=2.0e-13 * a.getNorm())
                self.assertAlmostEqual(pz_dot_dot.value(dt), a.getZ(), delta=2.0e-13 * a.getNorm())
                dt += 0.01

    def test_interpolate_non_polynomial(self):
        t0 = AbsoluteDate.J2000_EPOCH
        sample = []
        for dt in [0.0, 0.5, 1.0]:
            position = Vector3D(FastMath.cos(dt), FastMath.sin(dt), 0.0)
            velocity = Vector3D(-FastMath.sin(dt), FastMath.cos(dt), 0.0)
            acceleration = Vector3D(-FastMath.cos(dt), -FastMath.sin(dt), 0.0)
            sample.append(TimeStampedPVCoordinates(t0.shiftedBy(dt), position, velocity, acceleration))

        interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_PVA)
        dt = 0.0
        while dt < 1.0:
            interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
            p = interpolated.getPosition()
            v = interpolated.getVelocity()
            a = interpolated.getAcceleration()
            self.assertAlmostEqual(FastMath.cos(dt), p.getX(), delta=3.0e-10 * p.getNorm())
            self.assertAlmostEqual(FastMath.sin(dt), p.getY(), delta=3.0e-10 * p.getNorm())
            self.assertAlmostEqual(0.0, p.getZ(), delta=3.0e-10 * p.getNorm())
            self.assertAlmostEqual(-FastMath.sin(dt), v.getX(), delta=3.0e-9 * v.getNorm())
            self.assertAlmostEqual(FastMath.cos(dt), v.getY(), delta=3.0e-9 * v.getNorm())
            self.assertAlmostEqual(0.0, v.getZ(), delta=3.0e-9 * v.getNorm())
            self.assertAlmostEqual(-FastMath.cos(dt), a.getX(), delta=4.0e-8 * a.getNorm())
            self.assertAlmostEqual(-FastMath.sin(dt), a.getY(), delta=4.0e-8 * a.getNorm())
            self.assertAlmostEqual(0.0, a.getZ(), delta=4.0e-8 * a.getNorm())
            dt += 0.01

    def test_constructor(self):
        interpolator = TimeStampedPVCoordinatesHermiteInterpolator()
        self.assertEqual(AbstractTimeInterpolator.DEFAULT_INTERPOLATION_POINTS, interpolator.getNbInterpolationPoints())
        self.assertEqual(CartesianDerivativesFilter.USE_PVA, interpolator.getFilter())

    def test_default_constructor_and_getter(self):
        given_filter = CartesianDerivativesFilter.USE_PVA
        interpolator = TimeStampedPVCoordinatesHermiteInterpolator(2, given_filter)
        self.assertEqual(given_filter, interpolator.getFilter())


if __name__ == '__main__':
    unittest.main()
