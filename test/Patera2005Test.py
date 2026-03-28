# Patera2005Test.py
# Python translation of Patera2005Test.java
# Tests Patera (2005) probability of collision method.
#
# Skipped test (@Disabled):
#   - AlfanoTestCase5 (numerically unstable)
#   - AlfanoTestCase5Field (numerically unstable)

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402
from java.io import File  # noqa: E402
import ArmellinUtils  # noqa: E402

from org.hipparchus.analysis.differentiation import DSFactory  # noqa: E402
from org.hipparchus.analysis.integration import TrapezoidIntegrator, FieldTrapezoidIntegrator  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D, FieldVector3D  # noqa: E402
from org.hipparchus.linear import BlockRealMatrix, BlockFieldMatrix  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.data import DataSource  # noqa: E402
from org.orekit.files.ccsds.ndm import ParserBuilder  # noqa: E402
from org.orekit.frames import FramesFactory, LOFType  # noqa: E402
from org.orekit.orbits import CartesianOrbit, FieldCartesianOrbit  # noqa: E402
from org.orekit.propagation import StateCovariance, FieldStateCovariance  # noqa: E402
from org.orekit.ssa.collision.shorttermencounter.probability.twod import (  # noqa: E402
    Patera2005, AbstractShortTermEncounter1DNumerical2DPOCMethod
)
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates, FieldPVCoordinates  # noqa: E402


class Patera2005Test(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.method = Patera2005()

    # --- Non-field Chan test cases ---

    def test_ChanTestCase01(self):
        result = self.method.compute(0, 10, 25, 50, 5)
        self.assertAlmostEqual(9.741e-3, float(result.getValue()), delta=1e-6)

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
        self.assertAlmostEqual(7.2003e-5, float(result.getValue()), delta=1e-9)

    def test_CdmTestCase1(self):
        result = self.method.compute(-752.672701, 644.939441, 445.859950, 6095.858688, 3.5)
        self.assertAlmostEqual(5.3904e-7, float(result.getValue()), delta=1e-11)

    def test_CdmTestCase2(self):
        result = self.method.compute(-692.362272, 4475.456261, 193.454603, 562.027293, 13.2)
        self.assertAlmostEqual(2.2795e-20, float(result.getValue()), delta=1e-24)

    def test_AlfanoTestCase3(self):
        result = self.method.compute(-3.8872073, 0.1591646, 1.4101830, 114.2585190, 15)
        self.assertAlmostEqual(1.0038e-1, float(result.getValue()), delta=1e-5)

    # AlfanoTestCase5 is @Disabled (numerically unstable)

    def testReturnValueCloseToUnmodifiedCase210(self):
        rows = ArmellinUtils.load_armellin_data("resources/collision-resources/data.csv")
        row_index = 209
        row = rows[row_index]

        frame = FramesFactory.getGCRF()
        date = AbsoluteDate()
        mu = Constants.IERS2010_EARTH_MU

        half_combined_radius = row['miss_distance'] * 500.0  # km * 500 = m / 2

        pp = row['primary_pos']
        pv = row['primary_vel']
        primary = CartesianOrbit(
            PVCoordinates(Vector3D(pp[0], pp[1], pp[2]), Vector3D(pv[0], pv[1], pv[2])),
            frame, date, mu)
        crr, ctt, cnn, crt, crn, ctn = row['primary_cov']
        primary_cov_data = [
            [crr, crt, crn, 0, 0, 0],
            [crt, ctt, ctn, 0, 0, 0],
            [crn, ctn, cnn, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
        ]
        primary_covariance = StateCovariance(BlockRealMatrix(primary_cov_data), date, LOFType.QSW_INERTIAL)

        sp = row['secondary_pos']
        sv = row['secondary_vel']
        secondary = CartesianOrbit(
            PVCoordinates(Vector3D(sp[0], sp[1], sp[2]), Vector3D(sv[0], sv[1], sv[2])),
            frame, date, mu)
        crr2, ctt2, cnn2, crt2, crn2, ctn2 = row['secondary_cov']
        secondary_cov_data = [
            [crr2, crt2, crn2, 0, 0, 0],
            [crt2, ctt2, ctn2, 0, 0, 0],
            [crn2, ctn2, cnn2, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
        ]
        secondary_covariance = StateCovariance(BlockRealMatrix(secondary_cov_data), date, LOFType.QSW_INERTIAL)

        patera = Patera2005()
        result = patera.compute(primary, primary_covariance, half_combined_radius,
                                secondary, secondary_covariance, half_combined_radius)
        self.assertAlmostEqual(0.0012768565223002992, float(result.getValue()), delta=1e-19)

    def testComputeProbabilityFromACdm(self):
        data = DataSource(File("resources/ccsds/cdm/ION_SCV8_vs_STARLINK_1233.txt"))
        cdm = ParserBuilder().buildCdmParser().parseMessage(data)
        custom_method = Patera2005()
        result = custom_method.compute(cdm, 5.0, 5.0, TrapezoidIntegrator(), 50, 1e-15)
        self.assertAlmostEqual(0.003496517644384083, float(result.getValue()), delta=1e-18)

    # --- Field (Binary64) test cases ---

    def test_ChanTestCase01Field(self):
        result = self.method.compute(Binary64(0), Binary64(10), Binary64(25), Binary64(50), Binary64(5))
        self.assertAlmostEqual(9.741e-3, float(result.getValue().getReal()), delta=1e-6)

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
        self.assertAlmostEqual(7.2003e-5, float(result.getValue().getReal()), delta=1e-9)

    def test_CdmTestCase1Field(self):
        result = self.method.compute(Binary64(-752.672701), Binary64(644.939441),
                                     Binary64(445.859950), Binary64(6095.858688), Binary64(3.5))
        self.assertAlmostEqual(5.3904e-7, float(result.getValue().getReal()), delta=1e-11)

    def test_CdmTestCase2Field(self):
        result = self.method.compute(Binary64(-692.362272), Binary64(4475.456261),
                                     Binary64(193.454603), Binary64(562.027293), Binary64(13.2))
        self.assertAlmostEqual(2.2795e-20, float(result.getValue().getReal()), delta=1e-24)

    def test_AlfanoTestCase3Field(self):
        result = self.method.compute(Binary64(-3.8872073), Binary64(0.1591646),
                                     Binary64(1.4101830), Binary64(114.2585190), Binary64(15))
        self.assertAlmostEqual(1.0038e-1, float(result.getValue().getReal()), delta=1e-5)

    # AlfanoTestCase5Field is @Disabled (numerically unstable)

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
        self.assertAlmostEqual(exact_result, taylor_result, delta=1e-16)

    def testReturnValueCloseToUnmodifiedCase210Field(self):
        rows = ArmellinUtils.load_armellin_data("resources/collision-resources/data.csv")
        row_index = 209
        row = rows[row_index]

        field = Binary64Field.getInstance()
        frame = FramesFactory.getGCRF()
        date = FieldAbsoluteDate(field)
        mu = Binary64(Constants.IERS2010_EARTH_MU)

        half_combined_radius = Binary64(row['miss_distance'] * 500.0)

        pp = row['primary_pos']
        pv = row['primary_vel']
        primary = FieldCartesianOrbit(
            FieldPVCoordinates(
                FieldVector3D(Binary64(pp[0]), Binary64(pp[1]), Binary64(pp[2])),
                FieldVector3D(Binary64(pv[0]), Binary64(pv[1]), Binary64(pv[2]))),
            frame, date, mu)
        crr, ctt, cnn, crt, crn, ctn = row['primary_cov']
        primary_cov_data = [
            [Binary64(crr), Binary64(crt), Binary64(crn), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(crt), Binary64(ctt), Binary64(ctn), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(crn), Binary64(ctn), Binary64(cnn), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
        ]
        primary_covariance = FieldStateCovariance(BlockFieldMatrix(primary_cov_data), date, LOFType.QSW_INERTIAL)

        sp = row['secondary_pos']
        sv = row['secondary_vel']
        secondary = FieldCartesianOrbit(
            FieldPVCoordinates(
                FieldVector3D(Binary64(sp[0]), Binary64(sp[1]), Binary64(sp[2])),
                FieldVector3D(Binary64(sv[0]), Binary64(sv[1]), Binary64(sv[2]))),
            frame, date, mu)
        crr2, ctt2, cnn2, crt2, crn2, ctn2 = row['secondary_cov']
        secondary_cov_data = [
            [Binary64(crr2), Binary64(crt2), Binary64(crn2), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(crt2), Binary64(ctt2), Binary64(ctn2), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(crn2), Binary64(ctn2), Binary64(cnn2), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
        ]
        secondary_covariance = FieldStateCovariance(BlockFieldMatrix(secondary_cov_data), date, LOFType.QSW_INERTIAL)

        patera = Patera2005()
        result = patera.compute(primary, primary_covariance, half_combined_radius,
                                secondary, secondary_covariance, half_combined_radius)
        self.assertAlmostEqual(0.0012768565222964375, float(result.getValue().getReal()), delta=1e-19)

    def testComputeProbabilityFromACdmField(self):
        field = Binary64Field.getInstance()
        data = DataSource(File("resources/ccsds/cdm/ION_SCV8_vs_STARLINK_1233.txt"))
        cdm = ParserBuilder().buildCdmParser().parseMessage(data)
        custom_method = Patera2005()
        result = custom_method.compute(cdm, Binary64(5.0), Binary64(5.0),
                                       FieldTrapezoidIntegrator(field), 55, 1e-15)
        self.assertAlmostEqual(0.0034965176443840836, float(result.getValue().getReal()), delta=2e-18)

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
