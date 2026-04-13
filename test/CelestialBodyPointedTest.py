# Python translation of org.orekit.attitudes.CelestialBodyPointedTest
# checkField helper inlined into testSunPointing via _check_field helper.

import math
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402

from org.orekit.attitudes import CelestialBodyPointed  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit, FieldCartesianOrbit, KeplerianOrbit  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, FieldAbsoluteDate, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402


class CelestialBodyPointedTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_get_attitude_rotation_same_frame(self):
        self._template_test_get_attitude_rotation(FramesFactory.getEME2000())

    def test_get_attitude_rotation_different_frame(self):
        self._template_test_get_attitude_rotation(FramesFactory.getGCRF())

    def _template_test_get_attitude_rotation(self, frame):
        celestial_frame = FramesFactory.getEME2000()
        law = CelestialBodyPointed(celestial_frame, CelestialBodyFactory.getSun(),
                                   Vector3D.PLUS_K, Vector3D.PLUS_J, Vector3D.PLUS_K)
        pv = PVCoordinates(Vector3D(28812595.32120171334, 5948437.45881852374, 0.0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = CartesianOrbit(pv, frame, AbsoluteDate.ARBITRARY_EPOCH, Constants.EIGEN5C_EARTH_MU)
        actual = law.getAttitudeRotation(orbit, orbit.getDate(), frame)
        expected = law.getAttitude(orbit, orbit.getDate(), frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected, actual), delta=1.0e-15)

    def test_field_get_attitude_rotation_same_frame(self):
        self._template_test_field_get_attitude_rotation(FramesFactory.getEME2000())

    def test_field_get_attitude_rotation_different_frame(self):
        self._template_test_field_get_attitude_rotation(FramesFactory.getGCRF())

    def _template_test_field_get_attitude_rotation(self, frame):
        celestial_frame = FramesFactory.getEME2000()
        law = CelestialBodyPointed(celestial_frame, CelestialBodyFactory.getSun(),
                                   Vector3D.PLUS_K, Vector3D.PLUS_J, Vector3D.PLUS_K)
        pv = PVCoordinates(Vector3D(28812595.32120171334, 5948437.45881852374, 0.0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = CartesianOrbit(pv, frame, AbsoluteDate.ARBITRARY_EPOCH, Constants.EIGEN5C_EARTH_MU)
        field_orbit = FieldCartesianOrbit(ComplexField.getInstance(), orbit)
        actual = law.getAttitudeRotation(field_orbit, field_orbit.getDate(), frame)
        expected = law.getAttitude(field_orbit, field_orbit.getDate(), frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected.toRotation(), actual.toRotation()), delta=1.0e-15)

    def _check_field(self, field, provider, orbit, date, frame):
        """Verify field attitude matches double-precision attitude."""
        attitude_d = provider.getAttitude(orbit, date, frame)
        orbit_f = FieldSpacecraftState(field, SpacecraftState(orbit)).getOrbit()
        date_f = FieldAbsoluteDate(field, date)
        attitude_f = provider.getAttitude(orbit_f, date_f, frame)
        self.assertAlmostEqual(0.0, Rotation.distance(attitude_d.getRotation(),
                                                       attitude_f.getRotation().toRotation()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(attitude_d.getSpin(),
                                                       attitude_f.getSpin().toVector3D()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(attitude_d.getRotationAcceleration(),
                                                       attitude_f.getRotationAcceleration().toVector3D()), delta=1.0e-15)

    def test_sun_pointing(self):
        sun = CelestialBodyFactory.getSun()
        frame = FramesFactory.getGCRF()
        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getTAI())
        sun_pointing = CelestialBodyPointed(frame, sun, Vector3D.PLUS_K,
                                            Vector3D.PLUS_I, Vector3D.PLUS_K)
        pv = PVCoordinates(Vector3D(28812595.32120171334, 5948437.45881852374, 0.0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = KeplerianOrbit(pv, frame, date, 3.986004415e14)
        attitude = sun_pointing.getAttitude(orbit, date, frame)

        self._check_field(ComplexField.getInstance(), sun_pointing, orbit, date, frame)

        x_direction = attitude.getRotation().applyInverseTo(Vector3D.PLUS_I)
        z_direction = attitude.getRotation().applyInverseTo(Vector3D.PLUS_K)

        self.assertAlmostEqual(0.0,
                               Vector3D.dotProduct(z_direction,
                                                   Vector3D.crossProduct(x_direction, Vector3D.PLUS_K)),
                               delta=1.0e-15)
        self.assertAlmostEqual(math.atan(1.0 / 5000.0),
                               Vector3D.angle(x_direction, sun.getPosition(date, frame)),
                               delta=1.0e-15)

        h = 0.1
        a_minus = sun_pointing.getAttitude(orbit.shiftedBy(-h), date.shiftedBy(-h), frame)
        a0 = sun_pointing.getAttitude(orbit, date, frame)
        a_plus = sun_pointing.getAttitude(orbit.shiftedBy(h), date.shiftedBy(h), frame)

        error_angle_minus = Rotation.distance(a_minus.shiftedBy(h).getRotation(), a0.getRotation())
        evolution_angle_minus = Rotation.distance(a_minus.getRotation(), a0.getRotation())
        self.assertAlmostEqual(0.0, error_angle_minus, delta=1.0e-6 * evolution_angle_minus)

        error_angle_plus = Rotation.distance(a0.getRotation(), a_plus.shiftedBy(-h).getRotation())
        evolution_angle_plus = Rotation.distance(a0.getRotation(), a_plus.getRotation())
        self.assertAlmostEqual(0.0, error_angle_plus, delta=1.0e-6 * evolution_angle_plus)


if __name__ == '__main__':
    unittest.main()
