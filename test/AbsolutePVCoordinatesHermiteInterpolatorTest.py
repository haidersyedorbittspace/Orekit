"""Python translation of org.orekit.utils.AbsolutePVCoordinatesHermiteInterpolatorTest by Codex."""

import math
import random
import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JDouble  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.polynomials import PolynomialFunction  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, AbstractTimeInterpolator  # noqa: E402
from org.orekit.utils import AbsolutePVCoordinates, AbsolutePVCoordinatesHermiteInterpolator, CartesianDerivativesFilter  # noqa: E402


def _random_polynomial(degree, rng):
    coeff = [0.0] * (degree + 1)
    for j in range(degree):
        coeff[j] = rng.random()
    return PolynomialFunction(JArray(JDouble)(coeff))


def _velocity_of(pv):
    return pv.getClass().getMethod("getVelocity").invoke(pv)


def _acceleration_of(pv):
    return pv.getClass().getMethod("getAcceleration").invoke(pv)


class AbsolutePVCoordinatesHermiteInterpolatorTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_interpolate_polynomial_pva(self):
        rng = random.Random(0xfe3945fcb8bf47ce)
        t0 = AbsoluteDate.J2000_EPOCH
        frame = FramesFactory.getEME2000()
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
                sample.append(
                    AbsolutePVCoordinates(
                        frame,
                        t0.shiftedBy(dt),
                        Vector3D(px.value(dt), py.value(dt), pz.value(dt)),
                        Vector3D(px_dot.value(dt), py_dot.value(dt), pz_dot.value(dt)),
                        Vector3D(px_dot_dot.value(dt), py_dot_dot.value(dt), pz_dot_dot.value(dt)),
                    )
                )

            interpolator = AbsolutePVCoordinatesHermiteInterpolator(len(sample), frame)
            dt = 0.0
            while dt < 1.0:
                interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
                interpolated_pv = interpolated.getPVCoordinates()
                p = interpolated.getPosition()
                v = _velocity_of(interpolated_pv)
                a = _acceleration_of(interpolated_pv)
                self.assertAlmostEqual(px.value(dt), p.getX(), delta=6.0e-16 * p.getNorm())
                self.assertAlmostEqual(py.value(dt), p.getY(), delta=6.0e-16 * p.getNorm())
                self.assertAlmostEqual(pz.value(dt), p.getZ(), delta=6.0e-16 * p.getNorm())
                self.assertAlmostEqual(px_dot.value(dt), v.getX(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(py_dot.value(dt), v.getY(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(pz_dot.value(dt), v.getZ(), delta=3.0e-15 * v.getNorm())
                self.assertAlmostEqual(px_dot_dot.value(dt), a.getX(), delta=1.0e-14 * a.getNorm())
                self.assertAlmostEqual(py_dot_dot.value(dt), a.getY(), delta=1.0e-14 * a.getNorm())
                self.assertAlmostEqual(pz_dot_dot.value(dt), a.getZ(), delta=1.0e-14 * a.getNorm())
                dt += 0.01

    def test_interpolate_polynomial_pv(self):
        rng = random.Random(0xae7771c9933407bd)
        t0 = AbsoluteDate.J2000_EPOCH
        frame = FramesFactory.getEME2000()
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
                sample.append(
                    AbsolutePVCoordinates(
                        frame,
                        t0.shiftedBy(dt),
                        Vector3D(px.value(dt), py.value(dt), pz.value(dt)),
                        Vector3D(px_dot.value(dt), py_dot.value(dt), pz_dot.value(dt)),
                        Vector3D.ZERO,
                    )
                )
            interpolator = AbsolutePVCoordinatesHermiteInterpolator(len(sample), frame, CartesianDerivativesFilter.USE_PV)
            dt = 0.0
            while dt < 1.0:
                interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
                interpolated_pv = interpolated.getPVCoordinates()
                p = interpolated.getPosition()
                v = _velocity_of(interpolated_pv)
                a = _acceleration_of(interpolated_pv)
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
        frame = FramesFactory.getEME2000()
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
                sample.append(
                    AbsolutePVCoordinates(frame, t0.shiftedBy(dt), Vector3D(px.value(dt), py.value(dt), pz.value(dt)), Vector3D.ZERO, Vector3D.ZERO)
                )
            interpolator = AbsolutePVCoordinatesHermiteInterpolator(len(sample), frame, CartesianDerivativesFilter.USE_P)
            dt = 0.0
            while dt < 1.0:
                interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
                interpolated_pv = interpolated.getPVCoordinates()
                p = interpolated.getPosition()
                v = _velocity_of(interpolated_pv)
                a = _acceleration_of(interpolated_pv)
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
        frame = FramesFactory.getEME2000()
        sample = []
        for dt in [0.0, 0.5, 1.0]:
            sample.append(
                AbsolutePVCoordinates(
                    frame,
                    t0.shiftedBy(dt),
                    Vector3D(math.cos(dt), math.sin(dt), 0.0),
                    Vector3D(-math.sin(dt), math.cos(dt), 0.0),
                    Vector3D(-math.cos(dt), -math.sin(dt), 0.0),
                )
            )
        interpolator = AbsolutePVCoordinatesHermiteInterpolator(len(sample), frame)
        dt = 0.0
        while dt < 1.0:
            interpolated = interpolator.interpolate(t0.shiftedBy(dt), sample)
            interpolated_pv = interpolated.getPVCoordinates()
            p = interpolated.getPosition()
            v = _velocity_of(interpolated_pv)
            a = _acceleration_of(interpolated_pv)
            self.assertAlmostEqual(math.cos(dt), p.getX(), delta=3.0e-10 * p.getNorm())
            self.assertAlmostEqual(math.sin(dt), p.getY(), delta=3.0e-10 * p.getNorm())
            self.assertAlmostEqual(0.0, p.getZ(), delta=3.0e-10 * p.getNorm())
            self.assertAlmostEqual(-math.sin(dt), v.getX(), delta=3.0e-9 * v.getNorm())
            self.assertAlmostEqual(math.cos(dt), v.getY(), delta=3.0e-9 * v.getNorm())
            self.assertAlmostEqual(0.0, v.getZ(), delta=3.0e-9 * v.getNorm())
            self.assertAlmostEqual(-math.cos(dt), a.getX(), delta=4.0e-8 * a.getNorm())
            self.assertAlmostEqual(-math.sin(dt), a.getY(), delta=4.0e-8 * a.getNorm())
            self.assertAlmostEqual(0.0, a.getZ(), delta=4.0e-8 * a.getNorm())
            dt += 0.01

    def test_default_constructor(self):
        frame = FramesFactory.getEME2000()
        interpolator = AbsolutePVCoordinatesHermiteInterpolator(frame)
        self.assertEqual(AbstractTimeInterpolator.DEFAULT_EXTRAPOLATION_THRESHOLD_SEC, interpolator.getExtrapolationThreshold())
        self.assertEqual(frame, interpolator.getOutputFrame())
        self.assertEqual(CartesianDerivativesFilter.USE_PVA, interpolator.getFilter())


if __name__ == '__main__':
    unittest.main()
