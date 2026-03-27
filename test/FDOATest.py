# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.FDOATest

import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JImplements, JOverride  # noqa: E402
from org.hipparchus.stat.descriptive import StreamingStatistics  # noqa: E402
from org.orekit.estimation.measurements import FDOA  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Differentiation, ParameterDriver, ParameterFunction  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from FDOAMeasurementCreator import FDOAMeasurementCreator  # noqa: E402

CENTRE_FREQUENCY = 2.3e9


class FDOATest(unittest.TestCase):

    def test_values(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, FDOAMeasurementCreator(context, CENTRE_FREQUENCY), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        diff_stat = StreamingStatistics()
        for measurement in measurements:
            state = propagator.propagate(measurement.getDate())
            estimated = measurement.estimate(0, 0, [state])
            diff_stat.addValue(abs(estimated.getEstimatedValue()[0] - measurement.getObservedValue()[0]))

        self.assertAlmostEqual(0.0, diff_stat.getMean(), delta=1e-3)
        self.assertAlmostEqual(0.0, diff_stat.getStandardDeviation(), delta=1e-3)
        self.assertEqual(FDOA.MEASUREMENT_TYPE, measurements[0].getMeasurementType())

    def test_state_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, FDOAMeasurementCreator(context, CENTRE_FREQUENCY), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        max_rel_error = 0.0
        for measurement in measurements:
            date = measurement.getDate().shiftedBy(1)
            state = propagator.propagate(date)

            estimated = measurement.estimate(0, 0, [state])
            self.assertEqual(3, len(estimated.getParticipants()))
            jacobian = estimated.getStateDerivatives(0)

            fd_jacobian = Differentiation.differentiate(
                lambda s: measurement.estimate(0, 0, [s]).getEstimatedValue(),
                1, propagator.getAttitudeProvider(),
                OrbitType.CARTESIAN, PositionAngleType.TRUE, 15.0, 3).value(state)

            self.assertEqual(len(fd_jacobian), len(jacobian))
            self.assertEqual(len(fd_jacobian[0]), len(jacobian[0]))
            for i in range(len(jacobian)):
                for j in range(len(jacobian[i])):
                    fd = float(fd_jacobian[i][j])
                    jac = float(jacobian[i][j])
                    if fd != 0.0:
                        max_rel_error = max(max_rel_error, abs((fd - jac) / fd))

        self.assertAlmostEqual(0, max_rel_error, delta=5.4e-6)

    def test_parameter_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        creator = FDOAMeasurementCreator(context, CENTRE_FREQUENCY)
        # Java uses TDOAstations.getKey()=[0]=TDOA_Prime as "primary" in FDOATest,
        # and getValue()=[1]=TDOA_Second as "secondary" in FDOATest.
        # The creator swaps them (secondary=getKey, primary=getValue) for FDOA constructor args.
        primary = context.TDOAstations[0]    # getKey() = TDOA_Prime
        primary.getEastOffsetDriver().setSelected(True)
        primary.getNorthOffsetDriver().setSelected(True)
        primary.getZenithOffsetDriver().setSelected(True)
        clock_offset = 4.8e-9
        secondary = context.TDOAstations[1]  # getValue() = TDOA_Second
        secondary.getClockOffsetDriver().setValue(clock_offset)
        secondary.getClockOffsetDriver().setSelected(True)
        secondary.getEastOffsetDriver().setSelected(True)
        secondary.getNorthOffsetDriver().setSelected(True)
        secondary.getZenithOffsetDriver().setSelected(True)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(propagator, creator, 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        max_rel_error = 0.0
        for measurement in measurements:
            prime_station = measurement.getPrimeStation()
            second_station = measurement.getSecondStation()

            delay = float(measurement.getObservedValue()[0])
            date = measurement.getDate().shiftedBy(delay)
            state = propagator.propagate(date)
            drivers = [
                prime_station.getEastOffsetDriver(),
                prime_station.getNorthOffsetDriver(),
                prime_station.getZenithOffsetDriver(),
                second_station.getClockOffsetDriver(),
                second_station.getEastOffsetDriver(),
                second_station.getNorthOffsetDriver(),
                second_station.getZenithOffsetDriver(),
            ]
            for driver in drivers:
                gradient = measurement.estimate(0, 0, [state]).getParameterDerivatives(driver, AbsoluteDate())
                self.assertEqual(1, measurement.getDimension())
                self.assertEqual(1, len(gradient))

                state_capture = state
                measurement_capture = measurement

                @JImplements(ParameterFunction)
                class ParamFunc:
                    @JOverride
                    def value(self_inner, param_driver, d):
                        return measurement_capture.estimate(0, 0, [state_capture]).getEstimatedValue()[0]

                dMkdP = Differentiation.differentiate(ParamFunc(), 3, 20.0 * driver.getScale())
                ref = dMkdP.value(driver, date)
                if ref != 0.0:
                    max_rel_error = max(max_rel_error, abs((ref - float(gradient[0])) / ref))

        self.assertAlmostEqual(0, max_rel_error, delta=1.0e-7)


if __name__ == '__main__':
    unittest.main()
