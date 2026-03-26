import math
import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import Ellipsoid  # noqa: E402
from org.orekit.frames import FramesFactory, Predefined  # noqa: E402
from org.orekit.models.earth import ReferenceEllipsoid  # noqa: E402


def check_principal_axes(test_case, ps, expected_u, expected_v):
    if Vector3D.dotProduct(expected_u, ps.getU()) >= 0:
        test_case.assertAlmostEqual(0.0, Vector3D.distance(expected_u, ps.getU()), delta=1.0e-15)
        test_case.assertAlmostEqual(0.0, Vector3D.distance(expected_v, ps.getV()), delta=1.0e-15)
    else:
        test_case.assertAlmostEqual(0.0, Vector3D.distance(expected_u.negate(), ps.getU()), delta=1.0e-15)
        test_case.assertAlmostEqual(0.0, Vector3D.distance(expected_v.negate(), ps.getV()), delta=1.0e-15)


def error_on_ellipsoid(ps, ellipsoid):
    max_err = 0.0
    theta = 0.0
    while theta < 2 * math.pi:
        p = ps.pointAt(theta)
        xoa = p.getX() / ellipsoid.getA()
        yob = p.getY() / ellipsoid.getB()
        zoc = p.getZ() / ellipsoid.getC()
        err = abs(xoa * xoa + yob * yob + zoc * zoc - 1.0)
        max_err = max(max_err, err)
        theta += 0.1
    return max_err


def error_on_plane(ps, plane_point, plane_normal):
    max_err = 0.0
    theta = 0.0
    while theta < 2 * math.pi:
        p = ps.pointAt(theta)
        err = abs(Vector3D.dotProduct(p.subtract(plane_point).normalize(), plane_normal))
        max_err = max(max_err, err)
        theta += 0.1
    return max_err


class EllipsoidTest(unittest.TestCase):

    def test_getters(self):
        ellipsoid = Ellipsoid(FramesFactory.getEME2000(), 1.0, 2.0, 3.0)
        self.assertEqual(Predefined.EME2000,
                         ellipsoid.getFrame().getFactoryKey())
        self.assertAlmostEqual(1.0, ellipsoid.getA(), delta=1.0e-15)
        self.assertAlmostEqual(2.0, ellipsoid.getB(), delta=1.0e-15)
        self.assertAlmostEqual(3.0, ellipsoid.getC(), delta=1.0e-15)

    def test_principal_planes_intersections(self):
        ellipsoid = Ellipsoid(FramesFactory.getEME2000(), 1.0, 2.0, 3.0)

        xy = ellipsoid.getPlaneSection(Vector3D.ZERO, Vector3D.PLUS_K)
        self.assertAlmostEqual(0.0, Vector3D.distance(Vector3D.ZERO, xy.getCenter()), delta=1.0e-15)
        check_principal_axes(self, xy, Vector3D.PLUS_J, Vector3D.MINUS_I)
        self.assertAlmostEqual(2.0, xy.getA(), delta=1.0e-15)
        self.assertAlmostEqual(1.0, xy.getB(), delta=1.0e-15)
        self.assertEqual(xy.getFrame(), ellipsoid.getFrame())
        self.assertAlmostEqual(0.0, error_on_ellipsoid(xy, ellipsoid), delta=1.0e-15)
        self.assertAlmostEqual(0.0, error_on_plane(xy, Vector3D.ZERO, Vector3D.PLUS_K), delta=1.0e-15)

        yz = ellipsoid.getPlaneSection(Vector3D.ZERO, Vector3D.PLUS_I)
        self.assertAlmostEqual(0.0, Vector3D.distance(Vector3D.ZERO, yz.getCenter()), delta=1.0e-15)
        check_principal_axes(self, yz, Vector3D.PLUS_K, Vector3D.MINUS_J)
        self.assertAlmostEqual(3.0, yz.getA(), delta=1.0e-15)
        self.assertAlmostEqual(2.0, yz.getB(), delta=1.0e-15)
        self.assertEqual(yz.getFrame(), ellipsoid.getFrame())
        self.assertAlmostEqual(0.0, error_on_ellipsoid(yz, ellipsoid), delta=1.0e-15)
        self.assertAlmostEqual(0.0, error_on_plane(yz, Vector3D.ZERO, Vector3D.PLUS_I), delta=1.0e-15)

        zx = ellipsoid.getPlaneSection(Vector3D.ZERO, Vector3D.PLUS_J)
        self.assertAlmostEqual(0.0, Vector3D.distance(Vector3D.ZERO, zx.getCenter()), delta=1.0e-15)
        check_principal_axes(self, zx, Vector3D.PLUS_K, Vector3D.PLUS_I)
        self.assertAlmostEqual(3.0, zx.getA(), delta=1.0e-15)
        self.assertAlmostEqual(1.0, zx.getB(), delta=1.0e-15)
        self.assertEqual(zx.getFrame(), ellipsoid.getFrame())
        self.assertAlmostEqual(0.0, error_on_ellipsoid(zx, ellipsoid), delta=1.0e-15)
        self.assertAlmostEqual(0.0, error_on_plane(zx, Vector3D.ZERO, Vector3D.PLUS_J), delta=1.0e-15)

    def test_no_intersections(self):
        ellipsoid = Ellipsoid(FramesFactory.getEME2000(), 1.0, 2.0, 3.0)
        ps = ellipsoid.getPlaneSection(Vector3D(0.0, 0.0, 4.0), Vector3D.PLUS_K)
        self.assertIsNone(ps)

    def test_single_point(self):
        ellipsoid = Ellipsoid(FramesFactory.getEME2000(), 1.0, 2.0, 3.0)
        ps = ellipsoid.getPlaneSection(Vector3D(0.0, 0.0, 3.0), Vector3D.PLUS_K)
        self.assertAlmostEqual(0.0, Vector3D.distance(Vector3D(0.0, 0.0, 3.0), ps.getCenter()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, ps.getA(), delta=1.0e-15)
        self.assertAlmostEqual(0.0, ps.getB(), delta=1.0e-15)

    def test_point_on_limb_wgs84(self):
        observer = Vector3D(5621586.021199942, -4496118.751975084, 0.000000008)
        outside = Vector3D(69159195202.69193, 123014642034.89732, -44866184753.460625)
        ellipsoid = ReferenceEllipsoid.getWgs84(None)

        actual = ellipsoid.pointOnLimb(observer, outside)
        self.assertFalse(float('nan') == actual.getX())

        scaled_x = actual.getX() / ellipsoid.getA()
        scaled_y = actual.getY() / ellipsoid.getB()
        scaled_z = actual.getZ() / ellipsoid.getC()
        self.assertAlmostEqual(
            1.0, scaled_x * scaled_x + scaled_y * scaled_y + scaled_z * scaled_z, delta=9e-11)


if __name__ == '__main__':
    unittest.main()
