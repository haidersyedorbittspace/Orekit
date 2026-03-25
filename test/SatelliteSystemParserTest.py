# Python version translated from Java by Claude
# Original: org.orekit.gnss.SatelliteSystemParserTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.gnss import SatelliteSystem  # noqa: E402


class SatelliteSystemParserTest(unittest.TestCase):

    def test_all_letters(self):
        for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            self.assertIsNotNone(SatelliteSystem.parseSatelliteSystem(c))


if __name__ == '__main__':
    unittest.main()
