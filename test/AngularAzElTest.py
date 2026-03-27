# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.AngularAzElTest

import sys
import math
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JImplements, JOverride  # noqa: E402
from org.hipparchus.stat.descriptive import StreamingStatistics  # noqa: E402
from org.hipparchus.stat.descriptive.rank import Median  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements import AbstractMeasurement, AngularAzEl  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.utils import Differentiation, ParameterDriver, ParameterFunction  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from AngularAzElMeasurementCreator import AngularAzElMeasurementCreator  # noqa: E402


class AngularAzElTest(unittest.TestCase):

    def test_values(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularAzElMeasurementCreator(context), 0.25, 3.0, 600.0)
        propagator.clearStepHandlers()

        az_diff_stat = StreamingStatistics()
        el_diff_stat = StreamingStatistics()

        for measurement in measurements:
            state = propagator.propagate(measurement.getDate())
            estimated = measurement.estimateWithoutDerivatives([state])
            az_diff_stat.addValue(abs(estimated.getEstimatedValue()[0] - measurement.getObservedValue()[0]))
            el_diff_stat.addValue(abs(estimated.getEstimatedValue()[1] - measurement.getObservedValue()[1]))

        self.assertAlmostEqual(0.0, az_diff_stat.getMean(), delta=6.9e-9)
        self.assertAlmostEqual(0.0, az_diff_stat.getStandardDeviation(), delta=7.2e-9)
        self.assertAlmostEqual(0.0, el_diff_stat.getMean(), delta=5.4e-9)
        self.assertAlmostEqual(0.0, el_diff_stat.getStandardDeviation(), delta=3.3e-9)

        self.assertEqual(AngularAzEl.MEASUREMENT_TYPE, measurements[0].getMeasurementType())

    def test_state_derivatives(self):
        context = EstimationTestUtils.geoStationnaryContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularAzElMeasurementCreator(context), 0.25, 3.0, 600.0)
        propagator.clearStepHandlers()

        smallest = math.ulp(1.0)

        az_errors_p = []
        az_errors_v = []
        el_errors_p = []
        el_errors_v = []

        for measurement in measurements:
            station_param = measurement.getStation()

            date_meas = measurement.getDate()
            state_ini = propagator.propagate(date_meas)
            station_p = station_param.getOffsetToInertial(
                state_ini.getFrame(), date_meas, False).transformPosition(Vector3D.ZERO)
            mean_delay = AbstractMeasurement.signalTimeOfFlightAdjustableEmitter(
                state_ini.getPVCoordinates(), station_p, date_meas, state_ini.getFrame())

            date = measurement.getDate().shiftedBy(-0.75 * mean_delay)
            state = propagator.propagate(date)
            estimated = measurement.estimate(0, 0, [state])
            self.assertEqual(2, len(estimated.getParticipants()))
            jacobian = estimated.getStateDerivatives(0)

            fd_jacobian = Differentiation.differentiate(
                lambda s: measurement.estimateWithoutDerivatives([s]).getEstimatedValue(),
                measurement.getDimension(),
                propagator.getAttitudeProvider(),
                OrbitType.CARTESIAN, PositionAngleType.TRUE, 250.0, 4).value(state)

            self.assertEqual(len(fd_jacobian), len(jacobian))
            self.assertEqual(len(fd_jacobian[0]), len(jacobian[0]))

            for i in range(len(jacobian)):
                for j in range(len(jacobian[i])):
                    fd = float(fd_jacobian[i][j])
                    jac = float(jacobian[i][j])
                    if (math.sqrt(abs(fd)) < smallest) and (math.sqrt(abs(jac)) < smallest):
                        rel_error = 0.0
                    elif fd != 0.0:
                        rel_error = abs((fd - jac) / fd)
                    else:
                        rel_error = 0.0

                    if j < 3:
                        if i == 0:
                            az_errors_p.append(rel_error)
                        else:
                            el_errors_p.append(rel_error)
                    else:
                        if i == 0:
                            az_errors_v.append(rel_error)
                        else:
                            el_errors_v.append(rel_error)

        self.assertAlmostEqual(0.0, Median().evaluate(az_errors_p), delta=1.2e-10)
        self.assertAlmostEqual(0.0, Median().evaluate(az_errors_v), delta=6.1e-5)
        self.assertAlmostEqual(0.0, Median().evaluate(el_errors_p), delta=7.5e-11)
        self.assertAlmostEqual(0.0, Median().evaluate(el_errors_v), delta=2.3e-5)

    def test_parameter_derivatives(self):
        context = EstimationTestUtils.geoStationnaryContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)

        for station in context.stations:
            station.getClockOffsetDriver().setSelected(True)
            station.getEastOffsetDriver().setSelected(True)
            station.getNorthOffsetDriver().setSelected(True)
            station.getZenithOffsetDriver().setSelected(True)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularAzElMeasurementCreator(context), 0.25, 3.0, 600.0)
        propagator.clearStepHandlers()

        for measurement in measurements:
            station_param = measurement.getStation()

            date_meas = measurement.getDate()
            state_ini = propagator.propagate(date_meas)
            station_p = station_param.getOffsetToInertial(
                state_ini.getFrame(), date_meas, False).transformPosition(Vector3D.ZERO)
            mean_delay = AbstractMeasurement.signalTimeOfFlightAdjustableEmitter(
                state_ini.getPVCoordinates(), station_p, date_meas, state_ini.getFrame())

            date = measurement.getDate().shiftedBy(-0.75 * mean_delay)
            state = propagator.propagate(date)
            drivers = [
                station_param.getEastOffsetDriver(),
                station_param.getNorthOffsetDriver(),
                station_param.getZenithOffsetDriver(),
            ]
            for i, driver in enumerate(drivers):
                gradient = measurement.estimate(0, 0, [state]).getParameterDerivatives(driver)
                self.assertEqual(2, measurement.getDimension())
                self.assertEqual(2, len(gradient))

                state_capture = state
                measurement_capture = measurement

                for k in [0, 1]:
                    @JImplements(ParameterFunction)
                    class ParamFunc:
                        def __init__(self_inner, k_val):
                            self_inner.k_val = k_val
                        @JOverride
                        def value(self_inner, param_driver, d):
                            return measurement_capture.estimateWithoutDerivatives(
                                [state_capture]).getEstimatedValue()[self_inner.k_val]

                    dMkdP = Differentiation.differentiate(ParamFunc(k), 3, 50.0 * driver.getScale())
                    ref = float(dMkdP.value(driver, date))

                    if ref > 1.0e-12:
                        self.assertAlmostEqual(ref, float(gradient[k]), delta=3e-10 * abs(ref))


if __name__ == '__main__':
    unittest.main()
