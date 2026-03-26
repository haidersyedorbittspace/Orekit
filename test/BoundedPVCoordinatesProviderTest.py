import unittest
from jpype import JImplements, JOverride
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeInterval  # noqa: E402
from org.orekit.utils import BoundedPVCoordinatesProvider, PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


@JImplements('org.orekit.utils.PVCoordinatesProvider')
class TestProvider:
    @JOverride
    def getPVCoordinates(self, date, frame):
        return TimeStampedPVCoordinates(date, PVCoordinates(Vector3D.MINUS_I, Vector3D.MINUS_K))

    @JOverride
    def getPosition(self, date, frame):
        return Vector3D.MINUS_I


class BoundedPVCoordinatesProviderTest(unittest.TestCase):

    def test_of(self):
        provider = TestProvider()
        min_date = AbsoluteDate.J2000_EPOCH
        max_date = min_date.shiftedBy(1.0)
        interval = TimeInterval.of(min_date, max_date)

        bounded = BoundedPVCoordinatesProvider.of(provider, interval)

        self.assertEqual(max_date, bounded.getMaxDate())
        self.assertEqual(min_date, bounded.getMinDate())

        frame = FramesFactory.getGCRF()
        # getPosition is a default method on PVCoordinatesProvider — call via the bounded Java wrapper
        self.assertEqual(Vector3D.MINUS_I, bounded.getPosition(min_date, frame))
        self.assertEqual(Vector3D.MINUS_K, bounded.getPVCoordinates(min_date, frame).getVelocity())


if __name__ == '__main__':
    unittest.main()
