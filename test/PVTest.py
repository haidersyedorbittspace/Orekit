# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.PVTest

import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JArray, JDouble  # noqa: E402
from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.stat.descriptive import StreamingStatistics  # noqa: E402
from org.hipparchus.stat.descriptive.rank import Median  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.estimation.measurements import ObservableSatellite, PV  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Differentiation  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from PVMeasurementCreator import PVMeasurementCreator  # noqa: E402


class PVTest(unittest.TestCase):

    def test_values(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, PVMeasurementCreator(), 1.0, 3.0, 300.0)

        propagator.clearStepHandlers()

        pv_diff_stat = [StreamingStatistics() for _ in range(6)]

        for measurement in measurements:
            date_meas = measurement.getDate()
            state = propagator.propagate(date_meas)
            estimated = measurement.estimateWithoutDerivatives([state])

            for i in range(6):
                pv_diff_stat[i].addValue(abs(estimated.getEstimatedValue()[i] - measurement.getObservedValue()[i]))

        for i in range(3):
            self.assertAlmostEqual(0.0, pv_diff_stat[i].getMean(), delta=3.74e-7)
            self.assertAlmostEqual(0.0, pv_diff_stat[i].getStandardDeviation(), delta=2.21e-7)
            self.assertAlmostEqual(0.0, pv_diff_stat[i + 3].getMean(), delta=1.29e-10)
            self.assertAlmostEqual(0.0, pv_diff_stat[i + 3].getStandardDeviation(), delta=7.82e-11)

        self.assertEqual(PV.MEASUREMENT_TYPE, measurements[0].getMeasurementType())

    def test_state_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, PVMeasurementCreator(), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        errors_p = []
        errors_v = []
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
                        if j < 3:
                            errors_p.append(rel_error)
                        else:
                            errors_v.append(rel_error)

        self.assertAlmostEqual(0.0, Median().evaluate(errors_p), delta=2.1e-10)
        self.assertAlmostEqual(0.0, Median().evaluate(errors_v), delta=2.1e-10)

    def test_pv_with_single_standard_deviations(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        velocity = context.initialOrbit.getPVCoordinates().getVelocity()
        date = context.initialOrbit.getDate()
        sigma_p = 10.0
        sigma_v = 0.1
        base_weight = 0.5

        p_ref = [[0.0] * 6 for _ in range(6)]
        for i in range(3):
            p_ref[i][i] = sigma_p ** 2
            p_ref[i + 3][i + 3] = sigma_v ** 2
        corr_ref = [[1.0 if i == j else 0.0 for j in range(6)] for i in range(6)]

        sats = [ObservableSatellite(0), ObservableSatellite(2)]
        pvs = [
            PV(date, position, velocity, sigma_p, sigma_v, base_weight, sats[0]),
            PV(date, position, velocity, sigma_p, sigma_v, base_weight, sats[1]),
        ]

        eps = 1e-20
        for k, pv in enumerate(pvs):
            self.assertEqual(sats[k].getPropagatorIndex(), pv.getSatellites().get(0).getPropagatorIndex())
            for i in range(6):
                self.assertAlmostEqual(base_weight, pv.getBaseWeight()[i], delta=eps)
            for i in range(3):
                self.assertAlmostEqual(sigma_p, pv.getTheoreticalStandardDeviation()[i], delta=eps)
                self.assertAlmostEqual(sigma_v, pv.getTheoreticalStandardDeviation()[i + 3], delta=eps)

            P = pv.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(6)] for i in range(6)])
            P_ref = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref).getNorm1(), delta=eps)

            corr = pv.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(6)] for i in range(6)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_pv_with_vector_standard_deviations(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        velocity = context.initialOrbit.getPVCoordinates().getVelocity()
        date = context.initialOrbit.getDate()
        sigma_p = [10.0, 20.0, 30.0]
        sigma_v = [0.1, 0.2, 0.3]
        sigma_pv = [10.0, 20.0, 30.0, 0.1, 0.2, 0.3]
        base_weight = 0.5

        p_ref = [[0.0] * 6 for _ in range(6)]
        for i in range(3):
            p_ref[i][i] = sigma_p[i] ** 2
            p_ref[i + 3][i + 3] = sigma_v[i] ** 2
        corr_ref = [[1.0 if i == j else 0.0 for j in range(6)] for i in range(6)]

        sats = [ObservableSatellite(0), ObservableSatellite(2), ObservableSatellite(0), ObservableSatellite(10)]

        sp_java = JArray(JDouble)(sigma_p)
        sv_java = JArray(JDouble)(sigma_v)
        spv_java = JArray(JDouble)(sigma_pv)

        pvs = [
            PV(date, position, velocity, sp_java, sv_java, base_weight, sats[0]),
            PV(date, position, velocity, sp_java, sv_java, base_weight, sats[1]),
            PV(date, position, velocity, spv_java, base_weight, sats[2]),
            PV(date, position, velocity, spv_java, base_weight, sats[3]),
        ]

        eps = 1e-20
        for k, pv in enumerate(pvs):
            self.assertEqual(sats[k].getPropagatorIndex(), pv.getSatellites().get(0).getPropagatorIndex())
            for i in range(6):
                self.assertAlmostEqual(base_weight, pv.getBaseWeight()[i], delta=eps)
            for i in range(3):
                self.assertAlmostEqual(sigma_p[i], pv.getTheoreticalStandardDeviation()[i], delta=eps)
                self.assertAlmostEqual(sigma_v[i], pv.getTheoreticalStandardDeviation()[i + 3], delta=eps)

            P = pv.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(6)] for i in range(6)])
            P_ref = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref).getNorm1(), delta=eps)

            corr = pv.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(6)] for i in range(6)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_pv_with_two_covariance_matrices(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        velocity = context.initialOrbit.getPVCoordinates().getVelocity()
        date = context.initialOrbit.getDate()
        position_p = [[100.0, 400.0, 1200.0], [400.0, 400.0, 1800.0], [1200.0, 1800.0, 900.0]]
        velocity_p = [[0.01, 0.04, 0.12], [0.04, 0.04, 0.18], [0.12, 0.18, 0.09]]
        base_weight = 0.5

        p_ref = [[0.0] * 6 for _ in range(6)]
        for i in range(3):
            for j in range(i, 3):
                p_ref[i][j] = position_p[i][j]
                p_ref[j][i] = position_p[i][j]
                p_ref[i + 3][j + 3] = velocity_p[i][j]
                p_ref[j + 3][i + 3] = velocity_p[i][j]

        corr_ref3 = [[1.0, 2.0, 4.0], [2.0, 1.0, 3.0], [4.0, 3.0, 1.0]]
        corr_ref = [[0.0] * 6 for _ in range(6)]
        for i in range(3):
            for j in range(i, 3):
                corr_ref[i][j] = corr_ref3[i][j]
                corr_ref[j][i] = corr_ref3[i][j]
                corr_ref[i + 3][j + 3] = corr_ref3[i][j]
                corr_ref[j + 3][i + 3] = corr_ref3[i][j]

        sats = [ObservableSatellite(0), ObservableSatellite(2)]
        sigma_p = [10.0, 20.0, 30.0]
        sigma_v = [0.1, 0.2, 0.3]

        pos_p_java = JArray(JArray(JDouble))([[JDouble(position_p[i][j]) for j in range(3)] for i in range(3)])
        vel_p_java = JArray(JArray(JDouble))([[JDouble(velocity_p[i][j]) for j in range(3)] for i in range(3)])

        pvs = [
            PV(date, position, velocity, pos_p_java, vel_p_java, base_weight, sats[0]),
            PV(date, position, velocity, pos_p_java, vel_p_java, base_weight, sats[1]),
        ]

        eps = 6.7e-16
        for k, pv in enumerate(pvs):
            self.assertEqual(sats[k].getPropagatorIndex(), pv.getSatellites().get(0).getPropagatorIndex())
            for i in range(6):
                self.assertAlmostEqual(base_weight, pv.getBaseWeight()[i], delta=eps)
            for i in range(3):
                self.assertAlmostEqual(sigma_p[i], pv.getTheoreticalStandardDeviation()[i], delta=eps)
                self.assertAlmostEqual(sigma_v[i], pv.getTheoreticalStandardDeviation()[i + 3], delta=eps)

            P = pv.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(6)] for i in range(6)])
            P_ref = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref).getNorm1(), delta=eps)

            corr = pv.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(6)] for i in range(6)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_pv_with_covariance_matrix(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        velocity = context.initialOrbit.getPVCoordinates().getVelocity()
        date = context.initialOrbit.getDate()
        sigma_pv = [10.0, 20.0, 30.0, 0.1, 0.2, 0.3]
        base_weight = 0.5

        corr_ref = [[0.0] * 6 for _ in range(6)]
        for i in range(6):
            for j in range(6):
                corr_ref[i][j] = 1.0 if i == j else (i + j + 1)

        p_ref = [[corr_ref[i][j] * sigma_pv[i] * sigma_pv[j] for j in range(6)] for i in range(6)]

        sats = [ObservableSatellite(0), ObservableSatellite(2)]

        p_ref_java = JArray(JArray(JDouble))([[JDouble(p_ref[i][j]) for j in range(6)] for i in range(6)])

        pvs = [
            PV(date, position, velocity, p_ref_java, base_weight, sats[0]),
            PV(date, position, velocity, p_ref_java, base_weight, sats[1]),
        ]

        eps = 1.8e-15
        for k, pv in enumerate(pvs):
            self.assertEqual(sats[k].getPropagatorIndex(), pv.getSatellites().get(0).getPropagatorIndex())
            for i in range(6):
                self.assertAlmostEqual(base_weight, pv.getBaseWeight()[i], delta=eps)
            for i in range(6):
                self.assertAlmostEqual(sigma_pv[i], pv.getTheoreticalStandardDeviation()[i], delta=eps)

            P = pv.getCovarianceMatrix()
            P_mat = MatrixUtils.createRealMatrix([[P[i][j] for j in range(6)] for i in range(6)])
            P_ref = MatrixUtils.createRealMatrix(p_ref)
            self.assertAlmostEqual(0.0, P_mat.subtract(P_ref).getNorm1(), delta=eps)

            corr = pv.getCorrelationCoefficientsMatrix()
            corr_mat = MatrixUtils.createRealMatrix([[corr[i][j] for j in range(6)] for i in range(6)])
            corr_ref_mat = MatrixUtils.createRealMatrix(corr_ref)
            self.assertAlmostEqual(0.0, corr_mat.subtract(corr_ref_mat).getNorm1(), delta=eps)

    def test_exceptions(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        position = context.initialOrbit.getPosition()
        velocity = context.initialOrbit.getPVCoordinates().getVelocity()
        date = context.initialOrbit.getDate()
        weight = 1.0

        # Build with two 3-sized vectors, second wrong size
        try:
            sp = JArray(JDouble)([0.0, 0.0, 0.0])
            sv_bad = JArray(JDouble)([1.0])
            PV(date, position, velocity, sp, sv_bad, weight, ObservableSatellite(0))
            self.fail("An OrekitException should have been thrown")
        except OrekitException:
            pass

        # Build with one 6-sized vector of wrong size (only 3)
        try:
            s_bad = JArray(JDouble)([0.0, 0.0, 0.0])
            PV(date, position, velocity, s_bad, weight, ObservableSatellite(0))
            self.fail("An OrekitException should have been thrown")
        except OrekitException:
            pass

        # Build with two 3x3 matrices of wrong size (2x2)
        try:
            bad_mat = JArray(JArray(JDouble))([[JDouble(0.0), JDouble(0.0)], [JDouble(0.0), JDouble(0.0)]])
            PV(date, position, velocity, bad_mat, bad_mat, weight, ObservableSatellite(0))
            self.fail("An OrekitException should have been thrown")
        except OrekitException:
            pass

        # Build with one 6x6 matrix of wrong size (2x2)
        try:
            bad_mat = JArray(JArray(JDouble))([[JDouble(0.0), JDouble(0.0)], [JDouble(0.0), JDouble(0.0)]])
            PV(date, position, velocity, bad_mat, weight, ObservableSatellite(0))
            self.fail("An OrekitException should have been thrown")
        except OrekitException:
            pass


if __name__ == '__main__':
    unittest.main()
