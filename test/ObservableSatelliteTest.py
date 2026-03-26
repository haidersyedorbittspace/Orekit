"""
Translated from Java ObservableSatelliteTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.estimation.measurements import ObservableSatellite  # noqa: E402


class ObservableSatelliteTest(unittest.TestCase):

    def testIssue1039(self):
        self.assertEqual("sat-0", str(ObservableSatellite(0).getName()))
        self.assertEqual("satellite", str(ObservableSatellite(0, "satellite").getName()))


if __name__ == '__main__':
    unittest.main()
