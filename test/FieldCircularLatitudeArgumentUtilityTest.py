# Python version translated from Java by Claude
# Original: org.orekit.orbits.FieldCircularLatitudeArgumentUtilityTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.complex import Complex  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.orbits import (  # noqa: E402
    CircularLatitudeArgumentUtility,
    FieldCircularLatitudeArgumentUtility,
    PositionAngleType,
)
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402

EX = Complex(0.1, 0.0)
EY = Complex(0.66, 0.0)
TOLERANCE = 1e-10


class FieldCircularLatitudeArgumentUtilityTest(unittest.TestCase):

    def test_mean_to_true_and_back(self):
        expected = Complex(3.0, 0.0)
        intermediate = FieldCircularLatitudeArgumentUtility.meanToTrue(EX, EY, expected)
        actual = FieldCircularLatitudeArgumentUtility.trueToMean(EX, EY, intermediate)
        self.assertAlmostEqual(expected.getReal(), actual.getReal(), delta=TOLERANCE)

    def test_eccentric_to_true_and_back(self):
        expected = Complex(3.0, 0.0)
        intermediate = FieldCircularLatitudeArgumentUtility.eccentricToTrue(EX, EY, expected)
        actual = FieldCircularLatitudeArgumentUtility.trueToEccentric(EX, EY, intermediate)
        self.assertAlmostEqual(expected.getReal(), actual.getReal(), delta=TOLERANCE)

    def test_eccentric_to_mean_and_back(self):
        expected = Complex(3.0, 0.0)
        intermediate = FieldCircularLatitudeArgumentUtility.eccentricToMean(EX, EY, expected)
        actual = FieldCircularLatitudeArgumentUtility.meanToEccentric(EX, EY, intermediate)
        self.assertAlmostEqual(expected.getReal(), actual.getReal(), delta=TOLERANCE)

    def test_mean_to_true_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldCircularLatitudeArgumentUtility.meanToTrue(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.meanToTrue(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_mean_to_eccentric_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldCircularLatitudeArgumentUtility.meanToEccentric(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.meanToEccentric(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_true_to_eccentric_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldCircularLatitudeArgumentUtility.trueToEccentric(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.trueToEccentric(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_true_to_mean_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldCircularLatitudeArgumentUtility.trueToMean(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.trueToMean(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_eccentric_to_mean_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldCircularLatitudeArgumentUtility.eccentricToMean(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.eccentricToMean(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_eccentric_to_true_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldCircularLatitudeArgumentUtility.eccentricToTrue(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.eccentricToTrue(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_mean_to_eccentric_exception(self):
        with self.assertRaises(Exception):
            FieldCircularLatitudeArgumentUtility.meanToEccentric(EX, EY, Complex.NaN)

    def test_convert_alpha_versus_double(self):
        angle = Complex(3.0, 0.0)
        output_type = PositionAngleType.MEAN
        for input_type in [PositionAngleType.MEAN, PositionAngleType.ECCENTRIC, PositionAngleType.TRUE]:
            with self.subTest(input_type=input_type):
                actual = FieldCircularLatitudeArgumentUtility.convertAlpha(
                    input_type, angle, EX, EY, output_type).getReal()
                expected = CircularLatitudeArgumentUtility.convertAlpha(
                    input_type, angle.getReal(), EX.getReal(), EY.getReal(), output_type)
                self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_issue1525(self):
        ex = 0.44940492906694396
        ey = 0.56419162961687
        zero = Binary64Field.getInstance().getZero()
        for alpha_m in [1e3, 5e3, 1e4, 1e5, 5e5]:
            with self.subTest(alpha_m=alpha_m):
                # should not throw
                FieldCircularLatitudeArgumentUtility.meanToEccentric(
                    zero.newInstance(ex), zero.newInstance(ey), zero.newInstance(alpha_m))


if __name__ == '__main__':
    unittest.main()
