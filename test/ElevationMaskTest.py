# Python version translated from Java by Claude
# Original: org.orekit.utils.ElevationMaskTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.utils import ElevationMask  # noqa: E402


class ElevationMaskTest(unittest.TestCase):

    def test_elevation_mask(self):
        mask_data = [[math.radians(  0), math.radians(5)],
                     [math.radians(180), math.radians(3)],
                     [math.radians(-90), math.radians(4)]]
        mask = ElevationMask(mask_data)
        self.assertIsNotNone(mask)

    def test_mask_exception(self):
        with self.assertRaises(Exception):
            mask_data = [[math.radians(  0), math.radians(5)],
                         [math.radians(360), math.radians(4)]]
            ElevationMask(mask_data)

    def test_get_elevation(self):
        mask_data = [[math.radians(  0), math.radians(5)],
                     [math.radians(180), math.radians(3)],
                     [math.radians(-90), math.radians(4)]]
        mask = ElevationMask(mask_data)
        elevation = mask.getElevation(math.radians(90))
        self.assertAlmostEqual(math.radians(4), elevation, delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
