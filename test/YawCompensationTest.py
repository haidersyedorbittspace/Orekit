"""Python translation of org.orekit.attitudes.YawCompensationTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Line, Rotation, RotationConvention, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.attitudes import NadirPointing, YawCompensation  # noqa: E402
from org.orekit.bodies import OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory, Transform  # noqa: E402
from org.orekit.orbits import CircularOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, Propagator, SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, FieldAbsoluteDate, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import (  # noqa: E402
    AngularCoordinates,
    CartesianDerivativesFilter,
    Constants,
    IERSConventions,
    PVCoordinates,
    TimeStampedPVCoordinatesHermiteInterpolator,
)


class YawCompensationTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.date = AbsoluteDate(DateComponents(2008, 4, 7), TimeComponents.H00, TimeScalesFactory.getUTC())
        self.itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        self.circ_orbit = CircularOrbit(
            7178000.0,
            0.5e-4,
            -0.5e-4,
            math.radians(50.0),
            math.radians(270.0),
            math.radians(5.300),
            PositionAngleType.MEAN,
            FramesFactory.getEME2000(),
            self.date,
            3.9860047e14,
        )
        self.earth_shape = OneAxisEllipsoid(6378136.460, 1 / 298.257222101, self.itrf)

    def tearDown(self):
        self.date = None
        self.itrf = None
        self.circ_orbit = None
        self.earth_shape = None

    def test_target(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        yaw_compens_law = YawCompensation(self.circ_orbit.getFrame(), nadir_law)

        no_yaw_observed = nadir_law.getTargetPV(self.circ_orbit, self.date, self.itrf)
        yaw_observed = yaw_compens_law.getTargetPV(self.circ_orbit, self.date, self.itrf)
        observed_diff = PVCoordinates(yaw_observed, no_yaw_observed)

        self.assertAlmostEqual(0.0, observed_diff.getPosition().getNorm(), delta=1.0e-12)
        self.assertAlmostEqual(0.0, observed_diff.getVelocity().getNorm(), delta=1.0e-12)
        self.assertAlmostEqual(0.0, observed_diff.getAcceleration().getNorm(), delta=1.0e-12)
        self.assertEqual(nadir_law, yaw_compens_law.getUnderlyingAttitudeProvider())

    def test_sliding_derivatives(self):
        law = YawCompensation(
            self.circ_orbit.getFrame(),
            NadirPointing(self.circ_orbit.getFrame(), self.earth_shape),
        )

        sample = []
        dt = -0.1
        while dt < 0.1:
            orbit = self.circ_orbit.shiftedBy(dt)
            sample.append(law.getTargetPV(orbit, orbit.getDate(), orbit.getFrame()))
            dt += 0.01

        interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_P)
        reference = interpolator.interpolate(self.circ_orbit.getDate(), sample)
        target = law.getTargetPV(self.circ_orbit, self.circ_orbit.getDate(), self.circ_orbit.getFrame())

        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(reference.getPosition(), target.getPosition()),
            delta=1.0e-15 * reference.getPosition().getNorm(),
        )
        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(reference.getVelocity(), target.getVelocity()),
            delta=3.0e-11 * reference.getVelocity().getNorm(),
        )
        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(reference.getAcceleration(), target.getAcceleration()),
            delta=1.0e-5 * reference.getAcceleration().getNorm(),
        )

    def test_alignment(self):
        not_compensated = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        compensated = YawCompensation(self.circ_orbit.getFrame(), not_compensated)
        att0 = compensated.getAttitude(self.circ_orbit, self.circ_orbit.getDate(), self.circ_orbit.getFrame())

        sat_inert = self.circ_orbit.getPosition()
        z_inert = att0.getRotation().applyInverseTo(Vector3D.PLUS_K)
        gp = self.earth_shape.getIntersectionPoint(
            Line(sat_inert, sat_inert.add(z_inert.scalarMultiply(Constants.WGS84_EARTH_EQUATORIAL_RADIUS)), 1.0e-10),
            sat_inert,
            self.circ_orbit.getFrame(),
            self.circ_orbit.getDate(),
        )
        p_earth = PVCoordinates(self.earth_shape.transform(gp), Vector3D.ZERO, Vector3D.ZERO)

        min_y_without_compensation = math.inf
        max_y_without_compensation = -math.inf
        min_y_dot_without_compensation = math.inf
        max_y_dot_without_compensation = -math.inf
        min_y_with_compensation = math.inf
        max_y_with_compensation = -math.inf
        min_y_dot_with_compensation = math.inf
        max_y_dot_with_compensation = -math.inf

        dt = -0.2
        while dt < 0.2:
            without_compensation = self._to_spacecraft(p_earth, self.circ_orbit.shiftedBy(dt), not_compensated)
            if abs(without_compensation.getPosition().getX()) <= 1000.0:
                min_y_without_compensation = min(min_y_without_compensation, without_compensation.getPosition().getY())
                max_y_without_compensation = max(max_y_without_compensation, without_compensation.getPosition().getY())
                min_y_dot_without_compensation = min(min_y_dot_without_compensation, without_compensation.getVelocity().getY())
                max_y_dot_without_compensation = max(max_y_dot_without_compensation, without_compensation.getVelocity().getY())

            with_compensation = self._to_spacecraft(p_earth, self.circ_orbit.shiftedBy(dt), compensated)
            if abs(with_compensation.getPosition().getX()) <= 1000.0:
                min_y_with_compensation = min(min_y_with_compensation, with_compensation.getPosition().getY())
                max_y_with_compensation = max(max_y_with_compensation, with_compensation.getPosition().getY())
                min_y_dot_with_compensation = min(min_y_dot_with_compensation, with_compensation.getVelocity().getY())
                max_y_dot_with_compensation = max(max_y_dot_with_compensation, with_compensation.getVelocity().getY())

            dt += 0.002

        self.assertAlmostEqual(-55.7056, min_y_without_compensation, delta=0.0001)
        self.assertAlmostEqual(+55.7056, max_y_without_compensation, delta=0.0001)
        self.assertAlmostEqual(352.5667, min_y_dot_without_compensation, delta=0.0001)
        self.assertAlmostEqual(352.5677, max_y_dot_without_compensation, delta=0.0001)
        self.assertAlmostEqual(0.0, min_y_with_compensation, delta=0.0001)
        self.assertAlmostEqual(0.0008, max_y_with_compensation, delta=0.0001)
        self.assertAlmostEqual(-0.0101, min_y_dot_with_compensation, delta=0.0001)
        self.assertAlmostEqual(0.0102, max_y_dot_with_compensation, delta=0.0001)

    def test_compens_min_max(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        yaw_compens_law = YawCompensation(self.circ_orbit.getFrame(), nadir_law)

        duration = self.circ_orbit.getKeplerianPeriod()
        extrapolator = KeplerianPropagator(self.circ_orbit)

        delta_t = 15.0
        extrap_date = self.date
        yaw_min = 1.0e12
        lat_min = 0.0

        while extrap_date.durationFrom(self.date) < duration:
            extrap_date = extrap_date.shiftedBy(delta_t)
            extrap_orbit = extrapolator.propagate(extrap_date).getOrbit()
            extrap_pv_sat_eme2000 = extrap_orbit.getPVCoordinates()
            extrap_lat = self.earth_shape.transform(
                extrap_pv_sat_eme2000.getPosition(),
                FramesFactory.getEME2000(),
                extrap_date,
            ).getLatitude()

            yaw_angle = yaw_compens_law.getYawAngle(extrap_orbit, extrap_date, extrap_orbit.getFrame())

            if abs(yaw_angle) <= yaw_min:
                yaw_min = abs(yaw_angle)
                lat_min = extrap_lat

            if abs(extrap_lat) < math.radians(2.0) and extrap_pv_sat_eme2000.getVelocity().getZ() >= 0.0:
                self.assertAlmostEqual(-3.206, math.degrees(yaw_angle), delta=0.003)

            if extrap_lat > math.radians(50.15):
                self.assertAlmostEqual(0.0, math.degrees(yaw_angle), delta=0.15)

            if abs(extrap_lat) < math.radians(2.0) and extrap_pv_sat_eme2000.getVelocity().getZ() <= 0.0:
                self.assertAlmostEqual(3.206, math.degrees(yaw_angle), delta=0.003)

            if extrap_lat < math.radians(-50.15):
                self.assertAlmostEqual(0.0, math.degrees(yaw_angle), delta=0.15)

        self.assertAlmostEqual(0.0, math.degrees(yaw_min), delta=0.004)
        self.assertAlmostEqual(50.0, math.degrees(lat_min), delta=0.22)

    def test_compens_axis(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        yaw_compens_law = YawCompensation(self.circ_orbit.getFrame(), nadir_law)

        rot_no_yaw = nadir_law.getAttitude(self.circ_orbit, self.date, self.circ_orbit.getFrame()).getRotation()
        rot_yaw = yaw_compens_law.getAttitude(self.circ_orbit, self.date, self.circ_orbit.getFrame()).getRotation()

        self._check_field(
            Binary64Field.getInstance(),
            yaw_compens_law,
            self.circ_orbit,
            self.circ_orbit.getDate(),
            self.circ_orbit.getFrame(),
        )

        compo_rot = rot_yaw.compose(rot_no_yaw.revert(), RotationConvention.VECTOR_OPERATOR)
        yaw_axis = compo_rot.getAxis(RotationConvention.VECTOR_OPERATOR)
        self.assertAlmostEqual(0.0, yaw_axis.subtract(Vector3D.PLUS_K).getNorm(), delta=1.0e-12)

    def test_spin(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        law = YawCompensation(self.circ_orbit.getFrame(), nadir_law)

        orbit = KeplerianOrbit(
            7178000.0,
            1.0e-4,
            math.radians(50.0),
            math.radians(10.0),
            math.radians(20.0),
            math.radians(30.0),
            PositionAngleType.MEAN,
            FramesFactory.getEME2000(),
            self.date.shiftedBy(-300.0),
            3.986004415e14,
        )

        propagator = KeplerianPropagator(orbit, law)
        h = 0.01
        s_minus = propagator.propagate(self.date.shiftedBy(-h))
        s0 = propagator.propagate(self.date)
        s_plus = propagator.propagate(self.date.shiftedBy(h))

        error_angle_minus = Rotation.distance(
            s_minus.shiftedBy(h).getAttitude().getRotation(),
            s0.getAttitude().getRotation(),
        )
        evolution_angle_minus = Rotation.distance(
            s_minus.getAttitude().getRotation(),
            s0.getAttitude().getRotation(),
        )
        self.assertAlmostEqual(0.0, error_angle_minus, delta=8.5e-6 * evolution_angle_minus)

        error_angle_plus = Rotation.distance(
            s0.getAttitude().getRotation(),
            s_plus.shiftedBy(-h).getAttitude().getRotation(),
        )
        evolution_angle_plus = Rotation.distance(
            s0.getAttitude().getRotation(),
            s_plus.getAttitude().getRotation(),
        )
        self.assertAlmostEqual(0.0, error_angle_plus, delta=2.0e-5 * evolution_angle_plus)

        spin0 = s0.getAttitude().getSpin()
        reference = AngularCoordinates.estimateRate(
            s_minus.getAttitude().getRotation(),
            s_plus.getAttitude().getRotation(),
            2 * h,
        )
        self.assertGreater(spin0.getNorm(), 1.0e-3)
        self.assertAlmostEqual(0.0, spin0.subtract(reference).getNorm(), delta=2.0e-8)

    def _to_spacecraft(self, ground_point, orbit, attitude_provider):
        state = SpacecraftState(orbit, attitude_provider.getAttitude(orbit, orbit.getDate(), orbit.getFrame()))
        earth_to_sc = Transform(
            orbit.getDate(),
            self.earth_shape.getBodyFrame().getTransformTo(orbit.getFrame(), orbit.getDate()),
            state.toTransform(),
        )
        return earth_to_sc.transformPVCoordinates(ground_point)

    def _check_field(self, field, provider, orbit, date, frame):
        attitude_d = provider.getAttitude(orbit, date, frame)
        orbit_f = FieldSpacecraftState(field, SpacecraftState(orbit)).getOrbit()
        date_f = FieldAbsoluteDate(field, date)
        attitude_f = provider.getAttitude(orbit_f, date_f, frame)

        self.assertAlmostEqual(
            0.0,
            Rotation.distance(attitude_d.getRotation(), attitude_f.getRotation().toRotation()),
            delta=2.0e-13,
        )
        self.assertAlmostEqual(0.0, Vector3D.distance(attitude_d.getSpin(), attitude_f.getSpin().toVector3D()), delta=2.0e-11)
        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(attitude_d.getRotationAcceleration(), attitude_f.getRotationAcceleration().toVector3D()),
            delta=2.0e-13,
        )

        pv_d = provider.getTargetPV(orbit, date, frame)
        pv_f = provider.getTargetPV(orbit_f, date_f, frame)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getPosition(), pv_f.getPosition().toVector3D()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getVelocity(), pv_f.getVelocity().toVector3D()), delta=9.0e-9)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getAcceleration(), pv_f.getAcceleration().toVector3D()), delta=8.0e-7)
        self.assertAlmostEqual(
            provider.getYawAngle(orbit, date, frame),
            provider.getYawAngle(orbit_f, date_f, frame).getReal(),
            delta=1.0e-12,
        )


if __name__ == '__main__':
    unittest.main()
