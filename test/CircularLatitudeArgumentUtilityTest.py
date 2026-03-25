# Python version translated from Java by Claude
# Original: org.orekit.orbits.CircularLatitudeArgumentUtilityTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.orbits import CircularLatitudeArgumentUtility, PositionAngleType  # noqa: E402

EX = 0.1
EY = 0.66
TOLERANCE = 1e-10


class CircularLatitudeArgumentUtilityTest(unittest.TestCase):

    def test_mean_to_true_and_back(self):
        expected = 3.0
        intermediate = CircularLatitudeArgumentUtility.meanToTrue(EX, EY, expected)
        actual = CircularLatitudeArgumentUtility.trueToMean(EX, EY, intermediate)
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_eccentric_to_true_and_back(self):
        expected = 3.0
        intermediate = CircularLatitudeArgumentUtility.eccentricToTrue(EX, EY, expected)
        actual = CircularLatitudeArgumentUtility.trueToEccentric(EX, EY, intermediate)
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_eccentric_to_mean_and_back(self):
        expected = 3.0
        intermediate = CircularLatitudeArgumentUtility.eccentricToMean(EX, EY, expected)
        actual = CircularLatitudeArgumentUtility.meanToEccentric(EX, EY, intermediate)
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_convert_alpha(self):
        expected = 3.0
        intermediate_type = PositionAngleType.MEAN
        for input_type in [PositionAngleType.MEAN, PositionAngleType.ECCENTRIC, PositionAngleType.TRUE]:
            with self.subTest(input_type=input_type):
                intermediate = CircularLatitudeArgumentUtility.convertAlpha(
                    input_type, expected, EX, EY, intermediate_type)
                actual = CircularLatitudeArgumentUtility.convertAlpha(
                    intermediate_type, intermediate, EX, EY, input_type)
                self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_mean_to_eccentric_nan_exception(self):
        with self.assertRaises(Exception):
            CircularLatitudeArgumentUtility.meanToEccentric(EX, EY, float('nan'))

    def test_issue1525(self):
        ex = 0.44940492906694396
        ey = 0.56419162961687
        for alpha_m in [1e3, 5e3, 1e4, 1e5, 5e5]:
            with self.subTest(alpha_m=alpha_m):
                # should not throw
                CircularLatitudeArgumentUtility.meanToEccentric(ex, ey, alpha_m)


if __name__ == '__main__':
    unittest.main()
