"""Python translation of org.orekit.bodies.FieldEllipseTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import FieldVector3D, Vector3D  # noqa: E402
from org.hipparchus.geometry.euclidean.twod import FieldVector2D  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.bodies import FieldEllipse, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import (  # noqa: E402
    CartesianDerivativesFilter,
    Constants,
    IERSConventions,
    TimeStampedFieldPVCoordinates,
    TimeStampedFieldPVCoordinatesHermiteInterpolator,
)


class FieldEllipseTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_meridian_shape(self):
        self._do_test_meridian_shape(Binary64Field.getInstance())

    def test_equatorial_shape(self):
        self._do_test_equatorial_shape(Binary64Field.getInstance())

    def test_projection_derivatives(self):
        self._do_test_projection_derivatives(Binary64Field.getInstance())

    def test_min_radius_of_curvature(self):
        self._do_test_min_radius_of_curvature(Binary64Field.getInstance())

    def test_max_radius_of_curvature(self):
        self._do_test_max_radius_of_curvature(Binary64Field.getInstance())

    def test_flat_ellipse(self):
        self._do_test_flat_ellipse(Binary64Field.getInstance())

    def _do_test_meridian_shape(self, field):
        model = OneAxisEllipsoid(
            Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
            Constants.WGS84_EARTH_FLATTENING,
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
        )
        ellipse = model.getPlaneSection(
            FieldVector3D(field, Vector3D(Constants.WGS84_EARTH_EQUATORIAL_RADIUS, 0, 0)),
            FieldVector3D.getPlusJ(field),
        )
        self.assertAlmostEqual(
            Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
            ellipse.getA().getReal(),
            delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
        )
        self.assertAlmostEqual(
            Constants.WGS84_EARTH_EQUATORIAL_RADIUS * (1 - Constants.WGS84_EARTH_FLATTENING),
            ellipse.getB().getReal(),
            delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
        )
        self.assertAlmostEqual(0.5 * math.pi, FieldVector3D.angle(Vector3D.PLUS_J, ellipse.getU()).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(0.5 * math.pi, FieldVector3D.angle(Vector3D.PLUS_K, ellipse.getU()).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(0.5 * math.pi, FieldVector3D.angle(Vector3D.PLUS_I, ellipse.getV()).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(0.5 * math.pi, FieldVector3D.angle(Vector3D.PLUS_J, ellipse.getV()).getReal(), delta=1.0e-15)

    def _do_test_equatorial_shape(self, field):
        model = OneAxisEllipsoid(
            Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
            Constants.WGS84_EARTH_FLATTENING,
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
        )
        ellipse = model.getPlaneSection(
            FieldVector3D(field, Vector3D(Constants.WGS84_EARTH_EQUATORIAL_RADIUS, 0, 0)),
            FieldVector3D.getPlusK(field),
        )
        self.assertAlmostEqual(Constants.WGS84_EARTH_EQUATORIAL_RADIUS, ellipse.getA().getReal(), delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS)
        self.assertAlmostEqual(Constants.WGS84_EARTH_EQUATORIAL_RADIUS, ellipse.getB().getReal(), delta=1.0e-15 * Constants.WGS84_EARTH_EQUATORIAL_RADIUS)

    def _do_test_projection_derivatives(self, field):
        zero = field.getZero()
        ellipse = FieldEllipse(
            FieldVector3D.getZero(field),
            FieldVector3D.getPlusI(field),
            FieldVector3D.getPlusJ(field),
            zero.newInstance(6.4e6),
            zero.newInstance(6.3e6),
            FramesFactory.getGCRF(),
        )
        linear_motion = TimeStampedFieldPVCoordinates(
            FieldAbsoluteDate.getJ2000Epoch(field),
            FieldVector3D(zero.newInstance(7.0e6), zero.newInstance(5.0e6), zero),
            FieldVector3D(zero.newInstance(3.0e3), zero.newInstance(4.0e3), zero),
            FieldVector3D.getZero(field),
        )
        g0 = ellipse.projectToEllipse(linear_motion)
        sample = []
        dt = -0.25
        while dt <= 0.25:
            sample.append(ellipse.projectToEllipse(linear_motion.shiftedBy(dt)))
            dt += 0.125

        interpolator = TimeStampedFieldPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_P)
        ref = interpolator.interpolate(g0.getDate(), sample)
        self.assertAlmostEqual(
            0.0,
            FieldVector3D.distance(g0.getPosition(), ref.getPosition()).divide(ref.getPosition().getNorm()).getReal(),
            delta=1.0e-15,
        )
        self.assertAlmostEqual(
            0.0,
            FieldVector3D.distance(g0.getVelocity(), ref.getVelocity()).divide(ref.getVelocity().getNorm()).getReal(),
            delta=6.0e-12,
        )
        self.assertAlmostEqual(
            0.0,
            FieldVector3D.distance(g0.getAcceleration(), ref.getAcceleration()).divide(ref.getAcceleration().getNorm()).getReal(),
            delta=8.0e-8,
        )

    def _do_test_min_radius_of_curvature(self, field):
        zero = field.getZero()
        a = 100.0
        b = 50.0
        ellipse = FieldEllipse(
            FieldVector3D.getZero(field),
            FieldVector3D.getPlusI(field),
            FieldVector3D.getPlusJ(field),
            zero.newInstance(a),
            zero.newInstance(b),
            FramesFactory.getGCRF(),
        )
        point = FieldVector2D(zero.newInstance(10 * a), zero)
        self.assertAlmostEqual(
            b * b / a,
            FieldVector2D.distance(ellipse.projectToEllipse(point), ellipse.getCenterOfCurvature(point)).getReal(),
            delta=1.0e-15,
        )

    def _do_test_max_radius_of_curvature(self, field):
        zero = field.getZero()
        a = 100.0
        b = 50.0
        ellipse = FieldEllipse(
            FieldVector3D.getZero(field),
            FieldVector3D.getPlusI(field),
            FieldVector3D.getPlusJ(field),
            zero.newInstance(a),
            zero.newInstance(b),
            FramesFactory.getGCRF(),
        )
        point = FieldVector2D(zero, zero.newInstance(10 * b))
        self.assertAlmostEqual(
            a * a / b,
            FieldVector2D.distance(ellipse.projectToEllipse(point), ellipse.getCenterOfCurvature(point)).getReal(),
            delta=1.0e-15,
        )

    def _do_test_flat_ellipse(self, field):
        zero = field.getZero()
        a = 0.839
        b = 0.176
        ellipse = FieldEllipse(
            FieldVector3D.getZero(field),
            FieldVector3D.getPlusI(field),
            FieldVector3D.getPlusJ(field),
            zero.newInstance(a),
            zero.newInstance(b),
            FramesFactory.getGCRF(),
        )
        close = ellipse.projectToEllipse(FieldVector2D(zero.newInstance(2.0), zero.newInstance(4.0)))
        self.assertAlmostEqual(
            1.0,
            close.getX().multiply(close.getX()).divide(a * a).add(close.getY().multiply(close.getY()).divide(b * b)).getReal(),
            delta=1.0e-15,
        )


if __name__ == '__main__':
    unittest.main()
