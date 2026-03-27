# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.PositionTest

import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.stat.descriptive import StreamingStatistics  # noqa: E402
from org.hipparchus.stat.descriptive.rank import Median  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.estimation.measurements import ObservableSatellite, Position  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Differentiation  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from PositionMeasurementCreator import PositionMeasurementCreator  # noqa: E402


class PositionTest(unittest.TestCase):

    def test_values(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, PositionMeasurementCreator(), 1.0, 3.0, 300.0)

        propagator.clearStepHandlers()

        pv_diff_stat = [StreamingStatistics() for _ in range(3)]

        for measurement in measurements:
            date_meas = measurement.getDate()
            state = propagator.propagate(date_meas)
            estimated = measurement.estimateWithoutDerivatives([state])

            for i in range(3):
                pv_diff_stat[i].addValue(abs(estimated.getEstimatedValue()[i] - measurement.getObservedValue()[i]))

        for i in range(3):
            self.assertAlmostEqual(0.0, pv_diff_stat[i].getMean(), delta=3.8e-7)
            self.assertAlmostEqual(0.0, pv_diff_stat[i].getStandardDeviation(), delta=2.3e-7)

        self.assertEqual(Position.MEASUREMENT_TYPE, measurements[0].getMeasurementType())

    def test_state_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, PositionMeasurementCreator(), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        errors_p = []
        for measurement in measurements:
            date = measurement.getDate()
            state = propagator.propagate(date)
            jacobian = measurement.estimate(0, 0, [state]).getStateDerivatives(0)

            fd_jacobian = Differentiation.differentiate(
                lambda s: measurement.estimateWithoutDerivatives([s]).getEstimatedValue(),
                measurement.getDimension(),
                propagator.getAttitudeProvider(),
                OrbitType.CARTESIAN, PositionAngleType.TRUE, 1.0, 3).value(state)

            self.assertEqual(len(fd_jacobian), len(jacobian))
            self.assertEqual(len(fd_jacobian[0]), len(jacobian[0]))
            for i in range(len(jacobian)):
                for j in range(len(jacobian[i])):
                    fd = float(fd_jacobian[i][j])
                    if fd != 0.0:
                        rel_error = abs((fd - float(jacobian[i][j])) / fd)
                        errors_p.append(rel_error)

        self.assertAlmostEqual(0.0, Median().evaluate(errors_p), delta=2.1e-100)

    def test_position_with_single_standard_deviations(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        date = context.initialOrbit.getDate()
        sigma_p = 10.0
        base_weight = 0.5

        p_ref = [[0.0] * 3 for _ in range(3)]
        for i in range(3):
            p_ref[i][i] = sigma_p ** 2
        corr_ref = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]

        sats = [ObservableSatellite(0), ObservableSatellite(2)]
        ps = [
            Position(date, position, sigma_p, base_weight, sats[0]),
            Position(date, position, sigma_p, base_weight, sats[1]),
        ]

        eps = 1e-20
        for k, p in enumerate(ps):
            self.assertEqual(sats[k].getPropagatorIndex(), p.getSatellites().get(0).getPropagatorIndex())
            for i in range(3):
                self.assertAlmostEqual(base_weight, p.getBaseWeight()[i], delta=eps)
            for i in range(3):
                self.assertAlmostEqual(sigma_p, p.getTheoreticalStandardDeviation()[i], delta=eps)

            P = p.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(3)] for i in range(3)])
            P_ref_mat = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref_mat).getNorm1(), delta=eps)

            corr = p.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(3)] for i in range(3)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_position_with_vector_standard_deviations(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        date = context.initialOrbit.getDate()
        sigma_p = [10.0, 20.0, 30.0]
        base_weight = 0.5

        p_ref = [[0.0] * 3 for _ in range(3)]
        for i in range(3):
            p_ref[i][i] = sigma_p[i] ** 2
        corr_ref = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]

        sats = [ObservableSatellite(0), ObservableSatellite(2)]

        from jpype import JArray, JDouble  # noqa: E402
        sigma_java = JArray(JDouble)(sigma_p)

        ps = [
            Position(date, position, sigma_java, base_weight, sats[0]),
            Position(date, position, sigma_java, base_weight, sats[1]),
        ]

        eps = 1e-20
        for k, p in enumerate(ps):
            self.assertEqual(sats[k].getPropagatorIndex(), p.getSatellites().get(0).getPropagatorIndex())
            for i in range(3):
                self.assertAlmostEqual(base_weight, p.getBaseWeight()[i], delta=eps)
            for i in range(3):
                self.assertAlmostEqual(sigma_p[i], p.getTheoreticalStandardDeviation()[i], delta=eps)

            P = p.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(3)] for i in range(3)])
            P_ref_mat = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref_mat).getNorm1(), delta=eps)

            corr = p.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(3)] for i in range(3)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_position_with_covariance_matrix(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        date = context.initialOrbit.getDate()
        position_p = [[100.0, 400.0, 1200.0], [400.0, 400.0, 1800.0], [1200.0, 1800.0, 900.0]]
        base_weight = 0.5

        p_ref = [[position_p[min(i, j)][max(i, j)] for j in range(3)] for i in range(3)]
        corr_ref3 = [[1.0, 2.0, 4.0], [2.0, 1.0, 3.0], [4.0, 3.0, 1.0]]
        corr_ref = [[corr_ref3[min(i, j)][max(i, j)] for j in range(3)] for i in range(3)]

        sats = [ObservableSatellite(0), ObservableSatellite(2)]
        sigma_p = [10.0, 20.0, 30.0]

        from jpype import JArray, JDouble  # noqa: E402
        pos_p_java = JArray(JArray(JDouble))([[JDouble(position_p[i][j]) for j in range(3)] for i in range(3)])

        ps = [
            Position(date, position, pos_p_java, base_weight, sats[0]),
            Position(date, position, pos_p_java, base_weight, sats[1]),
        ]

        eps = 6.7e-16
        for k, p in enumerate(ps):
            self.assertEqual(sats[k].getPropagatorIndex(), p.getSatellites().get(0).getPropagatorIndex())
            for i in range(3):
                self.assertAlmostEqual(base_weight, p.getBaseWeight()[i], delta=eps)
            for i in range(3):
                self.assertAlmostEqual(sigma_p[i], p.getTheoreticalStandardDeviation()[i], delta=eps)

            P = p.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(3)] for i in range(3)])
            P_ref_mat = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref_mat).getNorm1(), delta=eps)

            corr = p.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(3)] for i in range(3)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_exceptions(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        date = context.initialOrbit.getDate()
        weight = 1.0

        from jpype import JArray, JDouble  # noqa: E402

        try:
            bad_sigma = JArray(JDouble)([1.0])
            Position(date, position, bad_sigma, weight, ObservableSatellite(0))
            self.fail("An OrekitException should have been thrown")
        except OrekitException:
            pass

        try:
            bad_cov = JArray(JArray(JDouble))([[JDouble(0.0), JDouble(0.0)], [JDouble(0.0), JDouble(0.0)]])
            Position(date, position, bad_cov, weight, ObservableSatellite(0))
            self.fail("An OrekitException should have been thrown")
        except OrekitException:
            pass


if __name__ == '__main__':
    unittest.main()
