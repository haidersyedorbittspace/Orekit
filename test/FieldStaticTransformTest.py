"""Python translation of org.orekit.frames.FieldStaticTransformTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.complex import Complex, ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import (  # noqa: E402
    FieldLine,
    FieldRotation,
    FieldVector3D,
    Rotation,
    RotationConvention,
    Vector3D,
)
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.frames import FieldStaticTransform, StaticTransform  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402


class FieldStaticTransformTest(unittest.TestCase):

    def test_simple_composition(self):
        self._do_test_simple_composition(Binary64Field.getInstance())

    def test_of(self):
        expected_date = AbsoluteDate.ARBITRARY_EPOCH
        expected_translation = Vector3D(1.0, 2.0, 3.0)
        rotation = Rotation(Vector3D.MINUS_J, Vector3D.PLUS_I)
        field = ComplexField.getInstance()
        expected_field_date = FieldAbsoluteDate(field, expected_date).shiftedBy(Complex.I)
        field_translation = FieldVector3D(field, expected_translation)
        field_rotation = FieldRotation(field, rotation)

        static_transform = FieldStaticTransform.of(expected_field_date, field_translation, field_rotation)

        self.assertEqual(expected_date, static_transform.getDate())
        actual_field_date = static_transform.getFieldDate()
        self.assertEqual(static_transform.getDate(), actual_field_date.toAbsoluteDate())
        self.assertEqual(Complex.ZERO, actual_field_date.durationFrom(expected_field_date))
        self.assertEqual(expected_translation, static_transform.getTranslation().toVector3D())
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(field_rotation.toRotation(), static_transform.getRotation().toRotation()),
            delta=0.0,
        )

    def test_get_static_inverse(self):
        date = AbsoluteDate.ARBITRARY_EPOCH
        translation = Vector3D(1.0, 2.0, 3.0)
        rotation = Rotation(Vector3D.MINUS_J, Vector3D.PLUS_I)
        field = ComplexField.getInstance()
        field_date = FieldAbsoluteDate(field, date)
        field_translation = FieldVector3D(field, translation)
        field_rotation = FieldRotation(field, rotation)
        static_transform = FieldStaticTransform.of(field_date, field_translation, field_rotation)

        actual_inverse_static_transform = static_transform.getStaticInverse()
        expected_inverse_static_transform = static_transform.getInverse()

        self.assertEqual(expected_inverse_static_transform.getDate(), actual_inverse_static_transform.getDate())
        self.assertEqual(expected_inverse_static_transform.getFieldDate(), actual_inverse_static_transform.getFieldDate())
        self.assertEqual(
            expected_inverse_static_transform.getTranslation().toVector3D(),
            actual_inverse_static_transform.getTranslation().toVector3D(),
        )
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(
                expected_inverse_static_transform.getRotation().toRotation(),
                actual_inverse_static_transform.getRotation().toRotation(),
            ),
            delta=0.0,
        )

    def test_get_identity(self):
        field = Binary64Field.getInstance()
        identity = FieldStaticTransform.getIdentity(field)
        vector3d = Vector3D(3.0, 2.0, 1.0)
        field_vector3d = FieldVector3D(field, vector3d)

        self.assertEqual(identity.getFieldDate().toAbsoluteDate(), identity.getDate())
        self.assertEqual(identity.transformVector(vector3d), identity.getRotation().applyTo(vector3d))
        self.assertEqual(
            identity.transformPosition(vector3d),
            identity.getRotation().applyTo(vector3d).add(identity.getTranslation().toVector3D()),
        )
        self.assertEqual(identity.transformVector(field_vector3d), identity.getRotation().applyTo(field_vector3d))
        self.assertEqual(
            identity.transformPosition(field_vector3d),
            identity.getRotation().applyTo(field_vector3d).add(identity.getTranslation()),
        )
        self.assertEqual(identity, identity.getInverse())
        self.assertEqual(identity, identity.getStaticInverse())

    def _do_test_simple_composition(self, field):
        field_rotation = FieldRotation(
            FieldVector3D.getPlusK(field),
            field.getZero().newInstance(0.5 * math.pi),
            RotationConvention.VECTOR_OPERATOR,
        )
        date = FieldAbsoluteDate.getJ2000Epoch(field)

        field_transform = FieldStaticTransform.compose(
            date,
            FieldStaticTransform.of(date, field_rotation),
            FieldStaticTransform.of(date, FieldVector3D.getPlusI(field)),
        )

        transform = StaticTransform.compose(
            date.toAbsoluteDate(),
            StaticTransform.of(date.toAbsoluteDate(), field_rotation.toRotation()),
            StaticTransform.of(date.toAbsoluteDate(), Vector3D.PLUS_I),
        )
        field_transform2 = FieldStaticTransform.of(date, transform)

        self._verify_transform(field, field_rotation, field_transform)
        self._verify_transform(field, field_rotation, field_transform2)

    def _verify_transform(self, field, rotation, transform):
        zero = field.getZero()
        one = field.getOne()
        identity = FieldStaticTransform.compose(FieldAbsoluteDate(field, transform.getDate()), transform, transform.getInverse())

        tolerance = 1e-15
        u = transform.transformPosition(FieldVector3D(one, one, one))
        v = FieldVector3D(zero, one, one)
        self.assertAlmostEqual(0.0, u.subtract(v).getNorm().getReal(), delta=tolerance)

        w = transform.transformVector(FieldVector3D(zero.newInstance(1), zero.newInstance(2), zero.newInstance(3)))
        x = FieldVector3D(zero.newInstance(-2), zero.newInstance(1), zero.newInstance(3))
        self.assertAlmostEqual(0.0, w.subtract(x).getNorm().getReal(), delta=tolerance)
        self.assertAlmostEqual(0.0, transform.getTranslation().toVector3D().subtract(Vector3D.MINUS_J).getNorm(), delta=tolerance)
        self.assertEqual(rotation.getAngle().getReal(), transform.getRotation().getAngle().getReal())
        self.assertEqual(
            rotation.getAxis(RotationConvention.VECTOR_OPERATOR).toVector3D(),
            transform.getRotation().getAxis(RotationConvention.VECTOR_OPERATOR).toVector3D(),
        )
        self.assertAlmostEqual(0.0, identity.transformPosition(u).subtract(u).getNorm().getReal(), delta=tolerance)
        self.assertAlmostEqual(0.0, identity.transformVector(u).subtract(u).getNorm().getReal(), delta=tolerance)

        p1 = FieldVector3D(zero.newInstance(42.1e6), zero.newInstance(42.1e6), zero.newInstance(42.1e6))
        direction = FieldVector3D(zero.newInstance(-42e6), zero.newInstance(42e6), zero.newInstance(-42e6))
        line = FieldLine(p1, p1.add(direction), 0.0)
        actual_line = transform.transformLine(line)
        self.assertAlmostEqual(
            0.0,
            actual_line.getDirection().subtract(transform.transformVector(direction).normalize()).getNorm().getReal(),
            delta=44.0,
        )
        expected_origin = FieldVector3D(
            zero.newInstance(-56133332.666666666),
            zero.newInstance(28066666.333333333),
            zero.newInstance(28066666.333333333),
        )
        self.assertAlmostEqual(0.0, actual_line.getOrigin().subtract(expected_origin).getNorm().getReal(), delta=33.0)
        self.assertEqual(line.getTolerance(), actual_line.getTolerance())


if __name__ == '__main__':
    unittest.main()
