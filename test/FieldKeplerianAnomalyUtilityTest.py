# Python version translated from Java by Claude
# Original: org.orekit.orbits.FieldKeplerianAnomalyUtilityTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.complex import Complex  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.orbits import (  # noqa: E402
    FieldKeplerianAnomalyUtility,
    KeplerianAnomalyUtility,
    PositionAngleType,
)


class FieldKeplerianAnomalyUtilityTest(unittest.TestCase):

    def _field(self):
        return Binary64Field.getInstance()

    def test_elliptic_mean_to_true(self):
        f = self._field()
        e = f.getZero().add(0.231)
        M = f.getZero().add(2.045)
        v = FieldKeplerianAnomalyUtility.ellipticMeanToTrue(e, M)
        self.assertAlmostEqual(2.4004986679372027, v.getReal(), delta=1e-14)

    def test_elliptic_true_to_mean(self):
        f = self._field()
        e = f.getZero().add(0.487)
        v = f.getZero().add(1.386)
        M = FieldKeplerianAnomalyUtility.ellipticTrueToMean(e, v)
        self.assertAlmostEqual(0.5238159114936672, M.getReal(), delta=1e-14)

    def test_elliptic_eccentric_to_true(self):
        f = self._field()
        e = f.getZero().add(0.687)
        E = f.getZero().add(4.639)
        v = FieldKeplerianAnomalyUtility.ellipticEccentricToTrue(e, E)
        self.assertAlmostEqual(3.903008140176819, v.getReal(), delta=1e-14)

    def test_elliptic_true_to_eccentric(self):
        f = self._field()
        e = f.getZero().add(0.527)
        v = f.getZero().add(0.768)
        E = FieldKeplerianAnomalyUtility.ellipticTrueToEccentric(e, v)
        self.assertAlmostEqual(0.44240462411915754, E.getReal(), delta=1e-14)

    def test_elliptic_mean_to_eccentric(self):
        f = self._field()
        E1 = FieldKeplerianAnomalyUtility.ellipticMeanToEccentric(f.getZero().add(0.726), f.getZero().add(0.0))
        self.assertAlmostEqual(0.0, E1.getReal(), delta=1e-14)

        E2 = FieldKeplerianAnomalyUtility.ellipticMeanToEccentric(f.getZero().add(0.065), f.getZero().add(4.586))
        self.assertAlmostEqual(4.522172385101093, E2.getReal(), delta=1e-14)

        E3 = FieldKeplerianAnomalyUtility.ellipticMeanToEccentric(f.getZero().add(0.403), f.getZero().add(0.121))
        self.assertAlmostEqual(0.20175794699115656, E3.getReal(), delta=1e-14)

        E4 = FieldKeplerianAnomalyUtility.ellipticMeanToEccentric(f.getZero().add(0.999), f.getZero().add(0.028))
        self.assertAlmostEqual(0.5511071508829587, E4.getReal(), delta=1e-14)

    def test_elliptic_eccentric_to_mean(self):
        f = self._field()
        e = f.getZero().add(0.192)
        E = f.getZero().add(2.052)
        M = FieldKeplerianAnomalyUtility.ellipticEccentricToMean(e, E)
        self.assertAlmostEqual(1.881803817764882, M.getReal(), delta=1e-14)

    def test_hyperbolic_mean_to_true(self):
        f = self._field()
        e = f.getZero().add(1.027)
        M = f.getZero().add(1.293)
        v = FieldKeplerianAnomalyUtility.hyperbolicMeanToTrue(e, M)
        self.assertAlmostEqual(2.8254185280004855, v.getReal(), delta=1e-14)

    def test_hyperbolic_true_to_mean(self):
        f = self._field()
        e = f.getZero().add(1.161)
        v = f.getZero().add(-2.469)
        M = FieldKeplerianAnomalyUtility.hyperbolicTrueToMean(e, v)
        self.assertAlmostEqual(-2.5499244818919915, M.getReal(), delta=1e-14)

    def test_hyperbolic_eccentric_to_true(self):
        f = self._field()
        e = f.getZero().add(2.161)
        E = f.getZero().add(-1.204)
        v = FieldKeplerianAnomalyUtility.hyperbolicEccentricToTrue(e, E)
        self.assertAlmostEqual(-1.4528528149658333, v.getReal(), delta=1e-14)

    def test_hyperbolic_true_to_eccentric(self):
        f = self._field()
        e = f.getZero().add(1.595)
        v = f.getZero().add(0.298)
        E = FieldKeplerianAnomalyUtility.hyperbolicTrueToEccentric(e, v)
        self.assertAlmostEqual(0.1440079208139455, E.getReal(), delta=1e-14)

    def test_hyperbolic_mean_to_eccentric(self):
        f = self._field()
        cases = [
            (1.201, 0.0,     0.0),
            (1.127, -3.624,  -2.3736718687722265),
            (1.338, -0.290,  -0.6621795141831807),
            (1.044, 3.996,   2.532614977388778),
            (2.052, 4.329,   1.816886788278918),
            (2.963, -1.642,  -0.7341946491456494),
            (4.117, -0.286,  -0.09158570899196887),
            (1.251844925917281, 54.70111712786907, 4.550432282228856),  # issue 951
        ]
        for ecc, M_val, expected in cases:
            with self.subTest(ecc=ecc, M=M_val):
                E = FieldKeplerianAnomalyUtility.hyperbolicMeanToEccentric(
                    f.getZero().add(ecc), f.getZero().add(M_val))
                self.assertAlmostEqual(expected, E.getReal(), delta=1e-14)

    def test_hyperbolic_eccentric_to_mean(self):
        f = self._field()
        e = f.getZero().add(1.801)
        E = f.getZero().add(3.287)
        M = FieldKeplerianAnomalyUtility.hyperbolicEccentricToMean(e, E)
        self.assertAlmostEqual(20.77894350750361, M.getReal(), delta=1e-14)

    def test_issue544(self):
        f = self._field()
        e = f.getZero().add(0.7311)
        anomaly = f.getZero().add(float('nan'))
        E = FieldKeplerianAnomalyUtility.ellipticMeanToEccentric(e, anomaly)
        self.assertTrue(math.isnan(E.getReal()))

    def test_convert_anomaly_elliptic_versus_double(self):
        angle = Complex(3.0, 0.0)
        output_type = PositionAngleType.TRUE
        eccentricity = Complex(0.5, 0.0)
        for input_type in [PositionAngleType.MEAN, PositionAngleType.ECCENTRIC, PositionAngleType.TRUE]:
            with self.subTest(input_type=input_type):
                actual = FieldKeplerianAnomalyUtility.convertAnomaly(
                    input_type, angle, eccentricity, output_type).getReal()
                expected = KeplerianAnomalyUtility.convertAnomaly(
                    input_type, angle.getReal(), eccentricity.getReal(), output_type)
                self.assertAlmostEqual(expected, actual, delta=1e-12)

    def test_convert_anomaly_hyperbolic_versus_double(self):
        angle = Complex(3.0, 0.0)
        output_type = PositionAngleType.MEAN
        eccentricity = Complex(2.0, 0.0)
        for input_type in [PositionAngleType.MEAN, PositionAngleType.ECCENTRIC, PositionAngleType.TRUE]:
            with self.subTest(input_type=input_type):
                actual = FieldKeplerianAnomalyUtility.convertAnomaly(
                    input_type, angle, eccentricity, output_type).getReal()
                expected = KeplerianAnomalyUtility.convertAnomaly(
                    input_type, angle.getReal(), eccentricity.getReal(), output_type)
                self.assertAlmostEqual(expected, actual, delta=1e-12)


if __name__ == '__main__':
    unittest.main()
