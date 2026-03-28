# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.AngularRaDecTest

import math
import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JArray, JDouble, JImplements, JOverride  # noqa: E402
from org.hipparchus.stat.descriptive import StreamingStatistics  # noqa: E402
from org.hipparchus.stat.descriptive.rank import Median  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.estimation.measurements import AbstractMeasurement, AngularRaDec, GroundStation, ObservableSatellite  # noqa: E402
from org.orekit.estimation.measurements.generation import AngularRaDecBuilder  # noqa: E402
from org.orekit.frames import FramesFactory, ITRFVersion, TopocentricFrame  # noqa: E402
from org.orekit.orbits import CartesianOrbit, OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, Differentiation, IERSConventions, ParameterDriver, ParameterFunction, PVCoordinates  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from AngularRaDecMeasurementCreator import AngularRaDecMeasurementCreator  # noqa: E402


class AngularRaDecTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources")

    def test_bug473_on_values(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularRaDecMeasurementCreator(context), 0.25, 3.0, 600.0)
        propagator.clearStepHandlers()

        ra_diff_stat = StreamingStatistics()
        dec_diff_stat = StreamingStatistics()

        for measurement in measurements:
            state = propagator.propagate(measurement.getDate())
            estimated = measurement.estimateWithoutDerivatives([state])
            ra_diff_stat.addValue(abs(estimated.getEstimatedValue()[0] - measurement.getObservedValue()[0]))
            dec_diff_stat.addValue(abs(estimated.getEstimatedValue()[1] - measurement.getObservedValue()[1]))

        self.assertAlmostEqual(0.0, ra_diff_stat.getMean(), delta=6.9e-11)
        self.assertAlmostEqual(0.0, ra_diff_stat.getStandardDeviation(), delta=8.5e-11)
        self.assertAlmostEqual(0.0, dec_diff_stat.getMean(), delta=4.5e-11)
        self.assertAlmostEqual(0.0, dec_diff_stat.getStandardDeviation(), delta=3e-11)

    def test_state_derivatives(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")

        propagator_builder = context.createBuilder(
            OrbitType.EQUINOCTIAL, PositionAngleType.TRUE, False, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularRaDecMeasurementCreator(context), 0.25, 3.0, 600.0)
        propagator.clearStepHandlers()

        smallest = math.ulp(1.0)

        ra_errors_p = []
        ra_errors_v = []
        dec_errors_p = []
        dec_errors_v = []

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
                            ra_errors_p.append(rel_error)
                        else:
                            dec_errors_p.append(rel_error)
                    else:
                        if i == 0:
                            ra_errors_v.append(rel_error)
                        else:
                            dec_errors_v.append(rel_error)

        self.assertAlmostEqual(0.0, Median().evaluate(ra_errors_p), delta=4.8e-11)
        self.assertAlmostEqual(0.0, Median().evaluate(ra_errors_v), delta=2.2e-5)
        self.assertAlmostEqual(0.0, Median().evaluate(dec_errors_p), delta=3.0e-11)
        self.assertAlmostEqual(0.0, Median().evaluate(dec_errors_v), delta=9.0e-6)

        self.assertEqual(AngularRaDec.MEASUREMENT_TYPE, measurements[0].getMeasurementType())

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
            propagator, AngularRaDecMeasurementCreator(context), 0.25, 3.0, 600.0)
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
            for driver in drivers:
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
                        self.assertAlmostEqual(ref, float(gradient[k]), delta=3e-9 * abs(ref))

    def test_issue1026(self):
        setup_orekit_curdir("resources/regular-data")

        pos = [Constants.EGM96_EARTH_EQUATORIAL_RADIUS + 5e5, 1000.0, 0.0]
        vel = [0.0, 10.0, 0.0]
        pv_coordinates = PVCoordinates(
            Vector3D(pos[0], pos[1], pos[2]),
            Vector3D(vel[0], vel[1], vel[2]))
        epoch = AbsoluteDate(DateComponents(2000, 1, 1), TimeScalesFactory.getUTC())
        gcrf = FramesFactory.getGCRF()
        orbit = CartesianOrbit(pv_coordinates, gcrf, epoch, Constants.EGM96_EARTH_MU)
        spacecraft_state = SpacecraftState(orbit)

        earth = OneAxisEllipsoid(
            Constants.IERS2010_EARTH_EQUATORIAL_RADIUS,
            Constants.IERS2010_EARTH_FLATTENING,
            FramesFactory.getITRF(ITRFVersion.ITRF_2020, IERSConventions.IERS_2010, False))

        point = GeodeticPoint(0.0, 0.0, 100.0)
        base_frame = TopocentricFrame(earth, point, "name")
        station = GroundStation(base_frame)

        frames = [FramesFactory.getEME2000(), FramesFactory.getGCRF(),
                  FramesFactory.getICRF(), FramesFactory.getTOD(False)]
        ra_dec_list = []
        for frame in frames:
            os = ObservableSatellite(0)
            builder = AngularRaDecBuilder(None, station, frame,
                                         JArray(JDouble)([1.0, 1.0]),
                                         JArray(JDouble)([1.0, 1.0]), os)
            builder.init(spacecraft_state.getDate(), spacecraft_state.getDate())
            more_ra_dec = builder.build(spacecraft_state.getDate(),
                                        [spacecraft_state]).getObservedValue()
            transform = frame.getStaticTransformTo(orbit.getFrame(), epoch)
            transformed_los = transform.transformVector(Vector3D(more_ra_dec[0], more_ra_dec[1]))
            ra_dec_list.append([
                FastMath.toDegrees(transformed_los.getAlpha()),
                FastMath.toDegrees(transformed_los.getDelta())
            ])

        tol_angle_deg = 1e-2 / 3600.0  # 0.01 arcsecond
        for i in range(1, len(ra_dec_list)):
            self.assertAlmostEqual(ra_dec_list[i][0], ra_dec_list[0][0], delta=tol_angle_deg)
            self.assertAlmostEqual(ra_dec_list[i][1], ra_dec_list[0][1], delta=tol_angle_deg)


if __name__ == '__main__':
    unittest.main()
