"""Python translation of org.orekit.attitudes.BoundedAttitudeProviderTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.attitudes import BoundedAttitudeProvider, FrameAlignedProvider  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit, FieldCartesianOrbit  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeInterval  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402


def _get_default_orbit(date):
    pv = PVCoordinates(Vector3D(6378000.0 + 400000.0, 0.0, 0.0),
                       Vector3D(0.0, 7668.631425, 0.0))
    return CartesianOrbit(pv, FramesFactory.getGCRF(), date, 398600e9)


class BoundedAttitudeProviderTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_of_getters(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(10.0)
        time_interval = TimeInterval.of(min_date, max_date)
        provider = FrameAlignedProvider(FramesFactory.getEME2000())

        bounded = BoundedAttitudeProvider.of(provider, time_interval)

        self.assertEqual(min_date, bounded.getMinDate())
        self.assertEqual(max_date, bounded.getMaxDate())

    def test_of_attitude(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(10.0)
        time_interval = TimeInterval.of(min_date, max_date)
        provider = FrameAlignedProvider(FramesFactory.getEME2000())
        orbit = _get_default_orbit(min_date)

        bounded = BoundedAttitudeProvider.of(provider, time_interval)

        actual_attitude = bounded.getAttitude(orbit, orbit.getDate(), orbit.getFrame())
        expected_attitude = provider.getAttitude(orbit, orbit.getDate(), orbit.getFrame())
        self.assertAlmostEqual(0.0, Rotation.distance(actual_attitude.getRotation(), expected_attitude.getRotation()), delta=1e-6)
        self.assertEqual(actual_attitude.getSpin(), expected_attitude.getSpin())
        self.assertEqual(actual_attitude.getRotationAcceleration(), expected_attitude.getRotationAcceleration())
        self.assertEqual(actual_attitude.getDate(), expected_attitude.getDate())
        self.assertEqual(actual_attitude.getReferenceFrame(), expected_attitude.getReferenceFrame())

        actual_rotation = bounded.getAttitudeRotation(orbit, orbit.getDate(), orbit.getFrame())
        expected_rotation = provider.getAttitudeRotation(orbit, orbit.getDate(), orbit.getFrame())
        self.assertAlmostEqual(0.0, Rotation.distance(actual_rotation, expected_rotation), delta=1e-6)

    def test_of_field_attitude(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(10.0)
        time_interval = TimeInterval.of(min_date, max_date)
        provider = FrameAlignedProvider(FramesFactory.getEME2000())
        orbit = _get_default_orbit(max_date)
        field_orbit = FieldCartesianOrbit(Binary64Field.getInstance(), orbit)

        bounded = BoundedAttitudeProvider.of(provider, time_interval)

        actual_attitude = bounded.getAttitude(field_orbit, field_orbit.getDate(), orbit.getFrame())
        expected_attitude = provider.getAttitude(field_orbit, field_orbit.getDate(), orbit.getFrame())
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(actual_attitude.getRotation().toRotation(), expected_attitude.getRotation().toRotation()),
            delta=1e-6,
        )
        self.assertEqual(actual_attitude.getSpin(), expected_attitude.getSpin())
        self.assertEqual(actual_attitude.getRotationAcceleration(), expected_attitude.getRotationAcceleration())
        self.assertEqual(actual_attitude.getDate(), expected_attitude.getDate())
        self.assertEqual(actual_attitude.getReferenceFrame(), expected_attitude.getReferenceFrame())

        actual_rotation = bounded.getAttitudeRotation(field_orbit, field_orbit.getDate(), orbit.getFrame())
        expected_rotation = provider.getAttitudeRotation(field_orbit, field_orbit.getDate(), orbit.getFrame())
        self.assertAlmostEqual(
            0.0,
            Rotation.distance(actual_rotation.toRotation(), expected_rotation.toRotation()),
            delta=1e-6,
        )


if __name__ == '__main__':
    unittest.main()
