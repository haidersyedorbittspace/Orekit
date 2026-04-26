"""Python translation of org.orekit.attitudes.NadirPointingTest by Codex."""

import math
import unittest

from jpype import JImplements, JOverride

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import (  # noqa: E402
    FieldVector3D,
    Rotation,
    RotationConvention,
    Vector3D,
)
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.attitudes import BodyCenterPointing, NadirPointing  # noqa: E402
from org.orekit.bodies import OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CircularOrbit, FieldCircularOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, FieldAbsoluteDate, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import (  # noqa: E402
    AngularCoordinates,
    CartesianDerivativesFilter,
    IERSConventions,
    PVCoordinates,
    TimeStampedFieldPVCoordinates,
    TimeStampedPVCoordinates,
    TimeStampedPVCoordinatesHermiteInterpolator,
)


EPSILON_ANGLE = 1.0e-10
EPSILON_TEST = 1.0e-10


@JImplements("org.orekit.utils.PVCoordinatesProvider")
class QuadraticPVProvider:
    @JOverride
    def getPVCoordinates(self, date, frame):
        duration = date.durationFrom(AbsoluteDate.FIFTIES_EPOCH)
        return TimeStampedPVCoordinates(
            date,
            Vector3D(duration * duration / 2.0, 0.0, 0.0),
            Vector3D(duration, 0.0, 0.0),
            Vector3D(1.0, 0.0, 0.0),
        )

    @JOverride
    def getPosition(self, date, frame):
        return self.getPVCoordinates(date, frame).getPosition()


@JImplements("org.orekit.utils.PVCoordinatesProvider")
class QuadraticPVProviderWithoutAcceleration:
    def __init__(self, original_provider):
        self.original_provider = original_provider

    @JOverride
    def getPVCoordinates(self, date, frame):
        original_pv = self.original_provider.getPVCoordinates(date, frame)
        return TimeStampedPVCoordinates(date, original_pv.getPosition(), original_pv.getVelocity())

    @JOverride
    def getPosition(self, date, frame):
        return self.getPVCoordinates(date, frame).getPosition()


@JImplements("org.orekit.utils.PVCoordinatesProvider")
class LinearPVProvider:
    @JOverride
    def getPVCoordinates(self, date, frame):
        return TimeStampedPVCoordinates(
            date,
            Vector3D(date.durationFrom(AbsoluteDate.FIFTIES_EPOCH), 0.0, 0.0),
            Vector3D.PLUS_I,
        )

    @JOverride
    def getPosition(self, date, frame):
        return self.getPVCoordinates(date, frame).getPosition()


@JImplements("org.orekit.utils.FieldPVCoordinatesProvider")
class LinearFieldPVProvider:
    def __init__(self, field):
        self.field = field

    @JOverride
    def getPVCoordinates(self, date, frame):
        return TimeStampedFieldPVCoordinates(
            date,
            FieldVector3D(date.durationFrom(AbsoluteDate.FIFTIES_EPOCH), self.field.getZero(), self.field.getZero()),
            FieldVector3D.getPlusI(self.field),
            FieldVector3D.getZero(self.field),
        )

    @JOverride
    def getPosition(self, date, frame):
        return self.getPVCoordinates(date, frame).getPosition()


class NadirPointingTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.date = AbsoluteDate(DateComponents(2008, 4, 7), TimeComponents.H00, TimeScalesFactory.getUTC())
        self.mu = 3.9860047e14
        self.itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)

    def tearDown(self):
        self.date = None
        self.itrf = None

    def test_get_target_pv(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 0.0, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        date = AbsoluteDate.ARBITRARY_EPOCH
        frame = FramesFactory.getGCRF()
        provider = QuadraticPVProvider()

        actual_pv = nadir_attitude_law.getTargetPV(provider, date, frame)

        pv = nadir_attitude_law.getTargetPV(QuadraticPVProviderWithoutAcceleration(provider), date, frame)
        self.assertEqual(pv.getDate(), actual_pv.getDate())
        relative_pv = PVCoordinates(pv, actual_pv)
        self.assertAlmostEqual(0.0, relative_pv.getPosition().getNorm(), delta=2.0e-9)
        self.assertAlmostEqual(0.0, relative_pv.getVelocity().getNorm(), delta=1.0e-7)

    def test_get_target_pv_via_interpolation_field(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 0.0, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        date = AbsoluteDate.ARBITRARY_EPOCH
        frame = FramesFactory.getGCRF()
        provider = LinearPVProvider()
        field = ComplexField.getInstance()
        field_date = FieldAbsoluteDate(field, date)
        field_provider = LinearFieldPVProvider(field)

        actual_pv = nadir_attitude_law.getTargetPV(field_provider, field_date, frame)

        pv = nadir_attitude_law.getTargetPV(provider, date, frame)
        self.assertEqual(pv.getDate(), actual_pv.getDate().toAbsoluteDate())
        relative_pv = PVCoordinates(pv, actual_pv.toPVCoordinates())
        self.assertAlmostEqual(0.0, relative_pv.getPosition().getNorm(), delta=2.0e-9)
        self.assertAlmostEqual(0.0, relative_pv.getVelocity().getNorm(), delta=1.0e-6)

    @unittest.skip("NadirPointing.getTargetPosition is not exposed by this Orekit JPype build")
    def test_get_target_position(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 0.0, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        circ = self._circular_orbit(0.5e-4, -0.5e-4, 50.0, 270.0, 5.300, PositionAngleType.MEAN)
        actual_position = nadir_attitude_law.getTargetPosition(circ, circ.getDate(), circ.getFrame())
        expected_position = nadir_attitude_law.getTargetPV(circ, circ.getDate(), circ.getFrame()).getPosition()
        self.assertAlmostEqual(0.0, expected_position.subtract(actual_position).getNorm(), delta=1.0e-9)

    @unittest.skip("NadirPointing.getTargetPosition is not exposed by this Orekit JPype build")
    def test_get_target_position_field(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 0.0, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        circ = self._circular_orbit(0.5e-4, -0.5e-4, 50.0, 270.0, 5.300, PositionAngleType.MEAN)
        field_orbit = FieldCircularOrbit(ComplexField.getInstance(), circ)
        actual_position = nadir_attitude_law.getTargetPosition(field_orbit, field_orbit.getDate(), field_orbit.getFrame())
        expected_position = nadir_attitude_law.getTargetPV(field_orbit, field_orbit.getDate(), field_orbit.getFrame()).getPosition()
        self.assertAlmostEqual(0.0, expected_position.subtract(actual_position).getNorm().getReal(), delta=1.0e-9)

    def test_spheric_earth(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 0.0, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        earth_center_attitude_law = BodyCenterPointing(FramesFactory.getEME2000(), earth_shape)
        circ = self._circular_orbit(0.5e-4, -0.5e-4, 50.0, 270.0, 5.300, PositionAngleType.MEAN)
        rot_nadir = nadir_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        rot_center = earth_center_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        rot_compo = rot_center.composeInverse(rot_nadir, RotationConvention.VECTOR_OPERATOR)
        self.assertAlmostEqual(0.0, rot_compo.getAngle(), delta=EPSILON_ANGLE)

    def test_non_spheric_earth(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 1.0 / 298.257222101, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        earth_center_attitude_law = BodyCenterPointing(FramesFactory.getEME2000(), earth_shape)

        kep = KeplerianOrbit(7178000.0, 1.0e-8, math.radians(50.0), 0.0, 0.0, 0.0,
                             PositionAngleType.TRUE, FramesFactory.getEME2000(), self.date, self.mu)
        rot_nadir = nadir_attitude_law.getAttitude(kep, self.date, kep.getFrame()).getRotation()
        self._check_field(Binary64Field.getInstance(), nadir_attitude_law, kep, kep.getDate(), kep.getFrame())
        rot_center = earth_center_attitude_law.getAttitude(kep, self.date, kep.getFrame()).getRotation()
        angle = rot_center.composeInverse(rot_nadir, RotationConvention.VECTOR_OPERATOR).getAngle()
        self.assertAlmostEqual(0.0, angle, delta=5.0e-6)

        circ = self._circular_orbit(1.0e-5, 0.0, 90.0, 0.0, 90.0, PositionAngleType.TRUE)
        rot_nadir = nadir_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        rot_center = earth_center_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        angle = rot_center.composeInverse(rot_nadir, RotationConvention.VECTOR_OPERATOR).getAngle()
        self.assertAlmostEqual(0.0, angle, delta=5.0e-6)

        circ = self._circular_orbit(1.0e-5, 0.0, 50.0, 0.0, 90.0, PositionAngleType.TRUE)
        rot_nadir = nadir_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        rot_center = earth_center_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        angle = rot_center.composeInverse(rot_nadir, RotationConvention.VECTOR_OPERATOR).getAngle()
        self.assertAlmostEqual(math.radians(0.16797386586252272), angle, delta=EPSILON_ANGLE)

    def test_vertical(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 1.0 / 298.257222101, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        circ = self._circular_orbit(1.0e-5, 0.0, 50.0, 0.0, 90.0, PositionAngleType.TRUE)
        pv_target_itrf = nadir_attitude_law.getTargetPV(circ, self.date, self.itrf)
        geo_target = earth_shape.transform(pv_target_itrf.getPosition(), self.itrf, self.date)
        target_vertical = Vector3D(
            math.cos(geo_target.getLongitude()) * math.cos(geo_target.getLatitude()),
            math.sin(geo_target.getLongitude()) * math.cos(geo_target.getLatitude()),
            math.sin(geo_target.getLatitude()),
        )
        rot_sat_eme2000 = nadir_attitude_law.getAttitude(circ, self.date, circ.getFrame()).getRotation()
        z_sat_eme2000 = rot_sat_eme2000.applyInverseTo(Vector3D.PLUS_K)
        z_sat_itrf = FramesFactory.getEME2000().getStaticTransformTo(self.itrf, self.date).transformVector(z_sat_eme2000)
        angle = Vector3D.angle(z_sat_itrf, target_vertical)
        self.assertAlmostEqual(0.0, math.sin(angle), delta=EPSILON_TEST)

    def test_sliding_derivatives(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 1.0 / 298.257222101, self.itrf)
        nadir_attitude_law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        circ = self._circular_orbit(1.0e-5, 0.0, 50.0, 0.0, 90.0, PositionAngleType.TRUE)
        sample = []
        dt = -0.1
        while dt < 0.1:
            orbit = circ.shiftedBy(dt)
            sample.append(nadir_attitude_law.getTargetPV(orbit, orbit.getDate(), orbit.getFrame()))
            dt += 0.05
        interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_P)
        reference = interpolator.interpolate(circ.getDate(), sample)
        target = nadir_attitude_law.getTargetPV(circ, circ.getDate(), circ.getFrame())
        self.assertAlmostEqual(0.0, Vector3D.distance(reference.getPosition(), target.getPosition()),
                               delta=1.0e-15 * reference.getPosition().getNorm())
        self.assertAlmostEqual(0.0, Vector3D.distance(reference.getVelocity(), target.getVelocity()),
                               delta=3.0e-11 * reference.getVelocity().getNorm())
        self.assertAlmostEqual(0.0, Vector3D.distance(reference.getAcceleration(), target.getAcceleration()),
                               delta=1.3e-5 * reference.getAcceleration().getNorm())

    def test_spin(self):
        earth_shape = OneAxisEllipsoid(6378136.460, 1.0 / 298.257222101, self.itrf)
        law = NadirPointing(FramesFactory.getEME2000(), earth_shape)
        orbit = KeplerianOrbit(7178000.0, 1.0e-4, math.radians(50.0), math.radians(10.0),
                               math.radians(20.0), math.radians(30.0), PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), self.date, self.mu)
        propagator = KeplerianPropagator(orbit, law, self.mu, 2500.0)
        h = 0.1
        s_minus = propagator.propagate(self.date.shiftedBy(-h))
        s0 = propagator.propagate(self.date)
        s_plus = propagator.propagate(self.date.shiftedBy(h))
        error_angle_minus = Rotation.distance(s_minus.shiftedBy(h).getAttitude().getRotation(), s0.getAttitude().getRotation())
        evolution_angle_minus = Rotation.distance(s_minus.getAttitude().getRotation(), s0.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_minus, delta=5.3e-9 * evolution_angle_minus)
        error_angle_plus = Rotation.distance(s0.getAttitude().getRotation(), s_plus.shiftedBy(-h).getAttitude().getRotation())
        evolution_angle_plus = Rotation.distance(s0.getAttitude().getRotation(), s_plus.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_plus, delta=8.1e-9 * evolution_angle_plus)
        spin0 = s0.getAttitude().getSpin()
        r_m = s_minus.getAttitude().getRotation()
        r_p = s_plus.getAttitude().getRotation()
        reference = AngularCoordinates.estimateRate(r_m, r_p, 2.0 * h)
        self.assertGreater(Rotation.distance(r_m, r_p), 2.0e-4)
        self.assertAlmostEqual(0.0, spin0.subtract(reference).getNorm(), delta=2.0e-6)

    def _circular_orbit(self, ex, ey, inclination_deg, raan_deg, alpha_deg, position_angle_type):
        return CircularOrbit(7178000.0, ex, ey, math.radians(inclination_deg), math.radians(raan_deg),
                             math.radians(alpha_deg), position_angle_type, FramesFactory.getEME2000(),
                             self.date, self.mu)

    def _check_field(self, field, provider, orbit, date, frame):
        attitude_d = provider.getAttitude(orbit, date, frame)
        orbit_f = FieldSpacecraftState(field, SpacecraftState(orbit)).getOrbit()
        date_f = FieldAbsoluteDate(field, date)
        attitude_f = provider.getAttitude(orbit_f, date_f, frame)
        self.assertAlmostEqual(0.0, Rotation.distance(attitude_d.getRotation(), attitude_f.getRotation().toRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(attitude_d.getSpin(), attitude_f.getSpin().toVector3D()), delta=2.0e-14)
        self.assertAlmostEqual(0.0, Vector3D.distance(attitude_d.getRotationAcceleration(),
                                                      attitude_f.getRotationAcceleration().toVector3D()), delta=4.0e-12)
        pv_d = provider.getTargetPV(orbit, date, frame)
        pv_f = provider.getTargetPV(orbit_f, date_f, frame)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getPosition(), pv_f.getPosition().toVector3D()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getVelocity(), pv_f.getVelocity().toVector3D()), delta=2.0e-8)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getAcceleration(), pv_f.getAcceleration().toVector3D()), delta=3.0e-5)


if __name__ == "__main__":
    unittest.main()
