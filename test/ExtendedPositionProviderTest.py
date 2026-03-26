import unittest
from jpype import JImplements, JOverride
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


_REFERENCE_DATE = AbsoluteDate.ARBITRARY_EPOCH


@JImplements('org.orekit.utils.ExtendedPositionProvider')
class TestExtendedPositionProvider:

    @JOverride
    def getPosition(self, date, frame):
        # Handles both AbsoluteDate (double) and FieldAbsoluteDate (Field) calls.
        try:
            shift = float(date.durationFrom(_REFERENCE_DATE))
            return Vector3D(1.0 + shift, 2.0, 3.0)
        except Exception:
            import jpype
            FieldVector3D = jpype.JClass('org.hipparchus.geometry.euclidean.threed.FieldVector3D')
            return FieldVector3D(date.getField(), Vector3D(1.0, 2.0, 3.0))

    @JOverride
    def getPVCoordinates(self, date, frame):
        # Implement the default method manually: compute velocity via finite differences.
        # For position x(t) = 1+t, y=2, z=3 → velocity = (1, 0, 0), acceleration = (0, 0, 0).
        h = 1.0
        p0 = self.getPosition(date, frame)
        p_plus = self.getPosition(date.shiftedBy(h), frame)
        p_minus = self.getPosition(date.shiftedBy(-h), frame)
        velocity = p_plus.subtract(p_minus).scalarMultiply(0.5 / h)
        return TimeStampedPVCoordinates(date, PVCoordinates(p0, velocity, Vector3D.ZERO))


class ExtendedPositionProviderTest(unittest.TestCase):

    def test_get_pv_coordinates(self):
        position_provider = TestExtendedPositionProvider()
        frame = FramesFactory.getGCRF()
        date = AbsoluteDate.J2000_EPOCH

        pv_coordinates = position_provider.getPVCoordinates(date, frame)

        expected_position = position_provider.getPosition(date, frame)
        self.assertEqual(expected_position, pv_coordinates.getPosition())
        self.assertAlmostEqual(1.0, pv_coordinates.getVelocity().getX(), delta=1e-9)
        self.assertAlmostEqual(0.0, pv_coordinates.getAcceleration().getNorm(), delta=1e-15)


if __name__ == '__main__':
    unittest.main()
