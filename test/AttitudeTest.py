# Python version translated from Java by Claude
# Original: org.orekit.attitudes.AttitudeTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.orekit.attitudes import Attitude  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import AngularCoordinates  # noqa: E402


class AttitudeTest(unittest.TestCase):

    def test_zero_rate(self):
        attitude = Attitude(AbsoluteDate.J2000_EPOCH, FramesFactory.getEME2000(),
                            Rotation(0.48, 0.64, 0.36, 0.48, False),
                            Vector3D.ZERO, Vector3D.ZERO)
        self.assertEqual(Vector3D.ZERO, attitude.getSpin())
        dt = 10.0
        shifted = attitude.shiftedBy(dt)
        self.assertEqual(Vector3D.ZERO, shifted.getRotationAcceleration())
        self.assertEqual(Vector3D.ZERO, shifted.getSpin())
        self.assertAlmostEqual(0.0, Rotation.distance(attitude.getRotation(), shifted.getRotation()), delta=1.0e-15)

    def test_shift(self):
        rate = 2 * math.pi / (12 * 60)
        attitude = Attitude(AbsoluteDate.J2000_EPOCH, FramesFactory.getEME2000(),
                            Rotation.IDENTITY,
                            Vector3D(rate, Vector3D.PLUS_K), Vector3D.ZERO)
        self.assertAlmostEqual(rate, attitude.getSpin().getNorm(), delta=1.0e-10)
        dt = 10.0
        alpha = rate * dt
        shifted = attitude.shiftedBy(dt)
        self.assertAlmostEqual(rate, shifted.getSpin().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(alpha, Rotation.distance(attitude.getRotation(), shifted.getRotation()), delta=1.0e-10)

        x_sat = shifted.getRotation().applyInverseTo(Vector3D.PLUS_I)
        self.assertAlmostEqual(0.0, x_sat.subtract(Vector3D(math.cos(alpha), math.sin(alpha), 0.0)).getNorm(), delta=1.0e-10)
        y_sat = shifted.getRotation().applyInverseTo(Vector3D.PLUS_J)
        self.assertAlmostEqual(0.0, y_sat.subtract(Vector3D(-math.sin(alpha), math.cos(alpha), 0.0)).getNorm(), delta=1.0e-10)
        z_sat = shifted.getRotation().applyInverseTo(Vector3D.PLUS_K)
        self.assertAlmostEqual(0.0, z_sat.subtract(Vector3D.PLUS_K).getNorm(), delta=1.0e-10)

    def test_spin(self):
        rate = 2 * math.pi / (12 * 60)
        attitude = Attitude(AbsoluteDate.J2000_EPOCH, FramesFactory.getEME2000(),
                            Rotation(0.48, 0.64, 0.36, 0.48, False),
                            Vector3D(rate, Vector3D.PLUS_K), Vector3D.ZERO)
        self.assertAlmostEqual(rate, attitude.getSpin().getNorm(), delta=1.0e-10)
        dt = 10.0
        shifted = attitude.shiftedBy(dt)
        self.assertAlmostEqual(rate, shifted.getSpin().getNorm(), delta=1.0e-10)
        self.assertAlmostEqual(rate * dt, Rotation.distance(attitude.getRotation(), shifted.getRotation()), delta=1.0e-10)

        shifted_x = shifted.getRotation().applyInverseTo(Vector3D.PLUS_I)
        shifted_y = shifted.getRotation().applyInverseTo(Vector3D.PLUS_J)
        shifted_z = shifted.getRotation().applyInverseTo(Vector3D.PLUS_K)
        original_x = attitude.getRotation().applyInverseTo(Vector3D.PLUS_I)
        original_y = attitude.getRotation().applyInverseTo(Vector3D.PLUS_J)
        original_z = attitude.getRotation().applyInverseTo(Vector3D.PLUS_K)

        self.assertAlmostEqual( math.cos(rate * dt), Vector3D.dotProduct(shifted_x, original_x), delta=1.0e-10)
        self.assertAlmostEqual( math.sin(rate * dt), Vector3D.dotProduct(shifted_x, original_y), delta=1.0e-10)
        self.assertAlmostEqual( 0.0,                 Vector3D.dotProduct(shifted_x, original_z), delta=1.0e-10)
        self.assertAlmostEqual(-math.sin(rate * dt), Vector3D.dotProduct(shifted_y, original_x), delta=1.0e-10)
        self.assertAlmostEqual( math.cos(rate * dt), Vector3D.dotProduct(shifted_y, original_y), delta=1.0e-10)
        self.assertAlmostEqual( 0.0,                 Vector3D.dotProduct(shifted_y, original_z), delta=1.0e-10)
        self.assertAlmostEqual( 0.0,                 Vector3D.dotProduct(shifted_z, original_x), delta=1.0e-10)
        self.assertAlmostEqual( 0.0,                 Vector3D.dotProduct(shifted_z, original_y), delta=1.0e-10)
        self.assertAlmostEqual( 1.0,                 Vector3D.dotProduct(shifted_z, original_z), delta=1.0e-10)

        forward = AngularCoordinates.estimateRate(attitude.getRotation(), shifted.getRotation(), dt)
        self.assertAlmostEqual(0.0, forward.subtract(attitude.getSpin()).getNorm(), delta=1.0e-10)

        reversed_rate = AngularCoordinates.estimateRate(shifted.getRotation(), attitude.getRotation(), dt)
        self.assertAlmostEqual(0.0, reversed_rate.add(attitude.getSpin()).getNorm(), delta=1.0e-10)


if __name__ == '__main__':
    unittest.main()
