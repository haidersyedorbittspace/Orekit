# Python version translated from Java by Claude
# Original: org.orekit.bodies.EllipseTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.geometry.euclidean.twod import Vector2D  # noqa: E402
from org.orekit.bodies import Ellipse, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import (CartesianDerivativesFilter, Constants, IERSConventions,  # noqa: E402
                               TimeStampedPVCoordinates,  # noqa: E402
                               TimeStampedPVCoordinatesHermiteInterpolator)  # noqa: E402


class EllipseTest(unittest.TestCase):

    def test_meridian_shape(self):
        model = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))
        e = model.getPlaneSection(Vector3D(Constants.WGS84_EARTH_EQUATORIAL_RADIUS, 0.0, 0.0),
                                  Vector3D.PLUS_J)
        self.assertAlmostEqual(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                               e.getA(),
                               delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS)
        self.assertAlmostEqual(Constants.WGS84_EARTH_EQUATORIAL_RADIUS * (1 - Constants.WGS84_EARTH_FLATTENING),
                               e.getB(),
                               delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS)
        self.assertAlmostEqual(math.pi / 2, Vector3D.angle(Vector3D.PLUS_J, e.getU()), delta=1.0e-15)
        self.assertAlmostEqual(math.pi / 2, Vector3D.angle(Vector3D.PLUS_K, e.getU()), delta=1.0e-15)
        self.assertAlmostEqual(math.pi / 2, Vector3D.angle(Vector3D.PLUS_I, e.getV()), delta=1.0e-15)
        self.assertAlmostEqual(math.pi / 2, Vector3D.angle(Vector3D.PLUS_J, e.getV()), delta=1.0e-15)

    def test_equatorial_shape(self):
        model = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))
        e = model.getPlaneSection(Vector3D(Constants.WGS84_EARTH_EQUATORIAL_RADIUS, 0.0, 0.0),
                                  Vector3D.PLUS_K)
        self.assertAlmostEqual(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                               e.getA(),
                               delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS)
        self.assertAlmostEqual(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                               e.getB(),
                               delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS)

    def test_projection_derivatives(self):
        e = Ellipse(Vector3D.ZERO, Vector3D.PLUS_I, Vector3D.PLUS_J,
                    6.4e6, 6.3e6, FramesFactory.getGCRF())
        linear_motion = TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH,
                                                 Vector3D(7.0e6, 5.0e6, 0.0),
                                                 Vector3D(3.0e3, 4.0e3, 0.0),
                                                 Vector3D.ZERO)
        g0 = e.projectToEllipse(linear_motion)
        sample = []
        dt = -0.25
        while dt <= 0.25:
            sample.append(e.projectToEllipse(linear_motion.shiftedBy(dt)))
            dt += 0.125

        interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample),
                                                                   CartesianDerivativesFilter.USE_P)
        ref = interpolator.interpolate(g0.getDate(), sample)
        self.assertAlmostEqual(0.0,
                               Vector3D.distance(g0.getPosition(), ref.getPosition()) / ref.getPosition().getNorm(),
                               delta=1.0e-15)
        self.assertAlmostEqual(0.0,
                               Vector3D.distance(g0.getVelocity(), ref.getVelocity()) / ref.getVelocity().getNorm(),
                               delta=6.0e-12)
        self.assertAlmostEqual(0.0,
                               Vector3D.distance(g0.getAcceleration(), ref.getAcceleration()) / ref.getAcceleration().getNorm(),
                               delta=8.0e-8)

    def test_min_radius_of_curvature(self):
        a = 100.0
        b =  50.0
        e = Ellipse(Vector3D.ZERO, Vector3D.PLUS_I, Vector3D.PLUS_J,
                    a, b, FramesFactory.getGCRF())
        point = Vector2D(10 * a, 0.0)
        self.assertAlmostEqual(b * b / a,
                               Vector2D.distance(e.projectToEllipse(point), e.getCenterOfCurvature(point)),
                               delta=1.0e-15)

    def test_max_radius_of_curvature(self):
        a = 100.0
        b =  50.0
        e = Ellipse(Vector3D.ZERO, Vector3D.PLUS_I, Vector3D.PLUS_J,
                    a, b, FramesFactory.getGCRF())
        point = Vector2D(0.0, 10 * b)
        self.assertAlmostEqual(a * a / b,
                               Vector2D.distance(e.projectToEllipse(point), e.getCenterOfCurvature(point)),
                               delta=1.0e-15)

    def test_flat_ellipse(self):
        a = 0.839
        b = 0.176
        ellipse = Ellipse(Vector3D.ZERO, Vector3D.PLUS_I, Vector3D.PLUS_J,
                          a, b, FramesFactory.getGCRF())
        close = ellipse.projectToEllipse(Vector2D(2.0, 4.0))
        self.assertAlmostEqual(1.0,
                               close.getX() * close.getX() / (a * a) + close.getY() * close.getY() / (b * b),
                               delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
