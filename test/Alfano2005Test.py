# Alfano2005Test.py
# Python translation of Alfano2005Test.java
# Tests Alfano (2005) probability of collision method.
#
# Skipped tests (Mockito):
#   - testComputeChanTestCase01ProbabilityOfCollisionFromCollisionInstance
#   - testComputeChanTestCase01ProbabilityOfCollisionFromCollisionInstanceField
# Skipped test (@Disabled):
#   - testCompareStatisticsAboutAlfanoProbabilityOfCollisionWithArmellinData

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402
from java.io import File  # noqa: E402

from org.hipparchus.analysis.differentiation import DSFactory  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D, FieldVector3D  # noqa: E402
from org.hipparchus.linear import BlockRealMatrix, BlockFieldMatrix  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.data import DataSource  # noqa: E402
from org.orekit.files.ccsds.ndm import ParserBuilder  # noqa: E402
from org.orekit.frames import FramesFactory, LOFType  # noqa: E402
from org.orekit.orbits import CartesianOrbit, FieldCartesianOrbit  # noqa: E402
from org.orekit.propagation import StateCovariance, FieldStateCovariance  # noqa: E402
from org.orekit.ssa.collision.shorttermencounter.probability.twod import Alfano2005  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates, FieldPVCoordinates  # noqa: E402


class Alfano2005Test(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.method = Alfano2005()

    # --- Non-field Chan test cases ---

    def test_ChanTestCase01(self):
        result = self.method.compute(0, 10, 25, 50, 5)
        self.assertAlmostEqual(9.742e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase02(self):
        result = self.method.compute(10, 0, 25, 50, 5)
        self.assertAlmostEqual(9.181e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase03(self):
        result = self.method.compute(0, 10, 25, 75, 5)
        self.assertAlmostEqual(6.571e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase04(self):
        result = self.method.compute(10, 0, 25, 75, 5)
        self.assertAlmostEqual(6.125e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase05(self):
        result = self.method.compute(0, 1000, 1000, 3000, 10)
        self.assertAlmostEqual(1.577e-5, float(result.getValue()), delta=1e-8)

    def test_ChanTestCase06(self):
        result = self.method.compute(1000, 0, 1000, 3000, 10)
        self.assertAlmostEqual(1.011e-5, float(result.getValue()), delta=1e-8)

    def test_ChanTestCase07(self):
        result = self.method.compute(0, 10000, 1000, 3000, 10)
        self.assertAlmostEqual(6.443e-8, float(result.getValue()), delta=1e-11)

    def test_ChanTestCase08(self):
        result = self.method.compute(10000, 0, 1000, 3000, 10)
        self.assertAlmostEqual(3.219e-27, float(result.getValue()), delta=1e-30)

    def test_ChanTestCase09(self):
        result = self.method.compute(0, 10000, 1000, 10000, 10)
        self.assertAlmostEqual(3.033e-6, float(result.getValue()), delta=1e-9)

    def test_ChanTestCase10(self):
        result = self.method.compute(10000, 0, 1000, 10000, 10)
        self.assertAlmostEqual(9.656e-28, float(result.getValue()), delta=1e-31)

    def test_ChanTestCase11(self):
        result = self.method.compute(0, 5000, 1000, 3000, 50)
        self.assertAlmostEqual(1.039e-4, float(result.getValue()), delta=1e-7)

    def test_ChanTestCase12(self):
        result = self.method.compute(5000, 0, 1000, 3000, 50)
        self.assertAlmostEqual(1.564e-9, float(result.getValue()), delta=1e-12)

    def test_CsmTestCase1(self):
        result = self.method.compute(84.875546, 60.583685, 57.918666, 152.8814468, 10.3)
        self.assertAlmostEqual(1.9002e-3, float(result.getValue()), delta=1e-7)

    def test_CsmTestCase2(self):
        result = self.method.compute(-81.618369, 115.055899, 15.988242, 5756.840725, 1.3)
        self.assertAlmostEqual(2.0553e-11, float(result.getValue()), delta=1e-15)

    def test_CsmTestCase3(self):
        result = self.method.compute(102.177247, 693.405893, 94.230921, 643.409272, 5.3)
        self.assertAlmostEqual(7.2004e-5, float(result.getValue()), delta=1e-9)

    def test_CdmTestCase1(self):
        result = self.method.compute(-752.672701, 644.939441, 445.859950, 6095.858688, 3.5)
        self.assertAlmostEqual(5.3904e-7, float(result.getValue()), delta=1e-11)

    def test_CdmTestCase2(self):
        result = self.method.compute(-692.362272, 4475.456261, 193.454603, 562.027293, 13.2)
        self.assertAlmostEqual(2.1652e-20, float(result.getValue()), delta=1e-24)

    def test_AlfanoTestCase3(self):
        result = self.method.compute(-3.8872073, 0.1591646, 1.4101830, 114.2585190, 15)
        self.assertAlmostEqual(1.0038e-1, float(result.getValue()), delta=1e-5)

    def test_AlfanoTestCase5(self):
        result = self.method.compute(-1.2217895, 2.1230067, 0.0373279, 177.8109003, 10)
        self.assertAlmostEqual(4.4510e-2, float(result.getValue()), delta=1e-6)

    # Skipped: uses Mockito
    # testComputeChanTestCase01ProbabilityOfCollisionFromCollisionInstance

    def testComputeExpectedProbabilityOfCollisionFromTimeAndCollisionObject(self):
        tca = AbsoluteDate()
        mu = Constants.IERS2010_EARTH_MU

        frame = FramesFactory.getEME2000()
        primary = CartesianOrbit(
            PVCoordinates(Vector3D(6778000.0, 0.0, 0.0),
                          Vector3D(0.0, 7668.631425, 0.0)),
            frame, tca, mu)
        primary_cov_data = [
            [100, 100, 100, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
            [100, 100, 200, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
        ]
        primary_covariance = StateCovariance(BlockRealMatrix(primary_cov_data), tca, LOFType.QSW_INERTIAL)
        primary_radius = 8.0

        secondary = CartesianOrbit(
            PVCoordinates(Vector3D(6778001.0, 0.0, 0.0),
                          Vector3D(0.0, 0.0, 7668.631425)),
            frame, tca, mu)
        secondary_cov_data = [
            [100, 100, 100, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
            [100, 100, 200, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
            [100, 100, 100, 100, 100, 100],
        ]
        secondary_covariance = StateCovariance(BlockRealMatrix(secondary_cov_data), tca, LOFType.QSW_INERTIAL)
        secondary_radius = 2.0

        result = self.method.compute(primary, primary_covariance, primary_radius,
                                     secondary, secondary_covariance, secondary_radius)
        self.assertAlmostEqual(0.21464810889751232, float(result.getValue()), delta=1e-17)

    # Skipped @Disabled:
    # testCompareStatisticsAboutAlfanoProbabilityOfCollisionWithArmellinData

    # --- Field (Binary64) test cases ---

    def test_ChanTestCase01Field(self):
        result = self.method.compute(Binary64(0), Binary64(10), Binary64(25), Binary64(50), Binary64(5))
        self.assertAlmostEqual(9.742e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase02Field(self):
        result = self.method.compute(Binary64(10), Binary64(0), Binary64(25), Binary64(50), Binary64(5))
        self.assertAlmostEqual(9.181e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase03Field(self):
        result = self.method.compute(Binary64(0), Binary64(10), Binary64(25), Binary64(75), Binary64(5))
        self.assertAlmostEqual(6.571e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase04Field(self):
        result = self.method.compute(Binary64(10), Binary64(0), Binary64(25), Binary64(75), Binary64(5))
        self.assertAlmostEqual(6.125e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase05Field(self):
        result = self.method.compute(Binary64(0), Binary64(1000), Binary64(1000), Binary64(3000), Binary64(10))
        self.assertAlmostEqual(1.577e-5, float(result.getValue().getReal()), delta=1e-8)

    def test_ChanTestCase06Field(self):
        result = self.method.compute(Binary64(1000), Binary64(0), Binary64(1000), Binary64(3000), Binary64(10))
        self.assertAlmostEqual(1.011e-5, float(result.getValue().getReal()), delta=1e-8)

    def test_ChanTestCase07Field(self):
        result = self.method.compute(Binary64(0), Binary64(10000), Binary64(1000), Binary64(3000), Binary64(10))
        self.assertAlmostEqual(6.443e-8, float(result.getValue().getReal()), delta=1e-11)

    def test_ChanTestCase08Field(self):
        result = self.method.compute(Binary64(10000), Binary64(0), Binary64(1000), Binary64(3000), Binary64(10))
        self.assertAlmostEqual(3.219e-27, float(result.getValue().getReal()), delta=1e-30)

    def test_ChanTestCase09Field(self):
        result = self.method.compute(Binary64(0), Binary64(10000), Binary64(1000), Binary64(10000), Binary64(10))
        self.assertAlmostEqual(3.033e-6, float(result.getValue().getReal()), delta=1e-9)

    def test_ChanTestCase10Field(self):
        result = self.method.compute(Binary64(10000), Binary64(0), Binary64(1000), Binary64(10000), Binary64(10))
        self.assertAlmostEqual(9.656e-28, float(result.getValue().getReal()), delta=1e-31)

    def test_ChanTestCase11Field(self):
        result = self.method.compute(Binary64(0), Binary64(5000), Binary64(1000), Binary64(3000), Binary64(50))
        self.assertAlmostEqual(1.039e-4, float(result.getValue().getReal()), delta=1e-7)

    def test_ChanTestCase12Field(self):
        result = self.method.compute(Binary64(5000), Binary64(0), Binary64(1000), Binary64(3000), Binary64(50))
        self.assertAlmostEqual(1.564e-9, float(result.getValue().getReal()), delta=1e-12)

    def test_CsmTestCase1Field(self):
        result = self.method.compute(Binary64(84.875546), Binary64(60.583685),
                                     Binary64(57.918666), Binary64(152.8814468), Binary64(10.3))
        self.assertAlmostEqual(1.9002e-3, float(result.getValue().getReal()), delta=1e-7)

    def test_CsmTestCase2Field(self):
        result = self.method.compute(Binary64(-81.618369), Binary64(115.055899),
                                     Binary64(15.988242), Binary64(5756.840725), Binary64(1.3))
        self.assertAlmostEqual(2.0553e-11, float(result.getValue().getReal()), delta=1e-15)

    def test_CsmTestCase3Field(self):
        result = self.method.compute(Binary64(102.177247), Binary64(693.405893),
                                     Binary64(94.230921), Binary64(643.409272), Binary64(5.3))
        self.assertAlmostEqual(7.2004e-5, float(result.getValue().getReal()), delta=1e-9)

    def test_CdmTestCase1Field(self):
        result = self.method.compute(Binary64(-752.672701), Binary64(644.939441),
                                     Binary64(445.859950), Binary64(6095.858688), Binary64(3.5))
        self.assertAlmostEqual(5.3904e-7, float(result.getValue().getReal()), delta=1e-11)

    def test_CdmTestCase2Field(self):
        result = self.method.compute(Binary64(-692.362272), Binary64(4475.456261),
                                     Binary64(193.454603), Binary64(562.027293), Binary64(13.2))
        self.assertAlmostEqual(2.1652e-20, float(result.getValue().getReal()), delta=1e-24)

    def test_AlfanoTestCase3Field(self):
        result = self.method.compute(Binary64(-3.8872073), Binary64(0.1591646),
                                     Binary64(1.4101830), Binary64(114.2585190), Binary64(15))
        self.assertAlmostEqual(1.0038e-1, float(result.getValue().getReal()), delta=1e-5)

    def test_AlfanoTestCase5Field(self):
        result = self.method.compute(Binary64(-1.2217895), Binary64(2.1230067),
                                     Binary64(0.0373279), Binary64(177.8109003), Binary64(10))
        self.assertAlmostEqual(4.4510e-2, float(result.getValue().getReal()), delta=1e-6)

    # Skipped: uses Mockito
    # testComputeChanTestCase01ProbabilityOfCollisionFromCollisionInstanceField

    def testComputeExpectedProbabilityOfCollisionFromTimeAndCollisionObjectField(self):
        field = Binary64Field.getInstance()
        tca = FieldAbsoluteDate(field)
        mu = Binary64(Constants.IERS2010_EARTH_MU)

        frame = FramesFactory.getEME2000()
        primary = FieldCartesianOrbit(
            FieldPVCoordinates(
                FieldVector3D(Binary64(6778000.0), Binary64(0.0), Binary64(0.0)),
                FieldVector3D(Binary64(0.0), Binary64(7668.631425), Binary64(0.0))),
            frame, tca, mu)
        primary_cov_data = [
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(200), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
        ]
        primary_covariance = FieldStateCovariance(BlockFieldMatrix(primary_cov_data), tca, LOFType.QSW_INERTIAL)
        primary_radius = Binary64(8.0)

        secondary = FieldCartesianOrbit(
            FieldPVCoordinates(
                FieldVector3D(Binary64(6778001.0), Binary64(0.0), Binary64(0.0)),
                FieldVector3D(Binary64(0.0), Binary64(0.0), Binary64(7668.631425))),
            frame, tca, mu)
        secondary_cov_data = [
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(200), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
            [Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100), Binary64(100)],
        ]
        secondary_covariance = FieldStateCovariance(BlockFieldMatrix(secondary_cov_data), tca, LOFType.QSW_INERTIAL)
        secondary_radius = Binary64(2.0)

        result = self.method.compute(primary, primary_covariance, primary_radius,
                                     secondary, secondary_covariance, secondary_radius)
        self.assertAlmostEqual(0.21464810889751232, float(result.getValue().getReal()), delta=1e-17)

    # --- DS test ---

    def testReturnExpectedValueWhenIntroducingSmallChangeOnCombinedRadius(self):
        factory = DSFactory(1, 10)

        xm_nominal = 10.0
        ym_nominal = 0.0
        sigma_x_nominal = 25.0
        sigma_y_nominal = 75.0
        radius_nominal = 5.0
        d_radius = 2.5

        xm = factory.constant(xm_nominal)
        ym = factory.constant(ym_nominal)
        sigma_x = factory.constant(sigma_x_nominal)
        sigma_y = factory.constant(sigma_y_nominal)
        radius = factory.variable(0, radius_nominal)

        result_nominal = self.method.compute(xm, ym, sigma_x, sigma_y, radius)
        taylor_result = float(result_nominal.getValue().taylor(d_radius))
        exact_result = float(self.method.compute(
            xm_nominal, ym_nominal, sigma_x_nominal, sigma_y_nominal,
            radius_nominal + d_radius).getValue())

        self.assertAlmostEqual(6.1e-3, float(result_nominal.getValue().getReal()), delta=1e-4)
        self.assertAlmostEqual(exact_result, taylor_result, delta=1e-15)

    # --- Alfano CDM tests ---

    def _compute_and_check_cdm(self, cdm_name, combined_hbr, expected_pc, tolerance):
        data = DataSource(File("resources/ccsds/cdm/" + cdm_name))
        cdm = ParserBuilder().buildCdmParser().parseMessage(data)
        result = self.method.compute(cdm, combined_hbr)
        self.assertAlmostEqual(expected_pc, float(result.getValue()), delta=tolerance)

    def test_AlfanoCDMTestCase01(self):
        self._compute_and_check_cdm("AlfanoTestCase01.cdm", 15.0, 0.146749549, 1e-6)

    def test_AlfanoCDMTestCase02(self):
        self._compute_and_check_cdm("AlfanoTestCase02.cdm", 4.0, 0.006222267, 1e-6)

    def test_AlfanoCDMTestCase03(self):
        self._compute_and_check_cdm("AlfanoTestCase03.cdm", 15.0, 0.100351176, 1e-6)

    def test_AlfanoCDMTestCase04(self):
        self._compute_and_check_cdm("AlfanoTestCase04.cdm", 15.0, 0.049323406, 1e-5)

    def test_AlfanoCDMTestCase05(self):
        self._compute_and_check_cdm("AlfanoTestCase05.cdm", 10.0, 0.044487386, 1e-5)

    def test_AlfanoCDMTestCase06(self):
        self._compute_and_check_cdm("AlfanoTestCase06.cdm", 10.0, 0.004335455, 1e-8)

    def test_AlfanoCDMTestCase07(self):
        self._compute_and_check_cdm("AlfanoTestCase07.cdm", 10.0, 0.000158147, 1e-9)

    def test_AlfanoCDMTestCase08(self):
        self._compute_and_check_cdm("AlfanoTestCase08.cdm", 4.0, 0.036948008, 1e-5)

    def test_AlfanoCDMTestCase09(self):
        self._compute_and_check_cdm("AlfanoTestCase09.cdm", 6.0, 0.290146291, 2e-5)

    def test_AlfanoCDMTestCase11(self):
        self._compute_and_check_cdm("AlfanoTestCase11.cdm", 4.0, 0.002672026, 1e-7)


if __name__ == '__main__':
    unittest.main()
