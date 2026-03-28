# Chan1997Test.py
# Python translation of Chan1997Test.java
# Tests Chan (1997) probability of collision method with various test cases.

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import DSFactory  # noqa: E402
from org.hipparchus.util import Binary64  # noqa: E402
from org.orekit.ssa.collision.shorttermencounter.probability.twod import Chan1997  # noqa: E402


class Chan1997Test(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.method = Chan1997()

    # --- Non-field Chan test cases ---

    def test_ChanTestCase01(self):
        result = self.method.compute(0, 10, 25, 50, 5)
        self.assertAlmostEqual(9.754e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase02(self):
        result = self.method.compute(10, 0, 25, 50, 5)
        self.assertAlmostEqual(9.189e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase03(self):
        result = self.method.compute(0, 10, 25, 75, 5)
        self.assertAlmostEqual(6.586e-3, float(result.getValue()), delta=1e-6)

    def test_ChanTestCase04(self):
        result = self.method.compute(10, 0, 25, 75, 5)
        self.assertAlmostEqual(6.135e-3, float(result.getValue()), delta=1e-6)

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
        self.assertAlmostEqual(3.216e-27, float(result.getValue()), delta=1e-30)

    def test_ChanTestCase09(self):
        result = self.method.compute(0, 10000, 1000, 10000, 10)
        self.assertAlmostEqual(3.033e-6, float(result.getValue()), delta=1e-9)

    def test_ChanTestCase10(self):
        result = self.method.compute(10000, 0, 1000, 10000, 10)
        self.assertAlmostEqual(9.645e-28, float(result.getValue()), delta=1e-31)

    def test_ChanTestCase11(self):
        result = self.method.compute(0, 5000, 1000, 3000, 50)
        self.assertAlmostEqual(1.039e-4, float(result.getValue()), delta=1e-7)

    def test_ChanTestCase12(self):
        result = self.method.compute(5000, 0, 1000, 3000, 50)
        self.assertAlmostEqual(1.556e-9, float(result.getValue()), delta=1e-12)

    def test_CsmTestCase1(self):
        result = self.method.compute(84.875546, 60.583685, 57.918666, 152.8814468, 10.3)
        self.assertAlmostEqual(1.8934e-3, float(result.getValue()), delta=1e-7)

    def test_CsmTestCase2(self):
        result = self.method.compute(-81.618369, 115.055899, 15.988242, 5756.840725, 1.3)
        self.assertAlmostEqual(2.0135e-11, float(result.getValue()), delta=1e-15)

    def test_CsmTestCase3(self):
        result = self.method.compute(102.177247, 693.405893, 94.230921, 643.409272, 5.3)
        self.assertAlmostEqual(7.2000e-5, float(result.getValue()), delta=1e-9)

    def test_CdmTestCase1(self):
        result = self.method.compute(-752.672701, 644.939441, 445.859950, 6095.858688, 3.5)
        self.assertAlmostEqual(5.3903e-7, float(result.getValue()), delta=1e-11)

    def test_CdmTestCase2(self):
        result = self.method.compute(-692.362272, 4475.456261, 193.454603, 562.027293, 13.2)
        self.assertAlmostEqual(2.2880e-20, float(result.getValue()), delta=1e-24)

    def test_AlfanoTestCase3(self):
        result = self.method.compute(-3.8872073, 0.1591646, 1.4101830, 114.2585190, 15)
        self.assertAlmostEqual(3.1264e-2, float(result.getValue()), delta=1e-6)

    def test_AlfanoTestCase5(self):
        result = self.method.compute(-1.2217895, 2.1230067, 0.0373279, 177.8109003, 10)
        self.assertAlmostEqual(1.7346e-202, float(result.getValue()), delta=1e-206)

    # --- Field (Binary64) test cases ---

    def test_ChanTestCase01FieldField(self):
        result = self.method.compute(Binary64(0), Binary64(10), Binary64(25), Binary64(50), Binary64(5))
        self.assertAlmostEqual(9.754e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase02Field(self):
        result = self.method.compute(Binary64(10), Binary64(0), Binary64(25), Binary64(50), Binary64(5))
        self.assertAlmostEqual(9.189e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase03Field(self):
        result = self.method.compute(Binary64(0), Binary64(10), Binary64(25), Binary64(75), Binary64(5))
        self.assertAlmostEqual(6.586e-3, float(result.getValue().getReal()), delta=1e-6)

    def test_ChanTestCase04Field(self):
        result = self.method.compute(Binary64(10), Binary64(0), Binary64(25), Binary64(75), Binary64(5))
        self.assertAlmostEqual(6.135e-3, float(result.getValue().getReal()), delta=1e-6)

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
        self.assertAlmostEqual(3.216e-27, float(result.getValue().getReal()), delta=1e-30)

    def test_ChanTestCase09Field(self):
        result = self.method.compute(Binary64(0), Binary64(10000), Binary64(1000), Binary64(10000), Binary64(10))
        self.assertAlmostEqual(3.033e-6, float(result.getValue().getReal()), delta=1e-9)

    def test_ChanTestCase10Field(self):
        result = self.method.compute(Binary64(10000), Binary64(0), Binary64(1000), Binary64(10000), Binary64(10))
        self.assertAlmostEqual(9.645e-28, float(result.getValue().getReal()), delta=1e-31)

    def test_ChanTestCase11Field(self):
        result = self.method.compute(Binary64(0), Binary64(5000), Binary64(1000), Binary64(3000), Binary64(50))
        self.assertAlmostEqual(1.039e-4, float(result.getValue().getReal()), delta=1e-7)

    def test_ChanTestCase12Field(self):
        result = self.method.compute(Binary64(5000), Binary64(0), Binary64(1000), Binary64(3000), Binary64(50))
        self.assertAlmostEqual(1.556e-9, float(result.getValue().getReal()), delta=1e-12)

    def test_CsmTestCase1Field(self):
        result = self.method.compute(Binary64(84.875546), Binary64(60.583685),
                                     Binary64(57.918666), Binary64(152.8814468), Binary64(10.3))
        self.assertAlmostEqual(1.8934e-3, float(result.getValue().getReal()), delta=1e-7)

    def test_CsmTestCase2Field(self):
        result = self.method.compute(Binary64(-81.618369), Binary64(115.055899),
                                     Binary64(15.988242), Binary64(5756.840725), Binary64(1.3))
        self.assertAlmostEqual(2.0135e-11, float(result.getValue().getReal()), delta=1e-15)

    def test_CsmTestCase3Field(self):
        result = self.method.compute(Binary64(102.177247), Binary64(693.405893),
                                     Binary64(94.230921), Binary64(643.409272), Binary64(5.3))
        self.assertAlmostEqual(7.2000e-5, float(result.getValue().getReal()), delta=1e-9)

    def test_CdmTestCase1Field(self):
        result = self.method.compute(Binary64(-752.672701), Binary64(644.939441),
                                     Binary64(445.859950), Binary64(6095.858688), Binary64(3.5))
        self.assertAlmostEqual(5.3903e-7, float(result.getValue().getReal()), delta=1e-11)

    def test_CdmTestCase2Field(self):
        result = self.method.compute(Binary64(-692.362272), Binary64(4475.456261),
                                     Binary64(193.454603), Binary64(562.027293), Binary64(13.2))
        self.assertAlmostEqual(2.2880e-20, float(result.getValue().getReal()), delta=1e-24)

    def test_AlfanoTestCase3Field(self):
        result = self.method.compute(Binary64(-3.8872073), Binary64(0.1591646),
                                     Binary64(1.4101830), Binary64(114.2585190), Binary64(15))
        self.assertAlmostEqual(3.1264e-2, float(result.getValue().getReal()), delta=1e-6)

    def test_AlfanoTestCase5Field(self):
        result = self.method.compute(Binary64(-1.2217895), Binary64(2.1230067),
                                     Binary64(0.0373279), Binary64(177.8109003), Binary64(10))
        self.assertAlmostEqual(1.7346e-202, float(result.getValue().getReal()), delta=1e-206)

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
        self.assertAlmostEqual(exact_result, taylor_result, delta=1e-18)


if __name__ == '__main__':
    unittest.main()
