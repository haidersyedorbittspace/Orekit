# Python version translated from Java by Claude
# Original: org.orekit.frames.KinematicTransformTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.orekit.frames import KinematicTransform  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


def _create_arbitrary_kinematic_transform():
    return KinematicTransform.of(
        AbsoluteDate.ARBITRARY_EPOCH,
        PVCoordinates(Vector3D.MINUS_I, Vector3D.PLUS_J),
        Rotation(Vector3D.MINUS_K, Vector3D.PLUS_I),
        Vector3D.MINUS_J)


class KinematicTransformTest(unittest.TestCase):

    def _compare_pv(self, expected, actual, tol=1e-10):
        exp_pos = expected.getPosition().toArray()
        act_pos = actual.getPosition().toArray()
        exp_vel = expected.getVelocity().toArray()
        act_vel = actual.getVelocity().toArray()
        for i in range(3):
            self.assertAlmostEqual(exp_pos[i], act_pos[i], delta=tol)
            self.assertAlmostEqual(exp_vel[i], act_vel[i], delta=tol)

    def test_composite_velocity(self):
        kt = _create_arbitrary_kinematic_transform()
        actual = KinematicTransform.compositeVelocity(kt, KinematicTransform.getIdentity())
        self.assertEqual(kt.getVelocity(), actual)

    def test_composite_rotation_rate(self):
        kt = _create_arbitrary_kinematic_transform()
        actual = KinematicTransform.compositeRotationRate(kt, KinematicTransform.getIdentity())
        self.assertEqual(kt.getRotationRate(), actual)

    def test_transform_pv_only(self):
        kt = _create_arbitrary_kinematic_transform()
        pv = PVCoordinates(Vector3D(1, 2, 3), Vector3D(4, 5, 6))
        converted = kt.transformOnlyPV(pv)
        reconverted = kt.getInverse().transformOnlyPV(converted)
        self._compare_pv(pv, reconverted)

    def test_transform_timestamped_pv_without_acceleration(self):
        kt = _create_arbitrary_kinematic_transform()
        pv = TimeStampedPVCoordinates(AbsoluteDate.ARBITRARY_EPOCH,
                                      Vector3D(1, 2, 3), Vector3D(4, 5, 6))
        converted = kt.transformOnlyPV(pv)
        reconverted = kt.getInverse().transformOnlyPV(converted)
        self._compare_pv(pv, reconverted)

    def test_of_without_rotation(self):
        date = AbsoluteDate.ARBITRARY_EPOCH
        pv = PVCoordinates(Vector3D.MINUS_I, Vector3D.PLUS_J)
        kt = KinematicTransform.of(date, pv)

        self.assertEqual(date, kt.getDate())
        self.assertEqual(pv.getPosition(), kt.getTranslation())
        self.assertEqual(pv.getVelocity(), kt.getVelocity())
        self.assertAlmostEqual(0.0,
                               Rotation.distance(Rotation.IDENTITY, kt.getRotation()),
                               delta=0.0)
        self.assertEqual(Vector3D.ZERO, kt.getRotationRate())

    def test_of_translation(self):
        date = AbsoluteDate.ARBITRARY_EPOCH
        rotation = Rotation(Vector3D.MINUS_K, Vector3D.PLUS_I)
        rot_rate = Vector3D.MINUS_J
        kt = KinematicTransform.of(date, rotation, rot_rate)

        self.assertEqual(date, kt.getDate())
        self.assertEqual(Vector3D.ZERO, kt.getTranslation())
        self.assertEqual(Vector3D.ZERO, kt.getVelocity())
        self.assertAlmostEqual(0.0,
                               Rotation.distance(rotation, kt.getRotation()),
                               delta=0.0)
        self.assertEqual(rot_rate, kt.getRotationRate())

    def test_of_inverse(self):
        kt = _create_arbitrary_kinematic_transform()
        inv = kt.getInverse()
        composed = KinematicTransform.compose(kt.getDate(), kt, inv)

        self.assertEqual(kt.getDate(), composed.getDate())
        self.assertEqual(Vector3D.ZERO, composed.getTranslation())
        self.assertEqual(Vector3D.ZERO, composed.getVelocity())
        self.assertAlmostEqual(0.0,
                               Rotation.distance(Rotation.IDENTITY, composed.getRotation()),
                               delta=0.0)
        self.assertEqual(Vector3D.ZERO, composed.getRotationRate())


if __name__ == '__main__':
    unittest.main()
