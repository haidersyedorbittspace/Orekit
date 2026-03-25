# Python version translated from Java by Claude
# Original: org.orekit.frames.StaticTransformTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import (  # noqa: E402
    Line, Rotation, RotationConvention, Vector3D)
from org.orekit.frames import StaticTransform  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402


def _assert_vector_close(test_case, actual, expected, tol):
    test_case.assertAlmostEqual(actual.getX(), expected.getX(), delta=tol)
    test_case.assertAlmostEqual(actual.getY(), expected.getY(), delta=tol)
    test_case.assertAlmostEqual(actual.getZ(), expected.getZ(), delta=tol)


class StaticTransformTest(unittest.TestCase):

    def test_simple_composition(self):
        rotation = Rotation(Vector3D.PLUS_K, 0.5 * math.pi,
                            RotationConvention.VECTOR_OPERATOR)
        date = AbsoluteDate.J2000_EPOCH

        transform = StaticTransform.compose(
            date,
            StaticTransform.of(date, rotation),
            StaticTransform.of(date, Vector3D.PLUS_I))
        identity = StaticTransform.compose(date, transform, transform.getInverse())

        tol = 1e-15
        u = transform.transformPosition(Vector3D(1.0, 1.0, 1.0))
        _assert_vector_close(self, u, Vector3D(0.0, 1.0, 1.0), tol)

        w = transform.transformVector(Vector3D(1, 2, 3))
        _assert_vector_close(self, w, Vector3D(-2, 1, 3), tol)

        _assert_vector_close(self, transform.getTranslation(), Vector3D.MINUS_J, tol)

        self.assertAlmostEqual(rotation.getAngle(),
                               transform.getRotation().getAngle(), delta=0.0)
        self.assertEqual(rotation.getAxis(RotationConvention.VECTOR_OPERATOR),
                         transform.getRotation().getAxis(RotationConvention.VECTOR_OPERATOR))

        _assert_vector_close(self, identity.transformPosition(u), u, tol)
        _assert_vector_close(self, identity.transformVector(u), u, tol)

        # check line transform
        p1 = Vector3D(42.1e6, 42.1e6, 42.1e6)
        d = Vector3D(-42e6, 42e6, -42e6)
        line = Line.fromDirection(p1, d, 0)
        actual_line = transform.transformLine(line)

        _assert_vector_close(self,
                             actual_line.getDirection(),
                             transform.transformVector(d).normalize(), 1)

        expected_origin = Vector3D(-56133332.666666666, 28066666.333333333, 28066666.333333333)
        _assert_vector_close(self, actual_line.getOrigin(), expected_origin, 3)
        self.assertEqual(line.getTolerance(), actual_line.getTolerance())

    def test_get_static_inverse(self):
        date = AbsoluteDate.ARBITRARY_EPOCH
        translation = Vector3D(1., 2., 3.)
        rotation = Rotation(Vector3D.MINUS_J, Vector3D.PLUS_I)
        st = StaticTransform.of(date, translation, rotation)

        actual = st.getStaticInverse()
        expected = st.getInverse()

        self.assertEqual(expected.getDate(), actual.getDate())
        self.assertEqual(expected.getTranslation(), actual.getTranslation())
        self.assertAlmostEqual(0.0,
                               Rotation.distance(expected.getRotation(), actual.getRotation()),
                               delta=0.0)

    def test_get_identity(self):
        identity = StaticTransform.getIdentity()
        v = Vector3D(1, 2, 3)

        self.assertEqual(AbsoluteDate.ARBITRARY_EPOCH, identity.getDate())
        self.assertEqual(identity.transformVector(v),
                         identity.getRotation().applyTo(v))
        self.assertEqual(identity.transformPosition(v),
                         identity.getRotation().applyTo(v).add(identity.getTranslation()))
        self.assertEqual(identity, identity.getStaticInverse())
        self.assertEqual(identity, identity.getInverse())


if __name__ == '__main__':
    unittest.main()
