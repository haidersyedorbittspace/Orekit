"""Python translation of org.orekit.utils.TimeStampedAngularCoordinatesTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from jpype.types import JLong  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.hipparchus.random import Well1024a  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates, TimeStampedAngularCoordinates  # noqa: E402


class TimeStampedAngularCoordinatesTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_zero_rate(self):
        ac = TimeStampedAngularCoordinates(
            AbsoluteDate.J2000_EPOCH,
            Rotation(0.48, 0.64, 0.36, 0.48, False),
            Vector3D.ZERO,
            Vector3D.ZERO,
        )
        self.assertEqual(Vector3D.ZERO, ac.getRotationRate())
        shifted = ac.shiftedBy(10.0)
        self.assertEqual(Vector3D.ZERO, shifted.getRotationAcceleration())
        self.assertEqual(Vector3D.ZERO, shifted.getRotationRate())
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), shifted.getRotation()), delta=1.0e-15)

    def test_one_pair(self):
        random = Well1024a(JLong(0xED7DD911A44C5197))
        for _ in range(20):
            reference = TimeStampedAngularCoordinates(
                AbsoluteDate.J2000_EPOCH,
                self._random_rotation(random),
                self._random_vector(random, 1.0e-2),
                self._random_vector(random, 1.0e-2),
            )
            u = self._random_pv_coordinates(random, 1000.0, 1.0, 0.001)
            v = reference.applyTo(u)
            ac = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, u, v)
            self.assertAlmostEqual(0.0, Vector3D.distance(v.getPosition().normalize(), ac.applyTo(u).getPosition().normalize()), delta=1.0e-14)
            self.assertAlmostEqual(0.0, Vector3D.distance(v.getVelocity().normalize(), ac.applyTo(u).getVelocity().normalize()), delta=4.0e-14)
            self.assertAlmostEqual(0.0, Vector3D.distance(v.getAcceleration().normalize(), ac.applyTo(u).getAcceleration().normalize()), delta=1.0e-14)

    def test_two_pairs(self):
        random = Well1024a(JLong(0x976AD943966C9F00))
        for _ in range(20):
            reference = TimeStampedAngularCoordinates(
                AbsoluteDate.J2000_EPOCH,
                self._random_rotation(random),
                self._random_vector(random, 1.0e-2),
                self._random_vector(random, 1.0e-2),
            )
            u1 = self._random_pv_coordinates(random, 1000.0, 1.0, 0.001)
            u2 = self._random_pv_coordinates(random, 1000.0, 1.0, 0.001)
            v1 = reference.applyTo(u1)
            v2 = reference.applyTo(u2)
            ac = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, u1, u2, v1, v2, 1.0e-9)
            for u, v in ((u1, v1), (u2, v2)):
                applied = ac.applyTo(u)
                self.assertAlmostEqual(0.0, Vector3D.distance(v.getPosition().normalize(), applied.getPosition().normalize()), delta=1.0e-14)
                self.assertAlmostEqual(0.0, Vector3D.distance(v.getVelocity().normalize(), applied.getVelocity().normalize()), delta=1.0e-14)
                self.assertAlmostEqual(0.0, Vector3D.distance(v.getAcceleration().normalize(), applied.getAcceleration().normalize()), delta=1.0e-14)

    def test_derivatives_structures0(self):
        self._check_derivative_structure(0, JLong(0x18A0A08FD63F047A))

    def test_derivatives_structures1(self):
        self._check_derivative_structure(1, JLong(0x8F8FC6D27BBDC46D))

    def test_derivatives_structures2(self):
        self._check_derivative_structure(2, JLong(0x1633878DDDAC047D))

    def test_univariate_derivative1(self):
        random = Well1024a(JLong(0x6DE8CCE747539904))
        ac = TimeStampedAngularCoordinates(
            AbsoluteDate.J2000_EPOCH,
            self._random_rotation(random),
            self._random_vector(random, 1.0e-2),
            self._random_vector(random, 1.0e-2),
        )
        rotation_ud = ac.toUnivariateDerivative1Rotation()
        rotation_ds = ac.toDerivativeStructureRotation(1)
        self.assertAlmostEqual(rotation_ds.getQ0().getReal(), rotation_ud.getQ0().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ1().getReal(), rotation_ud.getQ1().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ2().getReal(), rotation_ud.getQ2().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ3().getReal(), rotation_ud.getQ3().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ0().getPartialDerivative(1), rotation_ud.getQ0().getFirstDerivative(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ1().getPartialDerivative(1), rotation_ud.getQ1().getFirstDerivative(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ2().getPartialDerivative(1), rotation_ud.getQ2().getFirstDerivative(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ3().getPartialDerivative(1), rotation_ud.getQ3().getFirstDerivative(), delta=1.0e-15)
        rebuilt = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, rotation_ud)
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), rebuilt.getRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationRate(), rebuilt.getRotationRate()), delta=1.0e-15)

    def test_univariate_derivative2(self):
        random = Well1024a(JLong(0x255710C8FA2247EC))
        ac = TimeStampedAngularCoordinates(
            AbsoluteDate.J2000_EPOCH,
            self._random_rotation(random),
            self._random_vector(random, 1.0e-2),
            self._random_vector(random, 1.0e-2),
        )
        rotation_ud = ac.toUnivariateDerivative2Rotation()
        rotation_ds = ac.toDerivativeStructureRotation(2)
        self.assertAlmostEqual(rotation_ds.getQ0().getPartialDerivative(2), rotation_ud.getQ0().getSecondDerivative(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ1().getPartialDerivative(2), rotation_ud.getQ1().getSecondDerivative(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ2().getPartialDerivative(2), rotation_ud.getQ2().getSecondDerivative(), delta=1.0e-15)
        self.assertAlmostEqual(rotation_ds.getQ3().getPartialDerivative(2), rotation_ud.getQ3().getSecondDerivative(), delta=1.0e-15)
        rebuilt = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, rotation_ud)
        self.assertAlmostEqual(0.0, Rotation.distance(ac.getRotation(), rebuilt.getRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationRate(), rebuilt.getRotationRate()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(ac.getRotationAcceleration(), rebuilt.getRotationAcceleration()), delta=1.0e-15)

    def test_shift(self):
        rate = 2.0 * math.pi / (12.0 * 60.0)
        ac = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, Rotation.IDENTITY, Vector3D(rate, Vector3D.PLUS_K), Vector3D.ZERO)
        self.assertAlmostEqual(rate, ac.getRotationRate().getNorm(), delta=1.0e-10)
        dt = 10.0
        alpha = rate * dt
        shifted = ac.shiftedBy(dt)
        self.assertAlmostEqual(rate, shifted.getRotationRate().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(alpha, Rotation.distance(ac.getRotation(), shifted.getRotation()), delta=1.0e-10)

    def test_spin(self):
        rate = 2.0 * math.pi / (12.0 * 60.0)
        ac = TimeStampedAngularCoordinates(
            AbsoluteDate.J2000_EPOCH,
            Rotation(0.48, 0.64, 0.36, 0.48, False),
            Vector3D(rate, Vector3D.PLUS_K),
            Vector3D.ZERO,
        )
        shifted = ac.shiftedBy(10.0)
        self.assertAlmostEqual(rate, shifted.getRotationRate().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(rate * 10.0, Rotation.distance(ac.getRotation(), shifted.getRotation()), delta=1.0e-10)

    def test_reverse_offset(self):
        random = Well1024a(JLong(0x4ECCA9D57A8F1611))
        for _ in range(100):
            ac = TimeStampedAngularCoordinates(
                AbsoluteDate.J2000_EPOCH,
                self._random_rotation(random),
                self._random_vector(random, 1.0e-3),
                self._random_vector(random, 1.0e-3),
            )
            total = ac.addOffset(ac.revert())
            self.assertAlmostEqual(0.0, total.getRotation().getAngle(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, total.getRotationRate().getNorm(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, total.getRotationAcceleration().getNorm(), delta=1.0e-15)

    def test_no_commute(self):
        ac1 = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, Rotation(0.48, 0.64, 0.36, 0.48, False), Vector3D.ZERO, Vector3D.ZERO)
        ac2 = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, Rotation(0.36, -0.48, 0.48, 0.64, False), Vector3D.ZERO, Vector3D.ZERO)
        add12 = ac1.addOffset(ac2)
        add21 = ac2.addOffset(ac1)
        self.assertAlmostEqual(2.574, Rotation.distance(add12.getRotation(), add21.getRotation()), delta=1.0e-3)

    def test_round_trip_no_op(self):
        random = Well1024a(JLong(0x1E610CFE89306669))
        for _ in range(100):
            ac1 = TimeStampedAngularCoordinates(
                AbsoluteDate.J2000_EPOCH,
                self._random_rotation(random),
                self._random_vector(random, 1.0e-2),
                self._random_vector(random, 1.0e-2),
            )
            ac2 = TimeStampedAngularCoordinates(
                AbsoluteDate.J2000_EPOCH,
                self._random_rotation(random),
                self._random_vector(random, 1.0e-2),
                self._random_vector(random, 1.0e-2),
            )
            round_trip_sa = ac1.subtractOffset(ac2).addOffset(ac2)
            self.assertAlmostEqual(0.0, Rotation.distance(ac1.getRotation(), round_trip_sa.getRotation()), delta=4.0e-16)
            self.assertAlmostEqual(0.0, Vector3D.distance(ac1.getRotationRate(), round_trip_sa.getRotationRate()), delta=2.0e-17)
            self.assertAlmostEqual(0.0, Vector3D.distance(ac1.getRotationAcceleration(), round_trip_sa.getRotationAcceleration()), delta=1.0e-17)
            round_trip_as = ac1.addOffset(ac2).subtractOffset(ac2)
            self.assertAlmostEqual(0.0, Rotation.distance(ac1.getRotation(), round_trip_as.getRotation()), delta=6.0e-16)
            self.assertAlmostEqual(0.0, Vector3D.distance(ac1.getRotationRate(), round_trip_as.getRotationRate()), delta=2.0e-17)
            self.assertAlmostEqual(0.0, Vector3D.distance(ac1.getRotationAcceleration(), round_trip_as.getRotationAcceleration()), delta=2.0e-17)

    def _check_derivative_structure(self, order, seed):
        random = Well1024a(seed)
        ac = TimeStampedAngularCoordinates(
            AbsoluteDate.J2000_EPOCH,
            self._random_rotation(random),
            self._random_vector(random, 1.0e-2),
            self._random_vector(random, 1.0e-2),
        )
        rebuilt = TimeStampedAngularCoordinates(AbsoluteDate.J2000_EPOCH, ac.toDerivativeStructureRotation(order))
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
        magnitude = random.nextDouble() * norm
        x = 2.0 * random.nextDouble() - 1.0
        y = 2.0 * random.nextDouble() - 1.0
        z = 2.0 * random.nextDouble() - 1.0
        return Vector3D(magnitude, Vector3D(x, y, z).normalize())

    def _random_pv_coordinates(self, random, norm0, norm1, norm2):
        return PVCoordinates(
            self._random_vector(random, norm0),
            self._random_vector(random, norm1),
            self._random_vector(random, norm2),
        )

    def _random_rotation(self, random):
        q0 = 2.0 * random.nextDouble() - 1.0
        q1 = 2.0 * random.nextDouble() - 1.0
        q2 = 2.0 * random.nextDouble() - 1.0
        q3 = 2.0 * random.nextDouble() - 1.0
        q = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3)
        return Rotation(q0 / q, q1 / q, q2 / q, q3 / q, False)


if __name__ == "__main__":
    unittest.main()
