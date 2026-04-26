"""Python translation of org.orekit.utils.PVCoordinatesTest by Codex."""

import math
import unittest

from jpype import JImplements, JLong, JOverride

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import DSFactory, FiniteDifferencesDifferentiator  # noqa: E402
from org.hipparchus.analysis.interpolation import HermiteInterpolator  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.random import Well19937a  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402


def _java_long(value):
    return JLong(value - (1 << 64) if value >= (1 << 63) else value)


@JImplements("org.hipparchus.analysis.UnivariateFunction")
class _UnivariateFunction:
    def __init__(self, func):
        self._func = func

    @JOverride
    def value(self, t):
        return float(self._func(t))


class PVCoordinatesTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_default_constructor(self):
        self.assertEqual(
            "{P(0.0, 0.0, 0.0), V(0.0, 0.0, 0.0), A(0.0, 0.0, 0.0)}",
            PVCoordinates().toString(),
        )

    def test_linear_constructors(self):
        pv1 = PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10))
        pv2 = PVCoordinates(Vector3D(2, 0.2, 20), Vector3D(-2, -0.2, -20))
        pv3 = PVCoordinates(Vector3D(3, 0.3, 30), Vector3D(-3, -0.3, -30))
        pv4 = PVCoordinates(Vector3D(4, 0.4, 40), Vector3D(-4, -0.4, -40))
        self._check_pv(pv4, PVCoordinates(4, pv1), 1.0e-15)
        self._check_pv(pv2, PVCoordinates(pv1, pv3), 1.0e-15)
        self._check_pv(pv3, PVCoordinates(1, pv1, 1, pv2), 1.0e-15)
        self._check_pv(PVCoordinates(2, pv4), PVCoordinates(3, pv1, 1, pv2, 1, pv3), 1.0e-15)
        self._check_pv(PVCoordinates(3, pv3), PVCoordinates(3, pv1, 1, pv2, 1, pv4), 1.0e-15)
        self._check_pv(PVCoordinates(5, pv4), PVCoordinates(4, pv1, 3, pv2, 2, pv3, 1, pv4), 1.0e-15)

    def test_to_derivative_structure_vector_neg(self):
        with self.assertRaises(OrekitException) as ctx:
            PVCoordinates.ZERO.toDerivativeStructureVector(-1)
        self.assertEqual(OrekitMessages.OUT_OF_RANGE_DERIVATION_ORDER, ctx.exception.getSpecifier())
        self.assertEqual(-1, ctx.exception.getParts()[0])

    def test_to_derivative_structure_vector3(self):
        with self.assertRaises(OrekitException) as ctx:
            PVCoordinates.ZERO.toDerivativeStructureVector(3)
        self.assertEqual(OrekitMessages.OUT_OF_RANGE_DERIVATION_ORDER, ctx.exception.getSpecifier())
        self.assertEqual(3, ctx.exception.getParts()[0])

    def test_to_derivative_structure_vector0(self):
        fv = self._sample_pv().toDerivativeStructureVector(0)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(0, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self._check_pv(PVCoordinates(Vector3D(1, 0.1, 10), Vector3D.ZERO, Vector3D.ZERO), PVCoordinates(fv), 1.0e-15)

    def test_to_derivative_structure_vector1(self):
        fv = self._sample_pv().toDerivativeStructureVector(1)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(1, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getPartialDerivative(1), delta=1.0e-15)
        self._check_pv(PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D.ZERO), PVCoordinates(fv), 1.0e-15)

    def test_univariate_derivative1_vector(self):
        fv = self._sample_pv().toUnivariateDerivative1Vector()
        self.assertEqual(1, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getDerivative(1), delta=1.0e-15)
        pv = PVCoordinates(fv)
        self._assert_components(pv, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), None)

    def test_to_derivative_structure_vector2(self):
        fv = self._sample_pv().toDerivativeStructureVector(2)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(2, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(10.0, fv.getX().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-1.0, fv.getY().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-100.0, fv.getZ().getPartialDerivative(2), delta=1.0e-15)
        self._check_pv(self._sample_pv(), PVCoordinates(fv), 1.0e-15)
        self._check_taylor_vector(fv)
        self._assert_components(PVCoordinates(fv), Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100))

    def test_univariate_derivative2_vector(self):
        fv = self._sample_pv().toUnivariateDerivative2Vector()
        self.assertEqual(2, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(10.0, fv.getX().getDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-1.0, fv.getY().getDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-100.0, fv.getZ().getDerivative(2), delta=1.0e-15)
        self._check_taylor_vector(fv)
        self._assert_components(PVCoordinates(fv), Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100))

    def test_to_derivative_structure_pv_neg(self):
        with self.assertRaises(OrekitException) as ctx:
            PVCoordinates.ZERO.toDerivativeStructurePV(-1)
        self.assertEqual(OrekitMessages.OUT_OF_RANGE_DERIVATION_ORDER, ctx.exception.getSpecifier())
        self.assertEqual(-1, ctx.exception.getParts()[0])

    def test_to_derivative_structure_pv3(self):
        with self.assertRaises(OrekitException) as ctx:
            PVCoordinates.ZERO.toDerivativeStructurePV(3)
        self.assertEqual(OrekitMessages.OUT_OF_RANGE_DERIVATION_ORDER, ctx.exception.getSpecifier())
        self.assertEqual(3, ctx.exception.getParts()[0])

    def test_to_derivative_structure_pv0(self):
        fv = self._sample_pv().toDerivativeStructurePV(0)
        self.assertEqual(1, fv.getPosition().getX().getFreeParameters())
        self.assertEqual(0, fv.getPosition().getX().getOrder())
        self._assert_field_pv_reals(fv)

    def test_to_derivative_structure_pv1(self):
        fv = self._sample_pv().toDerivativeStructurePV(1)
        self.assertEqual(1, fv.getPosition().getX().getFreeParameters())
        self.assertEqual(1, fv.getPosition().getX().getOrder())
        self._assert_field_pv_reals(fv)
        self._assert_field_pv_first_derivatives(fv, "getPartialDerivative")

    def test_to_univariate_derivative1_pv(self):
        fv = self._sample_pv().toUnivariateDerivative1PV()
        self.assertEqual(1, fv.getPosition().getX().getOrder())
        self._assert_field_pv_reals(fv)
        self._assert_field_pv_first_derivatives(fv, "getDerivative")

    def test_to_derivative_structure_pv2(self):
        fv = self._sample_pv().toDerivativeStructurePV(2)
        self.assertEqual(1, fv.getPosition().getX().getFreeParameters())
        self.assertEqual(2, fv.getPosition().getX().getOrder())
        self._assert_field_pv_reals(fv)
        self._assert_field_pv_second_derivatives(fv, "getPartialDerivative")
        self._check_taylor_pv(fv)

    def test_to_univariate_derivative2_pv(self):
        fv = self._sample_pv().toUnivariateDerivative2PV()
        self.assertEqual(2, fv.getPosition().getX().getOrder())
        self._assert_field_pv_reals(fv)
        self._assert_field_pv_second_derivatives(fv, "getDerivative")
        self._check_taylor_pv(fv)

    def test_jerk_is_velocity_second_derivative(self):
        orbit = self._sample_orbit()
        fv = orbit.getPVCoordinates().toDerivativeStructurePV(2)
        numerical_jerk = self._differentiate(orbit, lambda o: o.getPVCoordinates().getAcceleration())
        self.assertAlmostEqual(numerical_jerk.getX(), fv.getVelocity().getX().getPartialDerivative(2), delta=3.0e-13)
        self.assertAlmostEqual(numerical_jerk.getY(), fv.getVelocity().getY().getPartialDerivative(2), delta=3.0e-13)
        self.assertAlmostEqual(numerical_jerk.getZ(), fv.getVelocity().getZ().getPartialDerivative(2), delta=3.0e-13)

    def test_jerk_is_acceleration_derivative(self):
        orbit = self._sample_orbit()
        fv1 = orbit.getPVCoordinates().toDerivativeStructurePV(1)
        numerical_jerk = self._differentiate(orbit, lambda o: o.getPVCoordinates().getAcceleration())
        self.assertAlmostEqual(numerical_jerk.getX(), fv1.getAcceleration().getX().getPartialDerivative(1), delta=3.0e-13)
        self.assertAlmostEqual(numerical_jerk.getY(), fv1.getAcceleration().getY().getPartialDerivative(1), delta=3.0e-13)
        self.assertAlmostEqual(numerical_jerk.getZ(), fv1.getAcceleration().getZ().getPartialDerivative(1), delta=3.0e-13)
        fv2 = orbit.getPVCoordinates().toDerivativeStructurePV(2)
        self.assertAlmostEqual(numerical_jerk.getX(), fv2.getAcceleration().getX().getPartialDerivative(1), delta=3.0e-13)
        self.assertAlmostEqual(numerical_jerk.getY(), fv2.getAcceleration().getY().getPartialDerivative(1), delta=3.0e-13)
        self.assertAlmostEqual(numerical_jerk.getZ(), fv2.getAcceleration().getZ().getPartialDerivative(1), delta=3.0e-13)

    def test_jounce_is_acceleration_second_derivative(self):
        orbit = self._sample_orbit()
        fv = orbit.getPVCoordinates().toDerivativeStructurePV(2)

        def acceleration_derivative(o):
            acceleration = o.getPVCoordinates().toDerivativeStructurePV(1).getAcceleration()
            return Vector3D(
                acceleration.getX().getPartialDerivative(1),
                acceleration.getY().getPartialDerivative(1),
                acceleration.getZ().getPartialDerivative(1),
            )

        numerical_jounce = self._differentiate(orbit, acceleration_derivative)
        self.assertAlmostEqual(numerical_jounce.getX(), fv.getAcceleration().getX().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(numerical_jounce.getY(), fv.getAcceleration().getY().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(numerical_jounce.getZ(), fv.getAcceleration().getZ().getPartialDerivative(2), delta=1.0e-15)

    def test_momentum_derivative(self):
        pva = PVCoordinates(Vector3D(-4947831.0, -3765382.0, -3708221.0), Vector3D(-2079.0, 5291.0, -7842.0))
        p = pva.getPosition()
        v = pva.getVelocity()
        a = pva.getAcceleration()
        r2 = p.getNormSq()
        r = math.sqrt(r2)
        keplerian_jerk = Vector3D(-3 * Vector3D.dotProduct(p, v) / r2, a, -a.getNorm() / r, v)
        velocity = PVCoordinates(v, a, keplerian_jerk)
        momentum_ref = pva.getMomentum()
        momentum_dot_ref = PVCoordinates.crossProduct(pva, velocity).getVelocity()
        momentum_dot = pva.toDerivativeStructurePV(1).getMomentum()
        self.assertAlmostEqual(momentum_ref.getX(), momentum_dot.getX().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(momentum_ref.getY(), momentum_dot.getY().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(momentum_ref.getZ(), momentum_dot.getZ().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(momentum_dot_ref.getX(), momentum_dot.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(momentum_dot_ref.getY(), momentum_dot.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(momentum_dot_ref.getZ(), momentum_dot.getZ().getPartialDerivative(1), delta=1.0e-15)

    def test_shift(self):
        p1 = Vector3D(1, 0.1, 10)
        p2 = Vector3D(2, 0.2, 20)
        v = Vector3D(-1, -0.1, -10)
        self._check_pv(PVCoordinates(p2, v), PVCoordinates(p1, v).shiftedBy(-1.0), 1.0e-15)
        self.assertAlmostEqual(0.0, PVCoordinates.estimateVelocity(p1, p2, -1.0).subtract(v).getNorm(), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(p2, PVCoordinates(p1, v).positionShiftedBy(-1.0)), delta=1.0e-15)

    def test_to_string(self):
        pv = PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10))
        self.assertEqual("{P(1.0, 0.1, 10.0), V(-1.0, -0.1, -10.0), A(0.0, 0.0, 0.0)}", pv.toString())

    def test_get_momentum(self):
        p = Vector3D(1, -2, 3)
        v = Vector3D(-9, 8, -7)
        self.assertEqual(p.crossProduct(v), PVCoordinates(p, v).getMomentum())
        self.assertEqual(Vector3D.ZERO, PVCoordinates(Vector3D.PLUS_I, Vector3D.MINUS_I).getMomentum())
        self.assertEqual(Vector3D.PLUS_K, PVCoordinates(Vector3D.PLUS_I, Vector3D.PLUS_J).getMomentum())

    def test_get_angular_velocity(self):
        p = Vector3D(1, -2, 3)
        v = Vector3D(-9, 8, -7)
        self.assertEqual(p.crossProduct(v).scalarMultiply(1.0 / p.getNormSq()), PVCoordinates(p, v).getAngularVelocity())
        self.assertEqual(Vector3D.ZERO, PVCoordinates(Vector3D.PLUS_I, Vector3D.MINUS_I).getAngularVelocity())
        self.assertEqual(Vector3D.PLUS_K.scalarMultiply(0.5), PVCoordinates(Vector3D(2, 0, 0), Vector3D.PLUS_J).getAngularVelocity())

    def test_normalize(self):
        factory = DSFactory(1, 2)
        generator = Well19937a(_java_long(0xB2011FFD25412067))
        differentiator = FiniteDifferencesDifferentiator(5, 1.0e-3)
        for _ in range(200):
            pv = self._random_pv_coordinates(generator, 1.0e6, 1.0e3, 1.0)
            variable = factory.variable(0, 0.0)
            x = differentiator.differentiate(_UnivariateFunction(lambda t, pv=pv: pv.shiftedBy(t).getPosition().normalize().getX())).value(variable)
            y = differentiator.differentiate(_UnivariateFunction(lambda t, pv=pv: pv.shiftedBy(t).getPosition().normalize().getY())).value(variable)
            z = differentiator.differentiate(_UnivariateFunction(lambda t, pv=pv: pv.shiftedBy(t).getPosition().normalize().getZ())).value(variable)
            normalized = pv.normalize()
            self.assertAlmostEqual(x.getValue(), normalized.getPosition().getX(), delta=1.0e-16)
            self.assertAlmostEqual(y.getValue(), normalized.getPosition().getY(), delta=1.0e-16)
            self.assertAlmostEqual(z.getValue(), normalized.getPosition().getZ(), delta=1.0e-16)
            self.assertAlmostEqual(x.getPartialDerivative(1), normalized.getVelocity().getX(), delta=3.0e-13)
            self.assertAlmostEqual(y.getPartialDerivative(1), normalized.getVelocity().getY(), delta=3.0e-13)
            self.assertAlmostEqual(z.getPartialDerivative(1), normalized.getVelocity().getZ(), delta=3.0e-13)
            self.assertAlmostEqual(x.getPartialDerivative(2), normalized.getAcceleration().getX(), delta=6.0e-10)
            self.assertAlmostEqual(y.getPartialDerivative(2), normalized.getAcceleration().getY(), delta=6.0e-10)
            self.assertAlmostEqual(z.getPartialDerivative(2), normalized.getAcceleration().getZ(), delta=6.0e-10)

    def test_cross_product(self):
        factory = DSFactory(1, 2)
        generator = Well19937a(_java_long(0x85C592B3BE733D23))
        differentiator = FiniteDifferencesDifferentiator(5, 1.0e-3)
        for _ in range(200):
            pv1 = self._random_pv_coordinates(generator, 1.0, 1.0, 1.0)
            pv2 = self._random_pv_coordinates(generator, 1.0, 1.0, 1.0)
            variable = factory.variable(0, 0.0)
            x = differentiator.differentiate(_UnivariateFunction(lambda t, pv1=pv1, pv2=pv2: Vector3D.crossProduct(pv1.shiftedBy(t).getPosition(), pv2.shiftedBy(t).getPosition()).getX())).value(variable)
            y = differentiator.differentiate(_UnivariateFunction(lambda t, pv1=pv1, pv2=pv2: Vector3D.crossProduct(pv1.shiftedBy(t).getPosition(), pv2.shiftedBy(t).getPosition()).getY())).value(variable)
            z = differentiator.differentiate(_UnivariateFunction(lambda t, pv1=pv1, pv2=pv2: Vector3D.crossProduct(pv1.shiftedBy(t).getPosition(), pv2.shiftedBy(t).getPosition()).getZ())).value(variable)
            product = PVCoordinates.crossProduct(pv1, pv2)
            self.assertAlmostEqual(x.getValue(), product.getPosition().getX(), delta=1.0e-16)
            self.assertAlmostEqual(y.getValue(), product.getPosition().getY(), delta=1.0e-16)
            self.assertAlmostEqual(z.getValue(), product.getPosition().getZ(), delta=1.0e-16)
            self.assertAlmostEqual(x.getPartialDerivative(1), product.getVelocity().getX(), delta=9.0e-10)
            self.assertAlmostEqual(y.getPartialDerivative(1), product.getVelocity().getY(), delta=9.0e-10)
            self.assertAlmostEqual(z.getPartialDerivative(1), product.getVelocity().getZ(), delta=9.0e-10)
            self.assertAlmostEqual(x.getPartialDerivative(2), product.getAcceleration().getX(), delta=3.0e-9)
            self.assertAlmostEqual(y.getPartialDerivative(2), product.getAcceleration().getY(), delta=3.0e-9)
            self.assertAlmostEqual(z.getPartialDerivative(2), product.getAcceleration().getZ(), delta=3.0e-9)

    def _sample_pv(self):
        return PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100))

    def _sample_orbit(self):
        return CartesianOrbit(
            PVCoordinates(Vector3D(-4947831.0, -3765382.0, -3708221.0), Vector3D(-2079.0, 5291.0, -7842.0)),
            FramesFactory.getEME2000(),
            AbsoluteDate.J2000_EPOCH,
            Constants.EIGEN5C_EARTH_MU,
        )

    def _check_taylor_vector(self, fv):
        dt = 0.0
        while dt < 10:
            p = self._sample_pv().shiftedBy(dt).getPosition()
            self.assertAlmostEqual(p.getX(), fv.getX().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(p.getY(), fv.getY().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(p.getZ(), fv.getZ().taylor(dt), delta=1.0e-14)
            dt += 0.125

    def _check_taylor_pv(self, fv):
        dt = 0.0
        while dt < 10:
            p = self._sample_pv().shiftedBy(dt).getPosition()
            self.assertAlmostEqual(p.getX(), fv.getPosition().getX().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(p.getY(), fv.getPosition().getY().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(p.getZ(), fv.getPosition().getZ().taylor(dt), delta=1.0e-14)
            dt += 0.125

    def _assert_components(self, pv, p, v, a):
        self.assertAlmostEqual(p.getX(), pv.getPosition().getX(), delta=1.0e-10)
        self.assertAlmostEqual(p.getY(), pv.getPosition().getY(), delta=1.0e-10)
        self.assertAlmostEqual(p.getZ(), pv.getPosition().getZ(), delta=1.0e-10)
        self.assertAlmostEqual(v.getX(), pv.getVelocity().getX(), delta=1.0e-15)
        self.assertAlmostEqual(v.getY(), pv.getVelocity().getY(), delta=1.0e-15)
        self.assertAlmostEqual(v.getZ(), pv.getVelocity().getZ(), delta=1.0e-15)
        if a is not None:
            self.assertAlmostEqual(a.getX(), pv.getAcceleration().getX(), delta=1.0e-15)
            self.assertAlmostEqual(a.getY(), pv.getAcceleration().getY(), delta=1.0e-15)
            self.assertAlmostEqual(a.getZ(), pv.getAcceleration().getZ(), delta=1.0e-15)

    def _assert_field_pv_reals(self, fv):
        self.assertAlmostEqual(1.0, fv.getPosition().getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getPosition().getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getPosition().getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getVelocity().getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-0.1, fv.getVelocity().getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-10.0, fv.getVelocity().getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getAcceleration().getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getAcceleration().getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-100.0, fv.getAcceleration().getZ().getReal(), delta=1.0e-10)

    def _assert_field_pv_first_derivatives(self, fv, method):
        derivative = lambda x, order: getattr(x, method)(order)
        self.assertAlmostEqual(fv.getVelocity().getX().getReal(), derivative(fv.getPosition().getX(), 1), delta=1.0e-10)
        self.assertAlmostEqual(fv.getVelocity().getY().getReal(), derivative(fv.getPosition().getY(), 1), delta=1.0e-10)
        self.assertAlmostEqual(fv.getVelocity().getZ().getReal(), derivative(fv.getPosition().getZ(), 1), delta=1.0e-10)
        self.assertAlmostEqual(fv.getAcceleration().getX().getReal(), derivative(fv.getVelocity().getX(), 1), delta=1.0e-10)
        self.assertAlmostEqual(fv.getAcceleration().getY().getReal(), derivative(fv.getVelocity().getY(), 1), delta=1.0e-10)
        self.assertAlmostEqual(fv.getAcceleration().getZ().getReal(), derivative(fv.getVelocity().getZ(), 1), delta=1.0e-10)

    def _assert_field_pv_second_derivatives(self, fv, method):
        derivative = lambda x, order: getattr(x, method)(order)
        self._assert_field_pv_first_derivatives(fv, method)
        self.assertAlmostEqual(fv.getAcceleration().getX().getReal(), derivative(fv.getPosition().getX(), 2), delta=1.0e-10)
        self.assertAlmostEqual(fv.getAcceleration().getY().getReal(), derivative(fv.getPosition().getY(), 2), delta=1.0e-10)
        self.assertAlmostEqual(fv.getAcceleration().getZ().getReal(), derivative(fv.getPosition().getZ(), 2), delta=1.0e-10)
        self.assertAlmostEqual(derivative(fv.getAcceleration().getX(), 1), derivative(fv.getVelocity().getX(), 2), delta=1.0e-10)
        self.assertAlmostEqual(derivative(fv.getAcceleration().getY(), 1), derivative(fv.getVelocity().getY(), 2), delta=1.0e-10)
        self.assertAlmostEqual(derivative(fv.getAcceleration().getZ(), 1), derivative(fv.getVelocity().getZ(), 2), delta=1.0e-10)

    def _random_vector(self, random, norm):
        n = random.nextDouble() * norm
        return Vector3D(n, Vector3D(random.nextDouble(), random.nextDouble(), random.nextDouble()).normalize())

    def _random_pv_coordinates(self, random, norm0, norm1, norm2):
        return PVCoordinates(
            self._random_vector(random, norm0),
            self._random_vector(random, norm1),
            self._random_vector(random, norm2),
        )

    def _differentiate(self, orbit, picker):
        interpolator = HermiteInterpolator()
        step = 0.01
        for i in range(-4, 4):
            dt = i * step
            interpolator.addSamplePoint(dt, picker(orbit.shiftedBy(dt)).toArray())
        return Vector3D(interpolator.derivatives(0.0, 1)[1])

    def _check_pv(self, expected, actual, epsilon):
        self.assertAlmostEqual(expected.getPosition().getX(), actual.getPosition().getX(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getY(), actual.getPosition().getY(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getZ(), actual.getPosition().getZ(), delta=epsilon)
        self.assertAlmostEqual(expected.getVelocity().getX(), actual.getVelocity().getX(), delta=epsilon)
        self.assertAlmostEqual(expected.getVelocity().getY(), actual.getVelocity().getY(), delta=epsilon)
        self.assertAlmostEqual(expected.getVelocity().getZ(), actual.getVelocity().getZ(), delta=epsilon)


if __name__ == "__main__":
    unittest.main()
