"""Python translation of org.orekit.utils.AngularCoordinatesTest."""

import math
import unittest

from jpype import JArray, JDouble, JImplements, JOverride
from jpype.types import JLong

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import UnivariateDerivative2  # noqa: E402
from org.hipparchus.exception import MathIllegalArgumentException  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import FieldRotation, Rotation, RotationConvention, Vector3D  # noqa: E402
from org.hipparchus.ode import ODEState  # noqa: E402
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator  # noqa: E402
from org.hipparchus.ode.sampling import StepNormalizer  # noqa: E402
from org.hipparchus.random import Well1024a  # noqa: E402
from org.hipparchus.util import Precision  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.utils import AngularCoordinates, PVCoordinates  # noqa: E402


def _jlong(value):
    if value >= 2**63:
        value -= 2**64
    return JLong(value)


@JImplements("org.hipparchus.ode.OrdinaryDifferentialEquation")
class _QuaternionODE:
    def __init__(self, angular_coordinates):
        self.ac = angular_coordinates

    @JOverride
    def getDimension(self):
        return 4

    @JOverride
    def init(self, t0, y0, finalTime):
        pass

    @JOverride
    def computeDerivatives(self, t, q):
        omega_x = self.ac.getRotationRate().getX() + t * self.ac.getRotationAcceleration().getX()
        omega_y = self.ac.getRotationRate().getY() + t * self.ac.getRotationAcceleration().getY()
        omega_z = self.ac.getRotationRate().getZ() + t * self.ac.getRotationAcceleration().getZ()
        return JArray(JDouble)([
            0.5 * (-q[1] * omega_x - q[2] * omega_y - q[3] * omega_z),
            0.5 * (q[0] * omega_x - q[3] * omega_y + q[2] * omega_z),
            0.5 * (q[3] * omega_x + q[0] * omega_y - q[1] * omega_z),
            0.5 * (-q[2] * omega_x + q[1] * omega_y + q[0] * omega_z),
        ])


@JImplements("org.hipparchus.ode.sampling.ODEFixedStepHandler")
class _AccelerationHandler:
    def __init__(self, test_case, quadratic):
        self.test_case = test_case
        self.quadratic = quadratic
        self.t = [None] * 9
        self.y = [None] * 9
        self.yd = [None] * 9

    @JOverride
    def init(self, initialState, finalTime):
        pass

    @JOverride
    def handleStep(self, state, isLast):
        self.t = self.t[1:] + [state.getTime()]
        self.y = self.y[1:] + [list(state.getPrimaryState())]
        self.yd = self.yd[1:] + [list(state.getPrimaryDerivative())]
        if self.y[0] is None:
            return

        dt = (self.t[8] - self.t[0]) / 8.0
        c = 1.0 / (840.0 * dt)
        ydd0 = [
            -3.0 * c * (self.yd[8][i] - self.yd[0][i])
            + 32.0 * c * (self.yd[7][i] - self.yd[1][i])
            - 168.0 * c * (self.yd[6][i] - self.yd[2][i])
            + 672.0 * c * (self.yd[5][i] - self.yd[3][i])
            for i in range(4)
        ]
        y0 = self.y[4]
        yd0 = self.yd[4]
        ac = AngularCoordinates(FieldRotation(
            UnivariateDerivative2(y0[0], yd0[0], ydd0[0]),
            UnivariateDerivative2(y0[1], yd0[1], ydd0[1]),
            UnivariateDerivative2(y0[2], yd0[2], ydd0[2]),
            UnivariateDerivative2(y0[3], yd0[3], ydd0[3]),
            False,
        ))
        self.test_case.assertAlmostEqual(
            0.0,
            Vector3D.distance(self.quadratic.getRotationAcceleration(), ac.getRotationAcceleration()),
            delta=4.0e-13,
        )


@JImplements("org.hipparchus.ode.sampling.ODEFixedStepHandler")
class _ShiftHandler:
    def __init__(self, test_case, quadratic, linear):
        self.test_case = test_case
        self.quadratic = quadratic
        self.linear = linear

    @JOverride
    def init(self, initialState, finalTime):
        pass

    @JOverride
    def handleStep(self, state, isLast):
        t = state.getTime()
        y = state.getPrimaryState()
        reference = Rotation(y[0], y[1], y[2], y[3], True)

        expected_cubic_error = 1.4544e-6 * t * t * t
        self.test_case.assertAlmostEqual(
            expected_cubic_error,
            Rotation.distance(reference, self.quadratic.shiftedBy(t).getRotation()),
            delta=0.0001 * expected_cubic_error,
        )
        self.test_case.assertAlmostEqual(
            expected_cubic_error,
            Rotation.distance(reference, self.quadratic.rotationShiftedBy(t)),
            delta=0.0001 * expected_cubic_error,
        )

        expected_quadratic_error = 5.0e-4 * t * t
        self.test_case.assertAlmostEqual(
            expected_quadratic_error,
            Rotation.distance(reference, self.linear.shiftedBy(t).getRotation()),
            delta=0.00001 * expected_quadratic_error,
        )
        self.test_case.assertAlmostEqual(
            expected_quadratic_error,
            Rotation.distance(reference, self.linear.rotationShiftedBy(t)),
            delta=0.00001 * expected_quadratic_error,
        )


class AngularCoordinatesTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_acceleration_modeling(self):
        rate = 2.0 * math.pi / (12.0 * 60.0)
        acc = 0.01
        dt = 1.0
        n = 2000
        quadratic = AngularCoordinates(Rotation.IDENTITY, Vector3D(rate, Vector3D.PLUS_K), Vector3D(acc, Vector3D.PLUS_J))

        integrator = DormandPrince853Integrator(1.0e-6, 1.0, 1.0e-12, 1.0e-12)
        integrator.addStepHandler(StepNormalizer(dt / n, _AccelerationHandler(self, quadratic)))
        y = JArray(JDouble)([
            quadratic.getRotation().getQ0(),
            quadratic.getRotation().getQ1(),
            quadratic.getRotation().getQ2(),
            quadratic.getRotation().getQ3(),
        ])
        integrator.integrate(_QuaternionODE(quadratic), ODEState(0.0, y), dt)

    def test_default_constructor(self):
        ac = AngularCoordinates()
        self.assertAlmostEqual(0.0, ac.getRotationAcceleration().getNorm(), delta=1.0e-15)
        self.assertAlmostEqual(0.0, ac.getRotationRate().getNorm(), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), Rotation.IDENTITY), delta=1.0e-10)

    def test_derivatives_structures_neg(self):
        with self.assertRaises(OrekitException) as cm:
            AngularCoordinates.IDENTITY.toDerivativeStructureRotation(-1)
        self.assertEqual(OrekitMessages.OUT_OF_RANGE_DERIVATION_ORDER, cm.exception.getSpecifier())
        self.assertEqual(-1, cm.exception.getParts()[0])

    def test_derivatives_structures3(self):
        with self.assertRaises(OrekitException) as cm:
            AngularCoordinates.IDENTITY.toDerivativeStructureRotation(3)
        self.assertEqual(OrekitMessages.OUT_OF_RANGE_DERIVATION_ORDER, cm.exception.getSpecifier())
        self.assertEqual(3, cm.exception.getParts()[0])

    def test_derivatives_structures0(self):
        self._check_derivative_structure(0, 0x18A0A08FD63F047A)

    def test_derivatives_structures1(self):
        self._check_derivative_structure(1, 0x8F8FC6D27BBDC46D)

    def test_derivatives_structures2(self):
        self._check_derivative_structure(2, 0x1633878DDDAC047D)

    def test_univariate_derivative1(self):
        random = Well1024a(_jlong(0x6DE8CCE747539904))
        ac = AngularCoordinates(self._random_rotation(random), self._random_vector(random, 1.0e-2), self._random_vector(random, 1.0e-2))
        rotation_ud = ac.toUnivariateDerivative1Rotation()
        rotation_ds = ac.toDerivativeStructureRotation(1)
        for getter in ("getQ0", "getQ1", "getQ2", "getQ3"):
            ds = getattr(rotation_ds, getter)()
            ud = getattr(rotation_ud, getter)()
            self.assertAlmostEqual(ds.getReal(), ud.getReal(), delta=1.0e-15)
            self.assertAlmostEqual(ds.getPartialDerivative(1), ud.getFirstDerivative(), delta=1.0e-15)
        rebuilt = AngularCoordinates(rotation_ud)
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), rebuilt.getRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationRate(), rebuilt.getRotationRate()), delta=1.0e-15)

    def test_univariate_derivative2(self):
        random = Well1024a(_jlong(0x255710C8FA2247EC))
        ac = AngularCoordinates(self._random_rotation(random), self._random_vector(random, 1.0e-2), self._random_vector(random, 1.0e-2))
        rotation_ud = ac.toUnivariateDerivative2Rotation()
        rotation_ds = ac.toDerivativeStructureRotation(2)
        for getter in ("getQ0", "getQ1", "getQ2", "getQ3"):
            ds = getattr(rotation_ds, getter)()
            ud = getattr(rotation_ud, getter)()
            self.assertAlmostEqual(ds.getReal(), ud.getReal(), delta=1.0e-15)
            self.assertAlmostEqual(ds.getPartialDerivative(1), ud.getFirstDerivative(), delta=1.0e-15)
            self.assertAlmostEqual(ds.getPartialDerivative(2), ud.getSecondDerivative(), delta=1.0e-15)
        rebuilt = AngularCoordinates(rotation_ud)
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), rebuilt.getRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationRate(), rebuilt.getRotationRate()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationAcceleration(), rebuilt.getRotationAcceleration()), delta=1.0e-15)

    def test_zero_rate(self):
        ac = AngularCoordinates(Rotation(0.48, 0.64, 0.36, 0.48, False), Vector3D.ZERO, Vector3D.ZERO)
        self.assertEqual(Vector3D.ZERO, ac.getRotationRate())
        shifted = ac.shiftedBy(10.0)
        self.assertEqual(Vector3D.ZERO, shifted.getRotationAcceleration())
        self.assertEqual(Vector3D.ZERO, shifted.getRotationRate())
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), shifted.getRotation()), delta=1.0e-15)

    def test_shift_without_acceleration(self):
        rate = 2.0 * math.pi / (12.0 * 60.0)
        ac = AngularCoordinates(Rotation.IDENTITY, Vector3D(rate, Vector3D.PLUS_K), Vector3D.ZERO)
        dt = 10.0
        alpha = rate * dt
        shifted = ac.shiftedBy(dt)
        self.assertAlmostEqual(rate, shifted.getRotationRate().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(alpha, Rotation.distance(ac.getRotation(), shifted.getRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, shifted.getRotation().applyInverseTo(Vector3D.PLUS_I).subtract(Vector3D(math.cos(alpha), math.sin(alpha), 0.0)).getNorm(), delta=1.0e-15)
        self.assertAlmostEqual(0.0, shifted.getRotation().applyInverseTo(Vector3D.PLUS_J).subtract(Vector3D(-math.sin(alpha), math.cos(alpha), 0.0)).getNorm(), delta=1.0e-15)
        self.assertAlmostEqual(0.0, shifted.getRotation().applyInverseTo(Vector3D.PLUS_K).subtract(Vector3D.PLUS_K).getNorm(), delta=1.0e-15)

    def test_shift_with_acceleration(self):
        rate = 2.0 * math.pi / (12.0 * 60.0)
        acc = 0.001
        dt = 1.0
        n = 2000
        quadratic = AngularCoordinates(Rotation.IDENTITY, Vector3D(rate, Vector3D.PLUS_K), Vector3D(acc, Vector3D.PLUS_J))
        linear = AngularCoordinates(quadratic.getRotation(), quadratic.getRotationRate(), Vector3D.ZERO)
        integrator = DormandPrince853Integrator(1.0e-6, 1.0, 1.0e-12, 1.0e-12)
        integrator.addStepHandler(StepNormalizer(dt / n, _ShiftHandler(self, quadratic, linear)))
        y = JArray(JDouble)([quadratic.getRotation().getQ0(), quadratic.getRotation().getQ1(), quadratic.getRotation().getQ2(), quadratic.getRotation().getQ3()])
        integrator.integrate(_QuaternionODE(quadratic), ODEState(0.0, y), dt)

    def test_spin(self):
        rate = 2.0 * math.pi / (12.0 * 60.0)
        ac = AngularCoordinates(Rotation(0.48, 0.64, 0.36, 0.48, False), Vector3D(rate, Vector3D.PLUS_K))
        shifted = ac.shiftedBy(10.0)
        self.assertAlmostEqual(rate, shifted.getRotationRate().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(rate * 10.0, Rotation.distance(ac.getRotation(), shifted.getRotation()), delta=1.0e-10)
        shifted_x = shifted.getRotation().applyInverseTo(Vector3D.PLUS_I)
        shifted_y = shifted.getRotation().applyInverseTo(Vector3D.PLUS_J)
        shifted_z = shifted.getRotation().applyInverseTo(Vector3D.PLUS_K)
        original_x = ac.getRotation().applyInverseTo(Vector3D.PLUS_I)
        original_y = ac.getRotation().applyInverseTo(Vector3D.PLUS_J)
        original_z = ac.getRotation().applyInverseTo(Vector3D.PLUS_K)
        angle = rate * 10.0
        self.assertAlmostEqual(math.cos(angle), Vector3D.dotProduct(shifted_x, original_x), delta=1.0e-10)
        self.assertAlmostEqual(math.sin(angle), Vector3D.dotProduct(shifted_x, original_y), delta=1.0e-10)
        self.assertAlmostEqual(0.0, Vector3D.dotProduct(shifted_x, original_z), delta=1.0e-10)
        self.assertAlmostEqual(-math.sin(angle), Vector3D.dotProduct(shifted_y, original_x), delta=1.0e-10)
        self.assertAlmostEqual(math.cos(angle), Vector3D.dotProduct(shifted_y, original_y), delta=1.0e-10)
        self.assertAlmostEqual(0.0, Vector3D.dotProduct(shifted_y, original_z), delta=1.0e-10)
        self.assertAlmostEqual(0.0, Vector3D.dotProduct(shifted_z, original_x), delta=1.0e-10)
        self.assertAlmostEqual(0.0, Vector3D.dotProduct(shifted_z, original_y), delta=1.0e-10)
        self.assertAlmostEqual(1.0, Vector3D.dotProduct(shifted_z, original_z), delta=1.0e-10)
        self.assertAlmostEqual(0.0, AngularCoordinates.estimateRate(ac.getRotation(), shifted.getRotation(), 10.0).subtract(ac.getRotationRate()).getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(0.0, AngularCoordinates.estimateRate(shifted.getRotation(), ac.getRotation(), 10.0).add(ac.getRotationRate()).getNorm(), delta=1.0e-10)

    def test_reverse_offset(self):
        random = Well1024a(_jlong(0x4ECCA9D57A8F1611))
        for _ in range(100):
            ac = AngularCoordinates(self._random_rotation(random), self._random_vector(random, 1.0e-3))
            total = ac.addOffset(ac.revert())
            self.assertAlmostEqual(0.0, total.getRotation().getAngle(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, total.getRotationRate().getNorm(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, total.getRotationAcceleration().getNorm(), delta=1.0e-15)

    def test_no_commute(self):
        ac1 = AngularCoordinates(Rotation(0.48, 0.64, 0.36, 0.48, False), Vector3D.ZERO)
        ac2 = AngularCoordinates(Rotation(0.36, -0.48, 0.48, 0.64, False), Vector3D.ZERO)
        self.assertAlmostEqual(2.574, Rotation.distance(ac1.addOffset(ac2).getRotation(), ac2.addOffset(ac1).getRotation()), delta=1.0e-3)

    def test_round_trip_no_op(self):
        random = Well1024a(_jlong(0x1E610CFE89306669))
        for _ in range(100):
            ac1 = AngularCoordinates(self._random_rotation(random), self._random_vector(random, 1.0e-2), self._random_vector(random, 1.0e-2))
            ac2 = AngularCoordinates(self._random_rotation(random), self._random_vector(random, 1.0e-2), self._random_vector(random, 1.0e-2))
            for round_trip in (ac1.subtractOffset(ac2).addOffset(ac2), ac1.addOffset(ac2).subtractOffset(ac2)):
                self.assertAlmostEqual(0.0, Rotation.distance(ac1.getRotation(), round_trip.getRotation()), delta=5.0e-16)
                self.assertAlmostEqual(0.0, Vector3D.distance(ac1.getRotationRate(), round_trip.getRotationRate()), delta=2.0e-17)
                self.assertAlmostEqual(0.0, Vector3D.distance(ac1.getRotationAcceleration(), round_trip.getRotationAcceleration()), delta=2.0e-17)

    def test_rodrigues_symmetry(self):
        random = Well1024a(_jlong(0xB1E615AAA8236B52))
        for _ in range(1000):
            rotation = self._random_rotation(random)
            rotation_rate = self._random_vector(random, 0.01)
            rotation_acceleration = self._random_vector(random, 0.01)
            rebuilt = AngularCoordinates.createFromModifiedRodrigues(AngularCoordinates(rotation, rotation_rate, rotation_acceleration).getModifiedRodrigues(1.0))
            self.assertAlmostEqual(0.0, Rotation.distance(rotation, rebuilt.getRotation()), delta=1.0e-14)
            self.assertAlmostEqual(0.0, Vector3D.distance(rotation_rate, rebuilt.getRotationRate()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, Vector3D.distance(rotation_acceleration, rebuilt.getRotationAcceleration()), delta=1.0e-15)

    def test_rodrigues_special_cases(self):
        identity = AngularCoordinates(Rotation.IDENTITY, Vector3D.ZERO, Vector3D.ZERO).getModifiedRodrigues(1.0)
        for row in identity:
            for element in row:
                self.assertAlmostEqual(0.0, element, delta=Precision.SAFE_MIN)
        ac_id = AngularCoordinates.createFromModifiedRodrigues(identity)
        self.assertAlmostEqual(0.0, ac_id.getRotation().getAngle(), delta=Precision.SAFE_MIN)
        self.assertAlmostEqual(0.0, ac_id.getRotationRate().getNorm(), delta=Precision.SAFE_MIN)

        random = Well1024a(_jlong(0x2158523E6ACCB859))
        for _ in range(100):
            axis = self._random_vector(random, 1.0)
            original = AngularCoordinates(Rotation(axis, math.pi, RotationConvention.VECTOR_OPERATOR), Vector3D.ZERO, Vector3D.ZERO)
            rebuilt = AngularCoordinates.createFromModifiedRodrigues(original.getModifiedRodrigues(1.0))
            self.assertAlmostEqual(math.pi, rebuilt.getRotation().getAngle(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, math.sin(Vector3D.angle(axis, rebuilt.getRotation().getAxis(RotationConvention.VECTOR_OPERATOR))), delta=1.0e-15)
            self.assertAlmostEqual(0.0, rebuilt.getRotationRate().getNorm(), delta=1.0e-16)

    @unittest.skip("Java reflection against private inverseCrossProducts is not translatable through JPype")
    def test_inverse_cross_products(self):
        pass

    @unittest.skip("Java reflection against private inverseCrossProducts is not translatable through JPype")
    def test_inverse_cross_products_failures(self):
        pass

    @unittest.skip("Java reflection against private inverseCrossProducts is not translatable through JPype")
    def test_random_inverse_cross_products(self):
        pass

    def test_random_pv_coordinates(self):
        random = Well1024a(_jlong(0x49EB5B92D1F94B89))
        for _ in range(100):
            r = self._random_rotation(random)
            omega = self._random_vector(random, 10.0 * random.nextDouble() + 1.0)
            omega_dot = self._random_vector(random, 0.1 * random.nextDouble() + 0.01)
            ref = AngularCoordinates(r, omega, omega_dot)
            inv = ref.revert()
            for _ in range(100):
                v1 = self._random_pv_coordinates(random, 1000.0, 1.0, 0.001)
                v2 = self._random_pv_coordinates(random, 1000.0, 1.0, 0.0010)
                u1 = inv.applyTo(v1)
                u2 = inv.applyTo(v2)
                rebuilt = AngularCoordinates(u1, u2, v1, v2, 1.0e-9)
                self.assertAlmostEqual(0.0, Rotation.distance(r, rebuilt.getRotation()), delta=4.0e-14)
                self.assertAlmostEqual(0.0, Vector3D.distance(omega, rebuilt.getRotationRate()), delta=3.0e-12 * omega.getNorm())
                self.assertAlmostEqual(0.0, Vector3D.distance(omega_dot, rebuilt.getRotationAcceleration()), delta=2.0e-6 * omega_dot.getNorm())

    def test_cancelling_derivatives(self):
        u1 = PVCoordinates(
            Vector3D(-0.4466591282528639, -0.009657376949231283, -0.894652087807798),
            Vector3D(-8.897296517803556e-4, 2.7825250920407674e-4, 4.411979658413134e-4),
            Vector3D(4.753127475302486e-7, 1.0209400376727623e-8, 9.515403756524403e-7),
        )
        u2 = PVCoordinates(
            Vector3D(0.23723907259910096, 0.9628700806685033, -0.1288364474275361),
            Vector3D(-7.98741002062555e-24, 2.4979687659429984e-24, 3.9607863426704016e-24),
            Vector3D(-3.150541868418562e-23, 9.856329862034835e-24, 1.5648124883326986e-23),
        )
        v1 = PVCoordinates(Vector3D.PLUS_K, Vector3D.ZERO, Vector3D.ZERO)
        v2 = PVCoordinates(Vector3D.MINUS_J, Vector3D.ZERO, Vector3D.ZERO)
        ac = AngularCoordinates(u1, u2, v1, v2, 1.0e-9)
        v1_computed = ac.applyTo(u1)
        v2_computed = ac.applyTo(u2)
        for expected, actual in ((v1, v1_computed), (v2, v2_computed)):
            self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), actual.getPosition()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), actual.getVelocity()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, Vector3D.distance(expected.getAcceleration(), actual.getAcceleration()), delta=1.0e-15)

    def _check_derivative_structure(self, order, seed):
        random = Well1024a(_jlong(seed))
        ac = AngularCoordinates(self._random_rotation(random), self._random_vector(random, 1.0e-2), self._random_vector(random, 1.0e-2))
        rebuilt = AngularCoordinates(ac.toDerivativeStructureRotation(order))
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), rebuilt.getRotation()), delta=1.0e-15)
        if order >= 1:
            self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationRate(), rebuilt.getRotationRate()), delta=1.0e-15)
        else:
            self.assertAlmostEqual(0.0, rebuilt.getRotationRate().getNorm(), delta=1.0e-15)
        if order >= 2:
            self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationAcceleration(), rebuilt.getRotationAcceleration()), delta=1.0e-15)
        else:
            self.assertAlmostEqual(0.0, rebuilt.getRotationAcceleration().getNorm(), delta=1.0e-15)

    def _random_vector(self, random, norm):
        n = random.nextDouble() * norm
        return Vector3D(n, Vector3D(random.nextDouble(), random.nextDouble(), random.nextDouble()).normalize())

    def _random_pv_coordinates(self, random, norm0, norm1, norm2):
        return PVCoordinates(self._random_vector(random, norm0), self._random_vector(random, norm1), self._random_vector(random, norm2))

    def _random_rotation(self, random):
        q0 = 2.0 * random.nextDouble() - 1.0
        q1 = 2.0 * random.nextDouble() - 1.0
        q2 = 2.0 * random.nextDouble() - 1.0
        q3 = 2.0 * random.nextDouble() - 1.0
        q = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3)
        return Rotation(q0 / q, q1 / q, q2 / q, q3 / q, False)


if __name__ == "__main__":
    unittest.main()
