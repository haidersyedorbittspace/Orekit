"""Python translation of org.orekit.bodies.FieldGeodeticPointTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field, FastMath  # noqa: E402
from org.orekit.bodies import FieldGeodeticPoint, GeodeticPoint  # noqa: E402


class FieldGeodeticPointTest(unittest.TestCase):

    def test_geodetic_point_angle_normalization(self):
        point = FieldGeodeticPoint(
            Binary64(FastMath.toRadians(135)),
            Binary64(FastMath.toRadians(90 - 360)),
            Binary64(0),
        )

        self.assertAlmostEqual(FastMath.toRadians(45), point.getLatitude().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(FastMath.toRadians(-90), point.getLongitude().getReal(), delta=1.0e-15)

        self.assertAlmostEqual(0.0, Vector3D.distance(point.getEast().toVector3D(), Vector3D.PLUS_I), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getNorth().toVector3D(), Vector3D(0.50 * FastMath.PI, 0.25 * FastMath.PI)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getWest().toVector3D(), Vector3D.MINUS_I), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getSouth().toVector3D(), Vector3D(-0.50 * FastMath.PI, -0.25 * FastMath.PI)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getZenith().toVector3D(), Vector3D(-0.50 * FastMath.PI, 0.25 * FastMath.PI)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getNadir().toVector3D(), Vector3D(0.50 * FastMath.PI, -0.25 * FastMath.PI)), delta=1.0e-15)

    def test_geodetic_point(self):
        pi = FastMath.PI
        points = [
            [pi / 6, pi / 6, pi / 6, pi / 6],
            [4 * pi / 6, 4 * pi / 6, pi / 3, -pi / 3],
            [7 * pi / 6, 7 * pi / 6, -pi / 6, pi / 6],
            [-pi / 6, -pi / 6, -pi / 6, -pi / 6],
            [-4 * pi / 6, -4 * pi / 6, -pi / 3, pi / 3],
            [-pi / 6, -4 * pi / 3, -pi / 6, 2 * pi / 3],
        ]

        for point in points:
            gp = FieldGeodeticPoint(Binary64(point[0]), Binary64(point[1]), Binary64.ZERO)
            self.assertAlmostEqual(0.0, gp.getEast().crossProduct(gp.getNorth()).distance(gp.getZenith()).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getNorth().crossProduct(gp.getWest()).distance(gp.getZenith()).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getSouth().crossProduct(gp.getWest()).distance(gp.getNadir()).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getEast().crossProduct(gp.getSouth()).distance(gp.getNadir()).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getZenith().crossProduct(gp.getSouth()).distance(gp.getEast()).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getNadir().crossProduct(gp.getWest()).distance(gp.getNorth()).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(point[2], gp.getLatitude().getReal(), delta=5 * FastMath.ulp(point[2]))
            self.assertAlmostEqual(point[3], gp.getLongitude().getReal(), delta=5 * FastMath.ulp(point[3]))

    def test_equals(self):
        point = FieldGeodeticPoint(Binary64(1), Binary64(2), Binary64(3))

        self.assertEqual(point, FieldGeodeticPoint(Binary64Field.getInstance(), GeodeticPoint(1, 2, 3)))
        self.assertNotEqual(point, FieldGeodeticPoint(Binary64(0), Binary64(2), Binary64(3)))
        self.assertNotEqual(point, FieldGeodeticPoint(Binary64(1), Binary64(0), Binary64(3)))
        self.assertNotEqual(point, FieldGeodeticPoint(Binary64(1), Binary64(2), Binary64(0)))
        self.assertNotEqual(point, object())
        self.assertEqual(point.hashCode(), FieldGeodeticPoint(Binary64(1), Binary64(2), Binary64(3)).hashCode())
        self.assertNotEqual(point.hashCode(), FieldGeodeticPoint(Binary64(1), Binary64(FastMath.nextUp(2)), Binary64(3)).hashCode())

    def test_to_string(self):
        point = FieldGeodeticPoint(
            Binary64(FastMath.toRadians(30)),
            Binary64(FastMath.toRadians(60)),
            Binary64(90),
        )
        self.assertEqual("{lat: 30 deg, lon: 60 deg, alt: 90}", point.toString())

    def test_to_geodetic_point(self):
        geodetic_point = GeodeticPoint(1.0, 2.0, 3.0)
        field_geodetic_point = FieldGeodeticPoint(ComplexField.getInstance(), geodetic_point)
        actual_point = field_geodetic_point.toGeodeticPoint()
        self.assertEqual(geodetic_point.getAltitude(), actual_point.getAltitude())
        self.assertEqual(geodetic_point.getLatitude(), actual_point.getLatitude())
        self.assertEqual(geodetic_point.getLongitude(), actual_point.getLongitude())


if __name__ == '__main__':
    unittest.main()
