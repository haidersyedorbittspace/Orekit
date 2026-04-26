"""Python translation of org.orekit.attitudes.LofOffsetTest."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import GradientField  # noqa: E402
from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import (  # noqa: E402
    Rotation,
    RotationConvention,
    RotationOrder,
    Vector3D,
)
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.attitudes import LofOffset, LofOffsetPointing, TargetPointing  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory, LOFType  # noqa: E402
from org.orekit.orbits import CircularOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.time import (  # noqa: E402
    AbsoluteDate,
    DateComponents,
    FieldAbsoluteDate,
    TimeComponents,
    TimeScalesFactory,
)
from org.orekit.utils import AngularCoordinates, IERSConventions  # noqa: E402


EPSILON_ANGLE = 1.0e-10


class LofOffsetTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

        self.date = AbsoluteDate(DateComponents(2008, 4, 7),
                                 TimeComponents.H00,
                                 TimeScalesFactory.getUTC())
        self.mu = 3.9860047e14
        self.itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        self.earth_spheric = OneAxisEllipsoid(6378136.460, 0.0, self.itrf)
        self.orbit = CircularOrbit(7178000.0, 0.5e-8, -0.5e-8,
                                   math.radians(50.0), math.radians(150.0),
                                   math.radians(5.300), PositionAngleType.MEAN,
                                   FramesFactory.getEME2000(), self.date, self.mu)
        self.pv_sat_eme2000 = self.orbit.getPVCoordinates()

    def test_getters(self):
        expected_rotation = Rotation(
            RotationOrder.XYZ,
            RotationConvention.VECTOR_OPERATOR,
            0.0,
            0.0,
            0.0,
        ).revert()
        lof_offset = LofOffset(self.orbit.getFrame(), LOFType.LVLH_CCSDS)

        self.assertEqual(LOFType.LVLH_CCSDS, lof_offset.getLof())
        self.assertEqual(self.orbit.getFrame(), lof_offset.getInertialFrame())
        self.assertEqual(expected_rotation.getAngle(), lof_offset.getOffset().getAngle())

    def test_zero(self):
        lof_aligned_law = LofOffset(self.orbit.getFrame(), LOFType.LVLH_CCSDS)
        lof_offset_rot = lof_aligned_law.getAttitude(
            self.orbit, self.date, self.orbit.getFrame()
        ).getRotation()

        momentum_eme2000 = self.pv_sat_eme2000.getMomentum()
        momentum_lof = lof_offset_rot.applyTo(momentum_eme2000)
        cosinus = math.cos(Vector3D.dotProduct(momentum_lof, Vector3D.PLUS_K))
        self.assertAlmostEqual(1.0, cosinus, delta=EPSILON_ANGLE)

    def test_offset(self):
        circ = CircularOrbit(7178000.0, 0.5e-4, -0.5e-4,
                             math.radians(0.0), math.radians(270.0),
                             math.radians(5.300), PositionAngleType.MEAN,
                             FramesFactory.getEME2000(), self.date, self.mu)

        earth_shape = OneAxisEllipsoid(6378136.460, 1.0 / 298.257222101, self.itrf)
        geo_target_itrf = GeodeticPoint(math.radians(43.36), math.radians(1.26), 600.0)

        target_law = TargetPointing(circ.getFrame(), geo_target_itrf, earth_shape)
        target_rot = target_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()

        lof_aligned_law = LofOffset(self.orbit.getFrame(), LOFType.LVLH_CCSDS)
        lof_aligned_rot = lof_aligned_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()

        roll_pitch_yaw = target_rot.compose(
            lof_aligned_rot.revert(),
            RotationConvention.VECTOR_OPERATOR,
        ).revert()
        angles = roll_pitch_yaw.getAngles(RotationOrder.ZYX, RotationConvention.VECTOR_OPERATOR)
        yaw = angles[0]
        pitch = angles[1]
        roll = angles[2]

        lof_offset_law = LofOffset(
            self.orbit.getFrame(),
            LOFType.LVLH_CCSDS,
            RotationOrder.ZYX,
            yaw,
            pitch,
            roll,
        )
        lof_offset_rot = lof_offset_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()

        angle_compo = target_rot.composeInverse(
            lof_offset_rot,
            RotationConvention.VECTOR_OPERATOR,
        ).getAngle()
        self.assertAlmostEqual(0.0, angle_compo, delta=EPSILON_ANGLE)

    def test_target(self):
        target_def = GeodeticPoint(math.radians(5.0), math.radians(-40.0), 0.0)
        target_law = TargetPointing(self.orbit.getFrame(), target_def, self.earth_spheric)

        lof_aligned_law = LofOffset(self.orbit.getFrame(), LOFType.LVLH_CCSDS)
        lof_aligned_rot = lof_aligned_law.getAttitude(
            self.orbit, self.date, self.orbit.getFrame()
        ).getRotation()
        target_attitude = target_law.getAttitude(self.orbit, self.date, self.orbit.getFrame())
        roll_pitch_yaw = target_attitude.getRotation().compose(
            lof_aligned_rot.revert(),
            RotationConvention.VECTOR_OPERATOR,
        ).revert()
        angles = roll_pitch_yaw.getAngles(RotationOrder.ZYX, RotationConvention.VECTOR_OPERATOR)
        yaw = angles[0]
        pitch = angles[1]
        roll = angles[2]

        lof_offset_law = LofOffset(
            self.orbit.getFrame(),
            LOFType.LVLH_CCSDS,
            RotationOrder.ZYX,
            yaw,
            pitch,
            roll,
        )
        lof_offset_pt_law = LofOffsetPointing(
            self.orbit.getFrame(), self.earth_spheric, lof_offset_law, Vector3D.PLUS_K
        )

        p_target_res = lof_offset_pt_law.getTargetPV(
            self.orbit, self.date, self.earth_spheric.getBodyFrame()
        ).getPosition()
        target_res = self.earth_spheric.transform(
            p_target_res, self.earth_spheric.getBodyFrame(), self.date
        )

        self.assertAlmostEqual(target_def.getLongitude(), target_res.getLongitude(), delta=EPSILON_ANGLE)
        self.assertAlmostEqual(target_def.getLatitude(), target_res.getLatitude(), delta=EPSILON_ANGLE)

    def test_spin(self):
        law = LofOffset(
            self.orbit.getFrame(),
            LOFType.LVLH_CCSDS,
            RotationOrder.XYX,
            0.1,
            0.2,
            0.3,
        )

        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getUTC())
        orbit = KeplerianOrbit(7178000.0, 1.0e-4, math.radians(50.0),
                               math.radians(10.0), math.radians(20.0),
                               math.radians(30.0), PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), date, 3.986004415e14)

        propagator = KeplerianPropagator(orbit, law)
        h = 0.01
        s_minus = propagator.propagate(date.shiftedBy(-h))
        s0 = propagator.propagate(date)
        s_plus = propagator.propagate(date.shiftedBy(h))

        error_angle_minus = Rotation.distance(
            s_minus.shiftedBy(h).getAttitude().getRotation(),
            s0.getAttitude().getRotation(),
        )
        evolution_angle_minus = Rotation.distance(
            s_minus.getAttitude().getRotation(),
            s0.getAttitude().getRotation(),
        )
        self.assertAlmostEqual(0.0, error_angle_minus, delta=1.0e-6 * evolution_angle_minus)

        error_angle_plus = Rotation.distance(
            s0.getAttitude().getRotation(),
            s_plus.shiftedBy(-h).getAttitude().getRotation(),
        )
        evolution_angle_plus = Rotation.distance(
            s0.getAttitude().getRotation(),
            s_plus.getAttitude().getRotation(),
        )
        self.assertAlmostEqual(0.0, error_angle_plus, delta=1.0e-6 * evolution_angle_plus)

        spin0 = s0.getAttitude().getSpin()
        reference = AngularCoordinates.estimateRate(
            s_minus.getAttitude().getRotation(),
            s_plus.getAttitude().getRotation(),
            2.0 * h,
        )
        self.assertAlmostEqual(0.0, spin0.subtract(reference).getNorm(), delta=1.0e-10)

    def test_angles_sign(self):
        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getUTC())
        orbit = KeplerianOrbit(7178000.0, 1.0e-8, math.radians(50.0),
                               math.radians(10.0), math.radians(20.0),
                               math.radians(0.0), PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), date, 3.986004415e14)

        alpha = 0.1
        cos = math.cos(alpha)
        sin = math.sin(alpha)

        attitude = LofOffset(
            orbit.getFrame(), LOFType.LVLH_CCSDS, RotationOrder.XYZ, alpha, 0.0, 0.0
        ).getAttitude(orbit, date, orbit.getFrame())
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_I, 1.0, 0.0, 0.0, 1.0e-8)
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_J, 0.0, cos, sin, 1.0e-8)
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_K, 0.0, -sin, cos, 1.0e-8)

        attitude = LofOffset(
            orbit.getFrame(), LOFType.LVLH_CCSDS, RotationOrder.XYZ, 0.0, alpha, 0.0
        ).getAttitude(orbit, date, orbit.getFrame())
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_I, cos, 0.0, -sin, 1.0e-8)
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_J, 0.0, 1.0, 0.0, 1.0e-8)
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_K, sin, 0.0, cos, 1.0e-8)

        attitude = LofOffset(
            orbit.getFrame(), LOFType.LVLH_CCSDS, RotationOrder.XYZ, 0.0, 0.0, alpha
        ).getAttitude(orbit, date, orbit.getFrame())
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_I, cos, sin, 0.0, 1.0e-8)
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_J, -sin, cos, 0.0, 1.0e-8)
        self.check_sat_vector(orbit, attitude, Vector3D.PLUS_K, 0.0, 0.0, 1.0, 1.0e-8)

    def test_retrieve_angles(self):
        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getUTC())
        orbit = KeplerianOrbit(7178000.0, 1.0e-4, math.radians(50.0),
                               math.radians(10.0), math.radians(20.0),
                               math.radians(30.0), PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), date, 3.986004415e14)

        order = RotationOrder.ZXY
        alpha1 = 0.123
        alpha2 = 0.456
        alpha3 = 0.789
        law = LofOffset(orbit.getFrame(), LOFType.LVLH_CCSDS, order, alpha1, alpha2, alpha3)
        offset_att = law.getAttitude(orbit, date, orbit.getFrame()).getRotation()
        aligned_att = LofOffset(
            orbit.getFrame(), LOFType.LVLH_CCSDS
        ).getAttitude(orbit, date, orbit.getFrame()).getRotation()
        offset_proper = offset_att.compose(aligned_att.revert(), RotationConvention.VECTOR_OPERATOR)
        angles_v = offset_proper.revert().getAngles(order, RotationConvention.VECTOR_OPERATOR)
        self.assertAlmostEqual(alpha1, angles_v[0], delta=1.0e-11)
        self.assertAlmostEqual(alpha2, angles_v[1], delta=1.0e-11)
        self.assertAlmostEqual(alpha3, angles_v[2], delta=1.0e-11)

        angles_f = offset_proper.getAngles(order, RotationConvention.FRAME_TRANSFORM)
        self.assertAlmostEqual(alpha1, angles_f[0], delta=1.0e-11)
        self.assertAlmostEqual(alpha2, angles_f[1], delta=1.0e-11)
        self.assertAlmostEqual(alpha3, angles_f[2], delta=1.0e-11)

    def test_types_field(self):
        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getUTC())
        orbit = KeplerianOrbit(7178000.0, 1.0e-4, math.radians(50.0),
                               math.radians(10.0), math.radians(20.0),
                               math.radians(30.0), PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), date, 3.986004415e14)

        for lof_type in LOFType.values():
            with self.subTest(lof_type=lof_type):
                law = LofOffset(
                    orbit.getFrame(), lof_type, RotationOrder.ZXY, 0.123, 0.456, 0.789
                )
                self.check_field(Binary64Field.getInstance(), law, orbit, date, orbit.getFrame())

    def test_get_attitude_rotation(self):
        date = self.orbit.getDate()
        lof_offset = LofOffset(self.orbit.getFrame(), LOFType.QSW)

        actual_rotation = lof_offset.getAttitudeRotation(self.orbit, date, self.itrf)

        expected_rotation = lof_offset.getAttitude(self.orbit, date, self.itrf).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected_rotation, actual_rotation), delta=0.0)

    def test_get_attitude_rotation_field_complex(self):
        self.template_test_get_rotation_field(ComplexField.getInstance())

    def test_get_attitude_rotation_field_gradient(self):
        self.template_test_get_rotation_field(GradientField.getField(1))

    def template_test_get_rotation_field(self, field):
        lof_offset = LofOffset(self.orbit.getFrame(), LOFType.QSW)
        state = SpacecraftState(self.orbit)
        field_state = FieldSpacecraftState(field, state)

        actual_rotation = lof_offset.getAttitudeRotation(
            field_state.getOrbit(), field_state.getDate(), self.itrf
        )

        expected_rotation = lof_offset.getAttitude(
            field_state.getOrbit(), field_state.getDate(), self.itrf
        ).getRotation()
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(expected_rotation.toRotation(), actual_rotation.toRotation()),
            delta=0.0,
        )

    def check_sat_vector(self, orbit, attitude, sat_vector,
                         expected_x, expected_y, expected_z, threshold):
        z_lof = orbit.getPosition().normalize().negate()
        y_lof = orbit.getPVCoordinates().getMomentum().normalize().negate()
        x_lof = Vector3D.crossProduct(y_lof, z_lof)
        self.assertTrue(Vector3D.dotProduct(x_lof, orbit.getVelocity()) > 0.0)
        v = attitude.getRotation().applyInverseTo(sat_vector)
        self.assertAlmostEqual(expected_x, Vector3D.dotProduct(v, x_lof), delta=threshold)
        self.assertAlmostEqual(expected_y, Vector3D.dotProduct(v, y_lof), delta=threshold)
        self.assertAlmostEqual(expected_z, Vector3D.dotProduct(v, z_lof), delta=threshold)

    def check_field(self, field, provider, orbit, date, frame):
        attitude_d = provider.getAttitude(orbit, date, frame)
        orbit_f = FieldSpacecraftState(field, SpacecraftState(orbit)).getOrbit()
        date_f = FieldAbsoluteDate(field, date)
        attitude_f = provider.getAttitude(orbit_f, date_f, frame)
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(attitude_d.getRotation(), attitude_f.getRotation().toRotation()),
            delta=1.0e-15,
        )
        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(attitude_d.getSpin(), attitude_f.getSpin().toVector3D()),
            delta=1.0e-15,
        )
        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(
                attitude_d.getRotationAcceleration(),
                attitude_f.getRotationAcceleration().toVector3D(),
            ),
            delta=1.0e-15,
        )


if __name__ == "__main__":
    unittest.main()
