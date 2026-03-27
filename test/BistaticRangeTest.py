# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.BistaticRangeTest

import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JImplements, JOverride  # noqa: E402
from org.hipparchus.stat.descriptive import StreamingStatistics  # noqa: E402
from org.orekit.estimation.measurements import BistaticRange  # noqa: E402
from org.orekit.estimation.measurements.modifiers import BistaticRangeTroposphericDelayModifier  # noqa: E402
from org.orekit.models.earth.troposphere import ModifiedSaastamoinenModel  # noqa: E402
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, Differentiation, ParameterDriver, ParameterFunction  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from BistaticRangeMeasurementCreator import BistaticRangeMeasurementCreator  # noqa: E402


class BistaticRangeTest(unittest.TestCase):

    def test_values(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, BistaticRangeMeasurementCreator(context), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        diff_stat = StreamingStatistics()
        for measurement in measurements:
            state = propagator.propagate(measurement.getDate())
            estimated = measurement.estimateWithoutDerivatives([state])
            diff_stat.addValue(abs(estimated.getEstimatedValue()[0] - measurement.getObservedValue()[0]))

        self.assertAlmostEqual(0.0, diff_stat.getMean(), delta=1.59e-7)
        self.assertAlmostEqual(0.0, diff_stat.getStandardDeviation(), delta=1.3e-7)
        self.assertEqual(BistaticRange.MEASUREMENT_TYPE, measurements[0].getMeasurementType())

    def test_state_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, BistaticRangeMeasurementCreator(context), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        max_rel_error = 0.0
        for measurement in measurements:
            date = measurement.getDate().shiftedBy(1)
            state = propagator.propagate(date)

            estimated = measurement.estimate(0, 0, [state])
            self.assertEqual(3, len(estimated.getParticipants()))
            jacobian = estimated.getStateDerivatives(0)

            fd_jacobian = Differentiation.differentiate(
                lambda s: measurement.estimateWithoutDerivatives([s]).getEstimatedValue(),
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

        self.assertAlmostEqual(0, max_rel_error, delta=1.0e-4)

    def test_state_derivatives_with_modifier(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)

        clock_offset = 4.8e-9
        for station in [context.BRRstations[0], context.BRRstations[1]]:
            station.getClockOffsetDriver().setValue(clock_offset)

        measurements = EstimationTestUtils.createMeasurements(
            propagator, BistaticRangeMeasurementCreator(context), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        modifier = BistaticRangeTroposphericDelayModifier(ModifiedSaastamoinenModel.getStandardModel())

        max_rel_error = 0.0
        for measurement in measurements:
            measurement.addModifier(modifier)

            date = measurement.getDate().shiftedBy(1)
            state = propagator.propagate(date)

            jacobian = measurement.estimate(0, 0, [state]).getStateDerivatives(0)

            fd_jacobian = Differentiation.differentiate(
                lambda s: measurement.estimateWithoutDerivatives([s]).getEstimatedValue(),
                1, propagator.getAttitudeProvider(),
                OrbitType.CARTESIAN, PositionAngleType.TRUE, 15.0, 3).value(state)

            for i in range(len(jacobian)):
                for j in range(len(jacobian[i])):
                    fd = float(fd_jacobian[i][j])
                    jac = float(jacobian[i][j])
                    if fd != 0.0:
                        max_rel_error = max(max_rel_error, abs((fd - jac) / fd))

        self.assertAlmostEqual(0, max_rel_error, delta=1.0e-4)

    def test_parameter_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)

        creator = BistaticRangeMeasurementCreator(context)
        clock_offset = 4.8e-9
        for station in [context.BRRstations[0], context.BRRstations[1]]:
            station.getClockOffsetDriver().setValue(clock_offset)
            station.getClockOffsetDriver().setSelected(True)
            station.getEastOffsetDriver().setSelected(True)
            station.getNorthOffsetDriver().setSelected(True)
            station.getZenithOffsetDriver().setSelected(True)

        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(propagator, creator, 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        max_rel_error = 0.0
        for measurement in measurements:
            emitter_station = measurement.getEmitterStation()
            receiver_station = measurement.getReceiverStation()

            date = measurement.getDate().shiftedBy(0.05)
            state = propagator.propagate(date)
            drivers = [
                emitter_station.getEastOffsetDriver(),
                emitter_station.getNorthOffsetDriver(),
                emitter_station.getZenithOffsetDriver(),
                receiver_station.getEastOffsetDriver(),
                receiver_station.getNorthOffsetDriver(),
                receiver_station.getZenithOffsetDriver(),
            ]
            for driver in drivers:
                gradient = measurement.estimate(0, 0, [state]).getParameterDerivatives(driver)
                self.assertEqual(1, measurement.getDimension())
                self.assertEqual(1, len(gradient))

                state_capture = state
                measurement_capture = measurement

                @JImplements(ParameterFunction)
                class ParamFunc:
                    @JOverride
                    def value(self_inner, param_driver, d):
                        return measurement_capture.estimateWithoutDerivatives(
                            [state_capture]).getEstimatedValue()[0]

                dMkdP = Differentiation.differentiate(ParamFunc(), 3, 20.0 * driver.getScale())
                ref = dMkdP.value(driver, date)
                if ref != 0.0:
                    max_rel_error = max(max_rel_error, abs((ref - float(gradient[0])) / ref))

        self.assertAlmostEqual(0, max_rel_error, delta=1.9e-7)

    def test_parameter_derivatives_with_modifier(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)

        emitter = context.BRRstations[0]
        emitter.getEastOffsetDriver().setSelected(True)
        emitter.getNorthOffsetDriver().setSelected(True)
        emitter.getZenithOffsetDriver().setSelected(True)

        clock_offset = 4.8e-9
        receiver = context.BRRstations[1]
        receiver.getClockOffsetDriver().setValue(clock_offset)
        receiver.getClockOffsetDriver().setSelected(True)
        receiver.getEastOffsetDriver().setSelected(True)
        receiver.getNorthOffsetDriver().setSelected(True)
        receiver.getZenithOffsetDriver().setSelected(True)

        creator = BistaticRangeMeasurementCreator(context)
        measurements = EstimationTestUtils.createMeasurements(propagator, creator, 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        modifier = BistaticRangeTroposphericDelayModifier(ModifiedSaastamoinenModel.getStandardModel())

        max_rel_error = 0.0
        for measurement in measurements:
            measurement.addModifier(modifier)

            emitter_station = measurement.getEmitterStation()
            receiver_station = measurement.getReceiverStation()

            date = measurement.getDate().shiftedBy(0.05)
            state = propagator.propagate(date)
            drivers = [
                emitter_station.getEastOffsetDriver(),
                emitter_station.getNorthOffsetDriver(),
                emitter_station.getZenithOffsetDriver(),
                receiver_station.getClockOffsetDriver(),
                receiver_station.getEastOffsetDriver(),
                receiver_station.getNorthOffsetDriver(),
                receiver_station.getZenithOffsetDriver(),
            ]
            for driver in drivers:
                gradient = measurement.estimate(0, 0, [state]).getParameterDerivatives(driver)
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

        self.assertAlmostEqual(0, max_rel_error, delta=2.9e-6)

    def test_issue1418(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        emitter_clock_offset = 5e-9
        receiver_clock_offset = 10e-9
        emitter = context.BRRstations[0]
        receiver = context.BRRstations[1]
        emitter.getClockOffsetDriver().setValue(emitter_clock_offset)
        receiver.getClockOffsetDriver().setValue(receiver_clock_offset)

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, BistaticRangeMeasurementCreator(context), 1.0, 3.0, 300.0)
        propagator.clearStepHandlers()

        diff_stat = StreamingStatistics()
        for measurement in measurements:
            state = propagator.propagate(measurement.getDate())
            estimated = measurement.estimateWithoutDerivatives([state])
            diff_stat.addValue(abs(estimated.getEstimatedValue()[0] - measurement.getObservedValue()[0]))

        clock_offset_shift = (receiver_clock_offset - emitter_clock_offset) * Constants.SPEED_OF_LIGHT
        self.assertAlmostEqual(clock_offset_shift, diff_stat.getMean(), delta=1e-6)


if __name__ == '__main__':
    unittest.main()
