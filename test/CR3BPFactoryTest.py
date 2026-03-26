# Python version translated from Java by Claude
# Original: org.orekit.bodies.CR3BPFactoryTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.bodies import CR3BPFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402


class CR3BPFactoryTest(unittest.TestCase):

    def test_get_sun_jupiter_cr3bp(self):
        date = AbsoluteDate.J2000_EPOCH
        utc = TimeScalesFactory.getUTC()
        system = CR3BPFactory.getSunJupiterCR3BP(date, utc)
        self.assertIsNotNone(system)

    def test_get_earth_moon_cr3bp(self):
        system = CR3BPFactory.getEarthMoonCR3BP()
        self.assertIsNotNone(system)

    def test_get_sun_earth_cr3bp(self):
        date = AbsoluteDate.J2000_EPOCH
        utc = TimeScalesFactory.getUTC()
        system = CR3BPFactory.getSunEarthCR3BP(date, utc)
        self.assertIsNotNone(system)


if __name__ == '__main__':
    unittest.main()
