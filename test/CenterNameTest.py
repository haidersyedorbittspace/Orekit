import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from java.lang import IllegalArgumentException  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.files.ccsds.definitions import CelestialBodyFrame, CenterName, ModifiedFrame  # noqa: E402
from org.orekit.frames import Frame, FramesFactory, L2Frame  # noqa: E402


class CenterNameTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_supported_centers(self):
        for name in ["SOLAR_SYSTEM_BARYCENTER", "SUN", "MERCURY", "VENUS",
                     "EARTH_MOON", "EARTH", "MOON", "MARS", "JUPITER",
                     "SATURN", "URANUS", "NEPTUNE", "PLUTO"]:
            self.assertIsNotNone(CenterName.valueOf(name).getCelestialBody())

    def test_unsupported_centers(self):
        for name in ["CERES", "SEDNA", "ERIS", "PLANET-9"]:
            try:
                CenterName.valueOf(name)
                self.fail("an exception should have been thrown")
            except IllegalArgumentException:
                pass  # expected

    def test_guess(self):
        self.assertEqual("SATURN",
                         CenterName.guessCenter(CelestialBodyFactory.getSaturn().getBodyOrientedFrame()))
        self.assertEqual("MERCURY",
                         CenterName.guessCenter(CelestialBodyFactory.getMercury().getInertiallyOrientedFrame()))
        self.assertEqual("PLANET-X",
                         CenterName.guessCenter(ModifiedFrame(FramesFactory.getEME2000(),
                                                              CelestialBodyFrame.EME2000,
                                                              CelestialBodyFactory.getMars(), "PLANET-X")))
        self.assertEqual("SOLAR SYSTEM BARYCENTER",
                         CenterName.guessCenter(FramesFactory.getICRF()))
        self.assertEqual("EARTH",
                         CenterName.guessCenter(Frame.getRoot()))
        self.assertEqual("EARTH",
                         CenterName.guessCenter(FramesFactory.getTOD(True)))
        self.assertEqual("UNKNOWN",
                         CenterName.guessCenter(L2Frame(CelestialBodyFactory.getSun(),
                                                        CelestialBodyFactory.getEarth())))

    def test_map(self):
        self.assertEqual(CenterName.SATURN,
                         CenterName.map(CelestialBodyFactory.getSaturn().getBodyOrientedFrame()))
        self.assertIsNone(CenterName.map(L2Frame(CelestialBodyFactory.getSun(),
                                                 CelestialBodyFactory.getEarth())))


if __name__ == '__main__':
    unittest.main()
