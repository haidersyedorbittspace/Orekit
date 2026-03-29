import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.data import DataContext  # noqa: E402
from org.orekit.files.ccsds.definitions import BodyFacade, CenterName  # noqa: E402


class BodyFacadeTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_issue898_earth(self):
        body = BodyFacade.create(CenterName.EARTH)
        self.assertEqual("EARTH", body.getName())
        self.assertEqual("Earth", body.getBody().getName())

    def test_issue898_sun(self):
        body = BodyFacade.create(CenterName.SUN)
        self.assertEqual("SUN", body.getName())
        self.assertEqual("Sun", body.getBody().getName())

    def test_issue1137(self):
        sun = BodyFacade.create(CenterName.SUN, DataContext.getDefault())
        self.assertEqual("SUN", sun.getName())
        self.assertEqual("Sun", sun.getBody().getName())

        earth = BodyFacade.create(CenterName.EARTH, DataContext.getDefault().getCelestialBodies())
        self.assertEqual("EARTH", earth.getName())
        self.assertEqual("Earth", earth.getBody().getName())


if __name__ == '__main__':
    unittest.main()
