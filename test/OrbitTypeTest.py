# Python version translated from Java by Claude
# Original: org.orekit.orbits.OrbitTypeTest
# Note: Field-based tests (ComplexField/FieldCartesianOrbit) are omitted

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit, OrbitType  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, TimeStampedPVCoordinates  # noqa: E402


class OrbitTypeTest(unittest.TestCase):

    def _create_cartesian_orbit(self):
        position = Vector3D.MINUS_I.scalarMultiply(1e6)
        velocity = Vector3D.PLUS_K.scalarMultiply(1e3)
        date = AbsoluteDate.ARBITRARY_EPOCH
        frame = FramesFactory.getEME2000()
        mu = Constants.EGM96_EARTH_MU
        pv = TimeStampedPVCoordinates(date, position, velocity)
        return CartesianOrbit(pv, frame, mu)

    def test_cartesian_is_position_angle_based(self):
        self.assertFalse(OrbitType.CARTESIAN.isPositionAngleBased())

    def test_equinoctial_is_position_angle_based(self):
        self.assertTrue(OrbitType.EQUINOCTIAL.isPositionAngleBased())

    def test_keplerian_is_position_angle_based(self):
        self.assertTrue(OrbitType.KEPLERIAN.isPositionAngleBased())

    def test_circular_is_position_angle_based(self):
        self.assertTrue(OrbitType.CIRCULAR.isPositionAngleBased())

    def test_convert_type_equinoctial(self):
        orbit = self._create_cartesian_orbit()
        converted = OrbitType.EQUINOCTIAL.convertType(orbit)
        back = OrbitType.CARTESIAN.convertType(converted)
        self._compare_cartesian(orbit, CartesianOrbit(back))

    def test_convert_type_circular(self):
        orbit = self._create_cartesian_orbit()
        converted = OrbitType.CIRCULAR.convertType(orbit)
        back = OrbitType.CARTESIAN.convertType(converted)
        self._compare_cartesian(orbit, CartesianOrbit(back))

    def test_convert_type_keplerian(self):
        orbit = self._create_cartesian_orbit()
        converted = OrbitType.KEPLERIAN.convertType(orbit)
        back = OrbitType.CARTESIAN.convertType(converted)
        self._compare_cartesian(orbit, CartesianOrbit(back))

    def _compare_cartesian(self, expected, actual):
        tolerance = 1e-6
        exp_pos = expected.getPosition().toArray()
        act_pos = actual.getPosition().toArray()
        for i in range(3):
            self.assertAlmostEqual(exp_pos[i], act_pos[i], delta=tolerance)
        exp_vel = expected.getPVCoordinates().getVelocity().toArray()
        act_vel = actual.getPVCoordinates().getVelocity().toArray()
        for i in range(3):
            self.assertAlmostEqual(exp_vel[i], act_vel[i], delta=tolerance)


if __name__ == '__main__':
    unittest.main()
