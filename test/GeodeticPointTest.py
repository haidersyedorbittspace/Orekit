# Python version translated from Java by Claude
# Original: org.orekit.bodies.GeodeticPointTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import GeodeticPoint  # noqa: E402


class GeodeticPointTest(unittest.TestCase):

    def test_geodetic_point_angle_normalization(self):
        point = GeodeticPoint(math.radians(135.0),
                              math.radians(90.0 - 360.0), 0.0)

        self.assertAlmostEqual(math.radians(45.0), point.getLatitude(), delta=0.0)
        self.assertAlmostEqual(math.radians(-90.0), point.getLongitude(), delta=0.0)

        self.assertAlmostEqual(0.0, Vector3D.distance(point.getEast(), Vector3D.PLUS_I), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getNorth(), Vector3D(0.50 * math.pi, 0.25 * math.pi)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getWest(), Vector3D.MINUS_I), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getSouth(), Vector3D(-0.50 * math.pi, -0.25 * math.pi)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getZenith(), Vector3D(-0.50 * math.pi, 0.25 * math.pi)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(point.getNadir(), Vector3D(0.50 * math.pi, -0.25 * math.pi)), delta=1.0e-15)

    def test_geodetic_point(self):
        pi = math.pi
        points = [
            # input lat, input lon, expected lat, expected lon
            [pi / 6,      pi / 6,       pi / 6,       pi / 6],
            [4 * pi / 6,  4 * pi / 6,   pi / 3,      -pi / 3],
            [7 * pi / 6,  7 * pi / 6,  -pi / 6,       pi / 6],
            [-pi / 6,    -pi / 6,       -pi / 6,      -pi / 6],
            [-4 * pi / 6, -4 * pi / 6, -pi / 3,       pi / 3],
            [-pi / 6,    -4 * pi / 3,  -pi / 6,  2 * pi / 3],
        ]

        for point in points:
            gp = GeodeticPoint(point[0], point[1], 0.0)
            self.assertAlmostEqual(0.0, gp.getEast().crossProduct(gp.getNorth()).distance(gp.getZenith()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getNorth().crossProduct(gp.getWest()).distance(gp.getZenith()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getSouth().crossProduct(gp.getWest()).distance(gp.getNadir()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getEast().crossProduct(gp.getSouth()).distance(gp.getNadir()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getZenith().crossProduct(gp.getSouth()).distance(gp.getEast()), delta=1.0e-15)
            self.assertAlmostEqual(0.0, gp.getNadir().crossProduct(gp.getWest()).distance(gp.getNorth()), delta=1.0e-15)

            self.assertAlmostEqual(point[2], gp.getLatitude(), delta=5 * math.ulp(point[2]))
            self.assertAlmostEqual(point[3], gp.getLongitude(), delta=5 * math.ulp(point[3]))

    def test_equals(self):
        point = GeodeticPoint(1.0, 2.0, 3.0)

        self.assertEqual(point, GeodeticPoint(1.0, 2.0, 3.0))
        self.assertNotEqual(point, GeodeticPoint(0.0, 2.0, 3.0))
        self.assertNotEqual(point, GeodeticPoint(1.0, 0.0, 3.0))
        self.assertNotEqual(point, GeodeticPoint(1.0, 2.0, 0.0))
        self.assertEqual(point.hashCode(), GeodeticPoint(1.0, 2.0, 3.0).hashCode())
        self.assertNotEqual(point.hashCode(), GeodeticPoint(1.0, math.nextafter(2.0, float('inf')), 3.0).hashCode())

    def test_to_string(self):
        point = GeodeticPoint(math.radians(30.0), math.radians(60.0), 90.0)
        actual = point.toString()
        self.assertEqual("{lat: 30 deg, lon: 60 deg, alt: 90}", actual)


if __name__ == '__main__':
    unittest.main()
