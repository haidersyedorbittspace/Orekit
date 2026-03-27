# Python version translated from Java by Claude
# Original: org.orekit.orbits.FieldEquinoctialLongitudeArgumentUtilityTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.complex import Complex  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.orbits import (  # noqa: E402
    CircularLatitudeArgumentUtility,
    EquinoctialLongitudeArgumentUtility,
    FieldEquinoctialLongitudeArgumentUtility,
    PositionAngleType,
)
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402

EX = Complex(0.1, 0.0)
EY = Complex(0.66, 0.0)
TOLERANCE = 1e-10


class FieldEquinoctialLongitudeArgumentUtilityTest(unittest.TestCase):

    def test_mean_to_true_and_back(self):
        expected = Complex(3.0, 0.0)
        intermediate = FieldEquinoctialLongitudeArgumentUtility.meanToTrue(EX, EY, expected)
        actual = FieldEquinoctialLongitudeArgumentUtility.trueToMean(EX, EY, intermediate)
        self.assertAlmostEqual(expected.getReal(), actual.getReal(), delta=TOLERANCE)

    def test_eccentric_to_true_and_back(self):
        expected = Complex(3.0, 0.0)
        intermediate = FieldEquinoctialLongitudeArgumentUtility.eccentricToTrue(EX, EY, expected)
        actual = FieldEquinoctialLongitudeArgumentUtility.trueToEccentric(EX, EY, intermediate)
        self.assertAlmostEqual(expected.getReal(), actual.getReal(), delta=TOLERANCE)

    def test_eccentric_to_mean_and_back(self):
        expected = Complex(3.0, 0.0)
        intermediate = FieldEquinoctialLongitudeArgumentUtility.eccentricToMean(EX, EY, expected)
        actual = FieldEquinoctialLongitudeArgumentUtility.meanToEccentric(EX, EY, intermediate)
        self.assertAlmostEqual(expected.getReal(), actual.getReal(), delta=TOLERANCE)

    def test_mean_to_true_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldEquinoctialLongitudeArgumentUtility.meanToTrue(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.meanToTrue(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_mean_to_eccentric_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldEquinoctialLongitudeArgumentUtility.meanToEccentric(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.meanToEccentric(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_true_to_eccentric_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldEquinoctialLongitudeArgumentUtility.trueToEccentric(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.trueToEccentric(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_true_to_mean_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldEquinoctialLongitudeArgumentUtility.trueToMean(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.trueToMean(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_eccentric_to_mean_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldEquinoctialLongitudeArgumentUtility.eccentricToMean(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.eccentricToMean(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_eccentric_to_true_versus_double(self):
        angle = Complex(3.0, 0.0)
        actual = FieldEquinoctialLongitudeArgumentUtility.eccentricToTrue(EX, EY, angle).getReal()
        expected = CircularLatitudeArgumentUtility.eccentricToTrue(EX.getReal(), EY.getReal(), angle.getReal())
        self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_mean_to_eccentric_exception(self):
        with self.assertRaises(Exception):
            FieldEquinoctialLongitudeArgumentUtility.meanToEccentric(EX, EY, Complex.NaN)

    def test_convert_l_versus_double(self):
        angle = Complex(3.0, 0.0)
        output_type = PositionAngleType.ECCENTRIC
        for input_type in [PositionAngleType.MEAN, PositionAngleType.ECCENTRIC, PositionAngleType.TRUE]:
            with self.subTest(input_type=input_type):
                actual = FieldEquinoctialLongitudeArgumentUtility.convertL(
                    input_type, angle, EX, EY, output_type).getReal()
                expected = EquinoctialLongitudeArgumentUtility.convertL(
                    input_type, angle.getReal(), EX.getReal(), EY.getReal(), output_type)
                self.assertAlmostEqual(expected, actual, delta=TOLERANCE)

    def test_issue1525(self):
        ex = 0.44940492906694396
        ey = 0.56419162961687
        zero = Binary64Field.getInstance().getZero()
        for alpha_m in [1e3, 5e3, 1e4, 1e5, 5e5]:
            with self.subTest(alpha_m=alpha_m):
                FieldEquinoctialLongitudeArgumentUtility.meanToEccentric(
                    zero.newInstance(ex), zero.newInstance(ey), zero.newInstance(alpha_m))


if __name__ == '__main__':
    unittest.main()
