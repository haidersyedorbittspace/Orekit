"""Python translation of org.orekit.frames.FieldKinematicTransformTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import (  # noqa: E402
    FieldRotation,
    FieldVector3D,
    Rotation,
    Vector3D,
)
from org.orekit.frames import FieldKinematicTransform, KinematicTransform  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import FieldPVCoordinates, PVCoordinates, TimeStampedFieldPVCoordinates  # noqa: E402


class FieldKinematicTransformTest(unittest.TestCase):

    def test_of(self):
        kinematic_transform = self._create_arbitrary_kinematic_transform()
        field_kinematic_transform = FieldKinematicTransform.of(ComplexField.getInstance(), kinematic_transform)

        self.assertEqual(field_kinematic_transform.getDate(), kinematic_transform.getDate())
        self.assertEqual(field_kinematic_transform.getTranslation().toVector3D(), kinematic_transform.getTranslation())
        self.assertEqual(field_kinematic_transform.getVelocity().toVector3D(), kinematic_transform.getVelocity())
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(field_kinematic_transform.getRotation().toRotation(), kinematic_transform.getRotation()),
            delta=0.0,
        )
        self.assertEqual(field_kinematic_transform.getRotationRate().toVector3D(), kinematic_transform.getRotationRate())

    def test_get_inverse(self):
        field_kinematic_transform = self._create_arbitrary_field_kinetic_transform()
        field_inverse = field_kinematic_transform.getInverse()

        kinematic_transform = self._create_kinematic_transform(field_kinematic_transform)
        inverse = kinematic_transform.getInverse()
        self.assertEqual(inverse.getDate(), field_inverse.getDate())
        self.assertEqual(inverse.getTranslation(), field_inverse.getTranslation().toVector3D())
        self.assertEqual(inverse.getVelocity(), field_inverse.getVelocity().toVector3D())
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(inverse.getRotation(), field_inverse.getRotation().toRotation()),
            delta=0.0,
        )
        self.assertEqual(inverse.getRotationRate(), field_inverse.getRotationRate().toVector3D())

    def test_composite_velocity(self):
        field_kinematic_transform = self._create_arbitrary_field_kinetic_transform()
        field = field_kinematic_transform.getFieldDate().getField()
        actual = FieldKinematicTransform.compositeVelocity(
            field_kinematic_transform, FieldKinematicTransform.getIdentity(field))
        expected = self._create_kinematic_transform(field_kinematic_transform).getVelocity()
        self.assertEqual(expected, actual.toVector3D())

    def test_composite_rotation_rate(self):
        field_kinematic_transform = self._create_arbitrary_field_kinetic_transform()
        field = field_kinematic_transform.getFieldDate().getField()
        actual = FieldKinematicTransform.compositeRotationRate(
            field_kinematic_transform, FieldKinematicTransform.getIdentity(field))
        expected = self._create_kinematic_transform(field_kinematic_transform).getRotationRate()
        self.assertEqual(expected, actual.toVector3D())

    def test_transform_pv_only(self):
        field_kinematic_transform = self._create_arbitrary_field_kinetic_transform()
        pv_coordinates = self._create_field_pv()
        converted_pv = field_kinematic_transform.transformOnlyPV(pv_coordinates)

        expected = self._create_kinematic_transform(field_kinematic_transform).transformOnlyPV(
            pv_coordinates.toPVCoordinates())
        self._compare_pv_coordinates(expected, converted_pv.toPVCoordinates())

    def test_transform_time_stamped_pv_coordinates_without_a(self):
        field_kinematic_transform = self._create_arbitrary_field_kinetic_transform()
        pv_coordinates = TimeStampedFieldPVCoordinates(AbsoluteDate.ARBITRARY_EPOCH, self._create_field_pv())
        converted_pv = field_kinematic_transform.transformOnlyPV(pv_coordinates)

        expected = self._create_kinematic_transform(field_kinematic_transform).transformOnlyPV(
            pv_coordinates.toPVCoordinates())
        self._compare_pv_coordinates(expected, converted_pv.toPVCoordinates())

    def _create_arbitrary_kinematic_transform(self):
        return KinematicTransform.of(
            AbsoluteDate.ARBITRARY_EPOCH,
            PVCoordinates(Vector3D.MINUS_I, Vector3D.PLUS_J),
            Rotation(Vector3D.MINUS_K, Vector3D.PLUS_I),
            Vector3D.MINUS_J,
        )

    def _create_field_pv(self):
        pv_coordinates = PVCoordinates(Vector3D(1, 2, 3), Vector3D(4, 5, 6))
        return FieldPVCoordinates(ComplexField.getInstance(), pv_coordinates)

    def _compare_pv_coordinates(self, expected, actual):
        tolerance = 1e-10
        expected_position = expected.getPosition().toArray()
        actual_position = actual.getPosition().toArray()
        expected_velocity = expected.getVelocity().toArray()
        actual_velocity = actual.getVelocity().toArray()
        for i in range(3):
            self.assertAlmostEqual(expected_position[i], actual_position[i], delta=tolerance)
            self.assertAlmostEqual(expected_velocity[i], actual_velocity[i], delta=tolerance)

    def _create_arbitrary_field_kinetic_transform(self):
        complex_field = ComplexField.getInstance()
        field_absolute_date = FieldAbsoluteDate(complex_field, AbsoluteDate.ARBITRARY_EPOCH)
        return FieldKinematicTransform.of(
            field_absolute_date,
            FieldPVCoordinates(complex_field, PVCoordinates(Vector3D.MINUS_I, Vector3D.PLUS_J)),
            FieldRotation(complex_field, Rotation(Vector3D.MINUS_K, Vector3D.PLUS_I)),
            FieldVector3D(complex_field, Vector3D.MINUS_J),
        )

    def _create_kinematic_transform(self, field_kinematic_transform):
        return KinematicTransform.of(
            field_kinematic_transform.getDate(),
            PVCoordinates(
                field_kinematic_transform.getTranslation().toVector3D(),
                field_kinematic_transform.getVelocity().toVector3D(),
            ),
            field_kinematic_transform.getRotation().toRotation(),
            field_kinematic_transform.getRotationRate().toVector3D(),
        )


if __name__ == '__main__':
    unittest.main()
