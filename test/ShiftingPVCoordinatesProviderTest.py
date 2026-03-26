import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import ShiftingPVCoordinatesProvider  # noqa: E402


class ShiftingPVCoordinatesProviderTest(unittest.TestCase):

    def test_get_position(self):
        # Create a default Keplerian orbit as reference
        mu = 3.9860047e14
        orbit = KeplerianOrbit(7000000.0, 0.001, 0.5, 0.1, 0.2, 0.3,
                               PositionAngleType.MEAN,
                               FramesFactory.getEME2000(),
                               AbsoluteDate.ARBITRARY_EPOCH, mu)

        pv_coordinates = orbit.getPVCoordinates()
        pv_provider = ShiftingPVCoordinatesProvider(pv_coordinates, orbit.getFrame())
        frame = FramesFactory.getEME2000()
        shifted_date = orbit.getDate().shiftedBy(1000.0)

        position = pv_provider.getPosition(shifted_date, frame)
        shifted_pv = pv_provider.getPVCoordinates(shifted_date, frame)

        self.assertAlmostEqual(shifted_pv.getPosition().getX(), position.getX(), delta=1e-9)
        self.assertAlmostEqual(shifted_pv.getPosition().getY(), position.getY(), delta=1e-9)
        self.assertAlmostEqual(shifted_pv.getPosition().getZ(), position.getZ(), delta=1e-9)


if __name__ == '__main__':
    unittest.main()
