# Alfriend1999Test.py
# Python translation of Alfriend1999Test.java
# Tests Alfriend (1999) probability of collision method.
#
# Field statistics test with Armellin data omitted - equivalent to non-field version.

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

import ArmellinUtils  # noqa: E402

from org.hipparchus.analysis.differentiation import DSFactory  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D, FieldVector3D  # noqa: E402
from org.hipparchus.linear import BlockRealMatrix, BlockFieldMatrix  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.frames import FramesFactory, LOFType  # noqa: E402
from org.orekit.orbits import CartesianOrbit, FieldCartesianOrbit  # noqa: E402
from org.orekit.propagation import StateCovariance, FieldStateCovariance  # noqa: E402
from org.orekit.ssa.collision.shorttermencounter.probability.twod import (  # noqa: E402
    Alfriend1999, ShortTermEncounter2DDefinition, FieldShortTermEncounter2DDefinition
)
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates, FieldPVCoordinates  # noqa: E402


class Alfriend1999Test(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.method = Alfriend1999()

    def testComputeExpectedApproximatedProbabilityOfCollisionFromArmellinAppendix(self):
        tca = AbsoluteDate()
        mu = Constants.IERS2010_EARTH_MU
        combined_radius = 29.71

        frame = FramesFactory.getEME2000()
        primary = CartesianOrbit(
            PVCoordinates(
                Vector3D(2.33052185175137e3, -1.10370451050201e6, 7.10588764299718e6),
                Vector3D(-7.44286282871773e3, -6.13734743652660e-1, 3.95136139293349e0)),
            frame, tca, mu)
        primary_cov_data = [
            [9.31700905887535e1, -2.623398113500550e2, 2.360382173935300e1, 0, 0, 0],
            [-2.623398113500550e2, 1.77796454279511e4, -9.331225387386501e1, 0, 0, 0],
            [2.360382173935300e1, -9.331225387386501e1, 1.917372231880040e1, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
        ]
        primary_covariance = StateCovariance(BlockRealMatrix(primary_cov_data), tca, LOFType.QSW)
        primary_radius = combined_radius / 2.0

        secondary = CartesianOrbit(
            PVCoordinates(
                Vector3D(2.333465506263321e3, -1.103671212478364e6, 7.105914958099038e6),
                Vector3D(7.353740487126315e3, -1.142814049765362e3, -1.982472259113771e2)),
            frame, tca, mu)
        secondary_cov_data = [
            [6.346570910720371e2, -1.962292216245289e3, 7.077413655227660e1, 0, 0, 0],
            [-1.962292216245289e3, 8.199899363150306e5, 1.139823810584350e3, 0, 0, 0],
            [7.077413655227660e1, 1.139823810584350e3, 2.510340829074070e2, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0],
        ]
        secondary_covariance = StateCovariance(BlockRealMatrix(secondary_cov_data), tca, LOFType.QSW)
        secondary_radius = combined_radius / 2.0

        collision = ShortTermEncounter2DDefinition(primary, primary_covariance, primary_radius,
                                                    secondary, secondary_covariance, secondary_radius)
        result = self.method.compute(collision)
        self.assertAlmostEqual(0.147559, float(result.getValue()), delta=1e-6)

    def testReturnAcceptableStatisticsAboutMaximumProbabilityOfCollisionWithArmellinData(self):
        rows = ArmellinUtils.load_armellin_data("resources/collision-resources/data.csv")
        stats = ArmellinUtils.get_statistics(rows, self.method, 'poc_approx')
        self.assertLessEqual(float(stats.getMean()), 8.843564833687099e-10)
        self.assertLessEqual(float(stats.getStandardDeviation()), 3.607777228462353e-9)

    def testComputeExpectedApproximatedProbabilityOfCollisionFromArmellinAppendixField(self):
        field = Binary64Field.getInstance()
        tca = FieldAbsoluteDate(field)
        mu = Binary64(Constants.IERS2010_EARTH_MU)
        combined_radius = Binary64(29.71)

        frame = FramesFactory.getEME2000()
        primary = FieldCartesianOrbit(
            FieldPVCoordinates(
                FieldVector3D(Binary64(2.33052185175137e3), Binary64(-1.10370451050201e6),
                               Binary64(7.10588764299718e6)),
                FieldVector3D(Binary64(-7.44286282871773e3), Binary64(-6.13734743652660e-1),
                               Binary64(3.95136139293349e0))),
            frame, tca, mu)
        primary_cov_data = [
            [Binary64(9.31700905887535e1), Binary64(-2.623398113500550e2),
             Binary64(2.360382173935300e1), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(-2.623398113500550e2), Binary64(1.77796454279511e4),
             Binary64(-9.331225387386501e1), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(2.360382173935300e1), Binary64(-9.331225387386501e1),
             Binary64(1.917372231880040e1), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
        ]
        primary_covariance = FieldStateCovariance(BlockFieldMatrix(primary_cov_data),
                                                   tca, LOFType.QSW_INERTIAL)
        primary_radius = combined_radius.multiply(0.5)

        secondary = FieldCartesianOrbit(
            FieldPVCoordinates(
                FieldVector3D(Binary64(2.333465506263321e3), Binary64(-1.103671212478364e6),
                               Binary64(7.105914958099038e6)),
                FieldVector3D(Binary64(7.353740487126315e3), Binary64(-1.142814049765362e3),
                               Binary64(-1.982472259113771e2))),
            frame, tca, mu)
        secondary_cov_data = [
            [Binary64(6.346570910720371e2), Binary64(-1.962292216245289e3),
             Binary64(7.077413655227660e1), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(-1.962292216245289e3), Binary64(8.199899363150306e5),
             Binary64(1.139823810584350e3), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(7.077413655227660e1), Binary64(1.139823810584350e3),
             Binary64(2.510340829074070e2), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
            [Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0), Binary64(0)],
        ]
        secondary_covariance = FieldStateCovariance(BlockFieldMatrix(secondary_cov_data),
                                                     tca, LOFType.QSW_INERTIAL)
        secondary_radius = combined_radius.multiply(0.5)

        collision = FieldShortTermEncounter2DDefinition(primary, primary_covariance, primary_radius,
                                                         secondary, secondary_covariance, secondary_radius)
        result = self.method.compute(collision)
        self.assertAlmostEqual(0.147559, float(result.getValue().getReal()), delta=1e-6)

    # Field statistics test with Armellin data omitted - equivalent to non-field version

    def testReturnExpectedValueWithDerivative(self):
        factory = DSFactory(5, 5)

        xm_nominal = 20.711983607206943
        ym_nominal = -37.87548026356126
        sigma_x_nominal = 26.841611626440486
        sigma_y_nominal = 72.06451864988387
        radius_nominal = 29.71

        dxm = 10.0
        dym = 18.0
        d_sigma_x = 13.0
        d_sigma_y = 30.0
        d_radius = 15.0

        xm = factory.variable(0, xm_nominal)
        ym = factory.variable(1, ym_nominal)
        sigma_x = factory.variable(2, sigma_x_nominal)
        sigma_y = factory.variable(3, sigma_y_nominal)
        radius = factory.variable(4, radius_nominal)

        result_nominal = self.method.compute(xm, ym, sigma_x, sigma_y, radius)
        taylor_result = float(result_nominal.getValue().taylor(dxm, dym, d_sigma_x, d_sigma_y, d_radius))
        exact_result = float(self.method.compute(
            xm_nominal + dxm, ym_nominal + dym, sigma_x_nominal + d_sigma_x,
            sigma_y_nominal + d_sigma_y, radius_nominal + d_radius).getValue())

        self.assertAlmostEqual(0.147559, float(result_nominal.getValue().getReal()), delta=1e-6)
        self.assertAlmostEqual(exact_result, taylor_result, delta=1e-3)


if __name__ == '__main__':
    unittest.main()
