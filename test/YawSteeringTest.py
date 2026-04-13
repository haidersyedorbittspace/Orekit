"""Python translation of org.orekit.attitudes.YawSteeringTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Rotation, RotationConvention, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64Field, FastMath  # noqa: E402
from org.orekit.attitudes import NadirPointing, YawSteering  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CircularOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, FieldAbsoluteDate, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import (  # noqa: E402
    AngularCoordinates,
    CartesianDerivativesFilter,
    PVCoordinates,
    IERSConventions,
    TimeStampedPVCoordinates,
    TimeStampedPVCoordinatesHermiteInterpolator,
)


class YawSteeringTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.date = AbsoluteDate(DateComponents(1970, 4, 7), TimeComponents.H00, TimeScalesFactory.getUTC())
        self.itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        self.circ_orbit = CircularOrbit(
            7178000.0, 0.5e-4, -0.5e-4,
            FastMath.toRadians(50.0), FastMath.toRadians(270.0), FastMath.toRadians(5.300),
            PositionAngleType.MEAN, FramesFactory.getEME2000(), self.date, 3.9860047e14,
        )
        self.earth_shape = OneAxisEllipsoid(6378136.460, 1 / 298.257222101, self.itrf)

    def tearDown(self):
        self.date = None
        self.itrf = None
        self.circ_orbit = None
        self.earth_shape = None

    def test_target(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        yaw_law = YawSteering(self.circ_orbit.getFrame(), nadir_law, CelestialBodyFactory.getSun(), Vector3D.MINUS_I)

        no_yaw_observed = nadir_law.getTargetPV(self.circ_orbit, self.date, self.itrf)
        yaw_observed = yaw_law.getTargetPV(self.circ_orbit, self.date, self.itrf)
        observed_diff = PVCoordinates(yaw_observed, no_yaw_observed)

        self.assertAlmostEqual(0.0, observed_diff.getPosition().getNorm(), delta=1.0e-12)
        self.assertAlmostEqual(0.0, observed_diff.getVelocity().getNorm(), delta=1.0e-12)
        self.assertAlmostEqual(0.0, observed_diff.getAcceleration().getNorm(), delta=1.0e-12)
        self.assertEqual(nadir_law, yaw_law.getUnderlyingAttitudeProvider())

    def test_sun_aligned(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        sun = CelestialBodyFactory.getSun()
        yaw_law = YawSteering(self.circ_orbit.getFrame(), nadir_law, sun, Vector3D.MINUS_I)

        rot_yaw = yaw_law.getAttitude(self.circ_orbit, self.date, self.circ_orbit.getFrame()).getRotation()
        sun_eme2000 = sun.getPosition(self.date, FramesFactory.getEME2000())
        sun_sat = rot_yaw.applyTo(sun_eme2000)

        self.assertAlmostEqual(0.0, FastMath.sin(sun_sat.getAlpha()), delta=1.0e-7)

    def test_compens_axis(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        yaw_law = YawSteering(self.circ_orbit.getFrame(), nadir_law, CelestialBodyFactory.getSun(), Vector3D.MINUS_I)

        rot_no_yaw = nadir_law.getAttitude(self.circ_orbit, self.date, self.circ_orbit.getFrame()).getRotation()
        rot_yaw = yaw_law.getAttitude(self.circ_orbit, self.date, self.circ_orbit.getFrame()).getRotation()

        self._check_field(Binary64Field.getInstance(), yaw_law, self.circ_orbit, self.circ_orbit.getDate(), self.circ_orbit.getFrame())

        compo_rot = rot_yaw.compose(rot_no_yaw.revert(), RotationConvention.VECTOR_OPERATOR)
        yaw_axis = compo_rot.getAxis(RotationConvention.VECTOR_OPERATOR)
        self.assertAlmostEqual(0.0, yaw_axis.getX(), delta=1.0e-12)
        self.assertAlmostEqual(0.0, yaw_axis.getY(), delta=1.0e-12)
        self.assertAlmostEqual(1.0, yaw_axis.getZ(), delta=1.0e-12)

    def test_sliding_derivatives(self):
        law = YawSteering(
            self.circ_orbit.getFrame(),
            NadirPointing(self.circ_orbit.getFrame(), self.earth_shape),
            CelestialBodyFactory.getSun(),
            Vector3D.MINUS_I,
        )
        sample = []
        dt = -0.1
        while dt < 0.1:
            orbit = self.circ_orbit.shiftedBy(dt)
            sample.append(law.getTargetPV(orbit, orbit.getDate(), orbit.getFrame()))
            dt += 0.05

        interpolator = TimeStampedPVCoordinatesHermiteInterpolator(len(sample), CartesianDerivativesFilter.USE_P)
        reference = interpolator.interpolate(self.circ_orbit.getDate(), sample)
        target = law.getTargetPV(self.circ_orbit, self.circ_orbit.getDate(), self.circ_orbit.getFrame())

        self.assertAlmostEqual(0.0, Vector3D.distance(reference.getPosition(), target.getPosition()),
                               delta=1.0e-15 * reference.getPosition().getNorm())
        self.assertAlmostEqual(0.0, Vector3D.distance(reference.getVelocity(), target.getVelocity()),
                               delta=4.0e-11 * reference.getVelocity().getNorm())
        self.assertAlmostEqual(0.0, Vector3D.distance(reference.getAcceleration(), target.getAcceleration()),
                               delta=8.0e-6 * reference.getAcceleration().getNorm())

    def test_spin(self):
        nadir_law = NadirPointing(self.circ_orbit.getFrame(), self.earth_shape)
        law = YawSteering(self.circ_orbit.getFrame(), nadir_law, CelestialBodyFactory.getSun(), Vector3D.MINUS_I)
        orbit = KeplerianOrbit(
            7178000.0, 1.0e-4,
            FastMath.toRadians(50.0), FastMath.toRadians(10.0),
            FastMath.toRadians(20.0), FastMath.toRadians(30.0),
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

        error_angle_minus = Rotation.distance(s_minus.shiftedBy(h).getAttitude().getRotation(), s0.getAttitude().getRotation())
        evolution_angle_minus = Rotation.distance(s_minus.getAttitude().getRotation(), s0.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_minus, delta=1.0e-9 * evolution_angle_minus)

        error_angle_plus = Rotation.distance(s0.getAttitude().getRotation(), s_plus.shiftedBy(-h).getAttitude().getRotation())
        evolution_angle_plus = Rotation.distance(s0.getAttitude().getRotation(), s_plus.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_plus, delta=1.0e-9 * evolution_angle_plus)

        spin0 = s0.getAttitude().getSpin()
        reference = AngularCoordinates.estimateRate(s_minus.getAttitude().getRotation(), s_plus.getAttitude().getRotation(), 2 * h)
        self.assertGreater(spin0.getNorm(), 1.0e-3)
        self.assertAlmostEqual(0.0, spin0.subtract(reference).getNorm(), delta=5.0e-13)

    def _check_field(self, field, provider, orbit, date, frame):
        attitude_d = provider.getAttitude(orbit, date, frame)
        orbit_f = FieldSpacecraftState(field, SpacecraftState(orbit)).getOrbit()
        date_f = FieldAbsoluteDate(field, date)
        attitude_f = provider.getAttitude(orbit_f, date_f, frame)
        self.assertAlmostEqual(0.0, Rotation.distance(attitude_d.getRotation(), attitude_f.getRotation().toRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(attitude_d.getSpin(), attitude_f.getSpin().toVector3D()), delta=4.0e-14)
        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(attitude_d.getRotationAcceleration(), attitude_f.getRotationAcceleration().toVector3D()),
            delta=3.0e-12,
        )

        pv_d = provider.getTargetPV(orbit, date, frame)
        pv_f = provider.getTargetPV(orbit_f, date_f, frame)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getPosition(), pv_f.getPosition().toVector3D()), delta=2.0e-9)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getVelocity(), pv_f.getVelocity().toVector3D()), delta=7.0e-8)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_d.getAcceleration(), pv_f.getAcceleration().toVector3D()), delta=4.0e-5)


if __name__ == '__main__':
    unittest.main()
