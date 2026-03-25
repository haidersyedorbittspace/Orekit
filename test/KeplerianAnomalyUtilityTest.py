# Python version translated from Java by Claude
# Original: org.orekit.orbits.KeplerianAnomalyUtilityTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.orbits import KeplerianAnomalyUtility, PositionAngleType  # noqa: E402


class KeplerianAnomalyUtilityTest(unittest.TestCase):

    def _all_position_angle_types(self):
        return [PositionAngleType.MEAN, PositionAngleType.ECCENTRIC, PositionAngleType.TRUE]

    def test_convert_alpha_elliptic(self):
        expected_anomaly = 3.0
        eccentricity = 0.1
        intermediate_type = PositionAngleType.ECCENTRIC
        for input_type in self._all_position_angle_types():
            with self.subTest(input_type=input_type):
                intermediate = KeplerianAnomalyUtility.convertAnomaly(
                    input_type, expected_anomaly, eccentricity, intermediate_type)
                actual = KeplerianAnomalyUtility.convertAnomaly(
                    intermediate_type, intermediate, eccentricity, input_type)
                self.assertAlmostEqual(expected_anomaly, actual, delta=1e-15)

    def test_convert_alpha_hyperbolic(self):
        expected_anomaly = 3.0
        eccentricity = 2.0
        intermediate_type = PositionAngleType.TRUE
        for input_type in self._all_position_angle_types():
            with self.subTest(input_type=input_type):
                intermediate = KeplerianAnomalyUtility.convertAnomaly(
                    input_type, expected_anomaly, eccentricity, intermediate_type)
                actual = KeplerianAnomalyUtility.convertAnomaly(
                    intermediate_type, intermediate, eccentricity, input_type)
                self.assertAlmostEqual(expected_anomaly, actual, delta=1e-10)

    def test_elliptic_mean_to_true(self):
        e = 0.231
        M = 2.045
        v = KeplerianAnomalyUtility.ellipticMeanToTrue(e, M)
        self.assertAlmostEqual(2.4004986679372027, v, delta=1e-14)

    def test_elliptic_true_to_mean(self):
        e = 0.487
        v = 1.386
        M = KeplerianAnomalyUtility.ellipticTrueToMean(e, v)
        self.assertAlmostEqual(0.5238159114936672, M, delta=1e-14)

    def test_elliptic_eccentric_to_true(self):
        e = 0.687
        E = 4.639
        v = KeplerianAnomalyUtility.ellipticEccentricToTrue(e, E)
        self.assertAlmostEqual(3.903008140176819, v, delta=1e-14)

    def test_elliptic_true_to_eccentric(self):
        e = 0.527
        v = 0.768
        E = KeplerianAnomalyUtility.ellipticTrueToEccentric(e, v)
        self.assertAlmostEqual(0.44240462411915754, E, delta=1e-14)

    def test_elliptic_mean_to_eccentric(self):
        E1 = KeplerianAnomalyUtility.ellipticMeanToEccentric(0.726, 0.0)
        self.assertAlmostEqual(0.0, E1, delta=1e-14)

        E2 = KeplerianAnomalyUtility.ellipticMeanToEccentric(0.065, 4.586)
        self.assertAlmostEqual(4.522172385101093, E2, delta=1e-14)

        E3 = KeplerianAnomalyUtility.ellipticMeanToEccentric(0.403, 0.121)
        self.assertAlmostEqual(0.20175794699115656, E3, delta=1e-14)

        E4 = KeplerianAnomalyUtility.ellipticMeanToEccentric(0.999, 0.028)
        self.assertAlmostEqual(0.5511071508829587, E4, delta=1e-14)

    def test_elliptic_eccentric_to_mean(self):
        M = KeplerianAnomalyUtility.ellipticEccentricToMean(0.192, 2.052)
        self.assertAlmostEqual(1.881803817764882, M, delta=1e-14)

    def test_hyperbolic_mean_to_true(self):
        v = KeplerianAnomalyUtility.hyperbolicMeanToTrue(1.027, 1.293)
        self.assertAlmostEqual(2.8254185280004855, v, delta=1e-14)

    def test_hyperbolic_true_to_mean(self):
        M = KeplerianAnomalyUtility.hyperbolicTrueToMean(1.161, -2.469)
        self.assertAlmostEqual(-2.5499244818919915, M, delta=1e-14)

    def test_hyperbolic_eccentric_to_true(self):
        v = KeplerianAnomalyUtility.hyperbolicEccentricToTrue(2.161, -1.204)
        self.assertAlmostEqual(-1.4528528149658333, v, delta=1e-14)

    def test_hyperbolic_true_to_eccentric(self):
        E = KeplerianAnomalyUtility.hyperbolicTrueToEccentric(1.595, 0.298)
        self.assertAlmostEqual(0.1440079208139455, E, delta=1e-14)

    def test_hyperbolic_mean_to_eccentric(self):
        E1 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(1.201, 0.0)
        self.assertAlmostEqual(0.0, E1, delta=1e-14)

        E2 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(1.127, -3.624)
        self.assertAlmostEqual(-2.3736718687722265, E2, delta=1e-14)

        E3 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(1.338, -0.290)
        self.assertAlmostEqual(-0.6621795141831807, E3, delta=1e-14)

        E4 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(1.044, 3.996)
        self.assertAlmostEqual(2.532614977388778, E4, delta=1e-14)

        E5 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(2.052, 4.329)
        self.assertAlmostEqual(1.816886788278918, E5, delta=1e-14)

        E6 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(2.963, -1.642)
        self.assertAlmostEqual(-0.7341946491456494, E6, delta=1e-14)

        E7 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(4.117, -0.286)
        self.assertAlmostEqual(-0.09158570899196887, E7, delta=1e-14)

        # Issue 951
        E8 = KeplerianAnomalyUtility.hyperbolicMeanToEccentric(1.251844925917281, 54.70111712786907)
        self.assertAlmostEqual(4.550432282228856, E8, delta=1e-14)

    def test_hyperbolic_eccentric_to_mean(self):
        M = KeplerianAnomalyUtility.hyperbolicEccentricToMean(1.801, 3.287)
        self.assertAlmostEqual(20.77894350750361, M, delta=1e-14)

    def test_issue544(self):
        e = 0.7311
        anomaly = float('nan')
        E = KeplerianAnomalyUtility.ellipticMeanToEccentric(e, anomaly)
        self.assertTrue(math.isnan(E))


if __name__ == '__main__':
    unittest.main()
