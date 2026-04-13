# Python translation of org.orekit.attitudes.FrameAlignedProviderTest
# Hamcrest attitudeIs/closeTo matchers replaced with direct assertEqual/assertAlmostEqual.

import math
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import GradientField  # noqa: E402
from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Rotation, RotationConvention, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.attitudes import Attitude, FrameAlignedProvider  # noqa: E402
from org.orekit.frames import Frame, FramesFactory, Transform  # noqa: E402
from org.orekit.orbits import FieldCartesianOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, FieldAbsoluteDate, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import AngularCoordinates, FieldPVCoordinates, PVCoordinates  # noqa: E402


class FrameAlignedProviderTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        t0 = AbsoluteDate(DateComponents(2008, 6, 3), TimeComponents.H12,
                          TimeScalesFactory.getUTC())
        self.t0 = t0
        self.orbit0 = KeplerianOrbit(12345678.9, 0.001, 2.3, 0.1, 3.04, 2.4,
                                     PositionAngleType.TRUE, FramesFactory.getEME2000(),
                                     t0, 3.986004415e14)

    def tearDown(self):
        self.t0 = None
        self.orbit0 = None

    def test_is_inertial(self):
        law = FrameAlignedProvider(Rotation(Vector3D(0.6, 0.48, 0.64), 0.9,
                                            RotationConvention.VECTOR_OPERATOR))
        propagator = KeplerianPropagator(self.orbit0, law)
        initial = propagator.propagate(self.t0).getAttitude()
        t = 0.0
        while t < 10000.0:
            state = propagator.propagate(self.t0.shiftedBy(t))
            attitude = state.getAttitude()
            evolution = attitude.getRotation().compose(initial.getRotation().revert(),
                                                       RotationConvention.VECTOR_OPERATOR)
            self.assertAlmostEqual(0.0, evolution.getAngle(), delta=1.0e-10)
            self.assertEqual(FramesFactory.getEME2000(), attitude.getReferenceFrame())
            t += 100.0

    def test_compensate_momentum(self):
        law = FrameAlignedProvider(Rotation(Vector3D(-0.64, 0.6, 0.48), 0.2,
                                            RotationConvention.VECTOR_OPERATOR))
        propagator = KeplerianPropagator(self.orbit0, law)
        initial = propagator.propagate(self.t0).getAttitude()
        t = 0.0
        while t < 10000.0:
            attitude = propagator.propagate(self.t0.shiftedBy(t)).getAttitude()
            evolution = attitude.getRotation().compose(initial.getRotation().revert(),
                                                       RotationConvention.VECTOR_OPERATOR)
            self.assertAlmostEqual(0.0, evolution.getAngle(), delta=1.0e-10)
            self.assertEqual(FramesFactory.getEME2000(), attitude.getReferenceFrame())
            t += 100.0

    def test_spin(self):
        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getUTC())
        law = FrameAlignedProvider(Rotation(Vector3D(-0.64, 0.6, 0.48), 0.2,
                                            RotationConvention.VECTOR_OPERATOR))
        orbit = KeplerianOrbit(7178000.0, 1.e-4,
                               math.radians(50.), math.radians(10.),
                               math.radians(20.), math.radians(30.),
                               PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), date, 3.986004415e14)
        propagator = KeplerianPropagator(orbit, law)

        h = 100.0
        s_minus = propagator.propagate(date.shiftedBy(-h))
        s0 = propagator.propagate(date)
        s_plus = propagator.propagate(date.shiftedBy(h))

        error_angle_minus = Rotation.distance(s_minus.shiftedBy(h).getAttitude().getRotation(),
                                              s0.getAttitude().getRotation())
        evolution_angle_minus = Rotation.distance(s_minus.getAttitude().getRotation(),
                                                  s0.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_minus, delta=1.0e-6 * evolution_angle_minus)

        error_angle_plus = Rotation.distance(s0.getAttitude().getRotation(),
                                             s_plus.shiftedBy(-h).getAttitude().getRotation())
        evolution_angle_plus = Rotation.distance(s0.getAttitude().getRotation(),
                                                 s_plus.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_plus, delta=1.0e-6 * evolution_angle_plus)

        r_minus = s_minus.getAttitude().getRotation()
        r_plus = s_plus.getAttitude().getRotation()
        dr = r_plus.compose(r_minus.revert(), RotationConvention.VECTOR_OPERATOR)
        self.assertAlmostEqual(0.0, dr.getAngle(), delta=1.0e-10)
        self.assertAlmostEqual(0.0, s0.getAttitude().getSpin().getNorm(), delta=1.0e-10)

    def test_get_attitude(self):
        eci = self.orbit0.getFrame()
        expected = Attitude(self.t0, eci, AngularCoordinates.IDENTITY)
        law = FrameAlignedProvider.of(eci)

        actual = law.getAttitude(self.orbit0, self.t0, eci)
        self.assertEqual(eci, actual.getReferenceFrame())
        self.assertAlmostEqual(0.0, Rotation.distance(actual.getRotation(), expected.getRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, actual.getSpin().getNorm(), delta=1.0e-15)

        actual = law.getAttitude(self.orbit0.shiftedBy(1e3), self.t0.shiftedBy(1e3), eci)
        self.assertEqual(eci, actual.getReferenceFrame())
        self.assertAlmostEqual(0.0, Rotation.distance(actual.getRotation(), expected.getRotation()), delta=1.0e-15)

        rotation = Rotation(Vector3D.PLUS_K, math.pi / 2.0, RotationConvention.FRAME_TRANSFORM)
        angular = Transform(self.t0, rotation, Vector3D(1, 2, 3), Vector3D(-4, 5, 6))
        translation = Transform(self.t0, Vector3D(-1, 2, -3), Vector3D(4, -5, 6), Vector3D(7, 8, -9))
        other = Frame(eci, Transform(self.t0, angular, translation), "other")
        actual = law.getAttitude(self.orbit0.shiftedBy(1e3), self.t0.shiftedBy(1e3), other)
        self.assertEqual(other, actual.getReferenceFrame())
        # Rotation expressed in the rotated frame must not be near identity
        self.assertGreater(Rotation.distance(actual.getRotation(), Rotation.IDENTITY), 0.1)

    def test_get_attitude_field(self):
        eci = self.orbit0.getFrame()
        expected = Attitude(self.t0, eci, AngularCoordinates.IDENTITY)
        law = FrameAlignedProvider.of(eci)
        one = Binary64.ONE
        field = one.getField()
        date = FieldAbsoluteDate(field, self.t0)
        orbit = FieldCartesianOrbit(FieldPVCoordinates(one, self.orbit0.getPVCoordinates()),
                                    eci, date, one.newInstance(self.orbit0.getMu()))

        actual = law.getAttitude(orbit, date, eci)
        self.assertEqual(eci, actual.getReferenceFrame())
        self.assertAlmostEqual(0.0, Rotation.distance(actual.toAttitude().getRotation(),
                                                       expected.getRotation()), delta=1.0e-15)

        actual = law.getAttitude(orbit.shiftedBy(1e3), date.shiftedBy(1e3), eci)
        self.assertEqual(eci, actual.getReferenceFrame())
        self.assertAlmostEqual(0.0, Rotation.distance(actual.toAttitude().getRotation(),
                                                       expected.getRotation()), delta=1.0e-15)

        rotation = Rotation(Vector3D.PLUS_K, math.pi / 2.0, RotationConvention.FRAME_TRANSFORM)
        angular = Transform(self.t0, rotation, Vector3D(1, 2, 3), Vector3D(-4, 5, 6))
        translation = Transform(self.t0, Vector3D(-1, 2, -3), Vector3D(4, -5, 6), Vector3D(7, 8, -9))
        other = Frame(eci, Transform(self.t0, angular, translation), "other")
        actual = law.getAttitude(orbit.shiftedBy(1e3), date.shiftedBy(1e3), other)
        self.assertEqual(other, actual.getReferenceFrame())
        self.assertGreater(Rotation.distance(actual.getRotation().toRotation(), Rotation.IDENTITY), 0.1)

    def test_get_attitude_rotation(self):
        frame1 = FramesFactory.getGCRF()
        frame2 = FramesFactory.getEME2000()
        provider = FrameAlignedProvider(frame1)
        actual = provider.getAttitudeRotation(self.orbit0, self.orbit0.getDate(), frame2)
        expected = provider.getAttitude(self.orbit0, self.orbit0.getDate(), frame2).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected, actual), delta=1.0e-15)

    def _template_test_get_rotation_field(self, field):
        frame1 = FramesFactory.getGCRF()
        frame2 = FramesFactory.getEME2000()
        provider = FrameAlignedProvider(frame1)
        field_state = FieldSpacecraftState(field, SpacecraftState(self.orbit0))
        actual = provider.getAttitudeRotation(field_state.getOrbit(), field_state.getDate(), frame2)
        expected = provider.getAttitude(field_state.getOrbit(), field_state.getDate(), frame2).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected.toRotation(), actual.toRotation()), delta=1.0e-15)

    def test_get_attitude_rotation_field_complex(self):
        self._template_test_get_rotation_field(ComplexField.getInstance())

    def test_get_attitude_rotation_field_gradient(self):
        self._template_test_get_rotation_field(GradientField.getField(1))


if __name__ == '__main__':
    unittest.main()
