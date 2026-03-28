# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.AngularRaDecMeasurementCreator

import math

import orekit_jpype as orekit
orekit.initVM()

from jpype import JArray, JDouble, JImplements, JOverride  # noqa: E402
from org.hipparchus.analysis import UnivariateFunction  # noqa: E402
from org.hipparchus.analysis.solvers import BracketingNthOrderBrentSolver  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import MathUtils  # noqa: E402
from org.orekit.estimation.measurements import AngularRaDec, ObservableSatellite  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

from MeasurementCreator import MeasurementCreator  # noqa: E402


class AngularRaDecMeasurementCreator(MeasurementCreator):

    def __init__(self, context):
        super().__init__()
        self.context = context
        self.satellite = ObservableSatellite(0)

    def init(self, s0, t, step):
        self.measurements = []
        for station in self.context.getStations():
            for driver in [station.getClockOffsetDriver(),
                           station.getEastOffsetDriver(),
                           station.getNorthOffsetDriver(),
                           station.getZenithOffsetDriver(),
                           station.getPrimeMeridianOffsetDriver(),
                           station.getPrimeMeridianDriftDriver(),
                           station.getPolarOffsetXDriver(),
                           station.getPolarDriftXDriver(),
                           station.getPolarOffsetYDriver(),
                           station.getPolarDriftYDriver()]:
                if driver.getReferenceDate() is None:
                    driver.setReferenceDate(s0.getDate())

    def handleStep(self, current_state):
        for station in self.context.getStations():
            date = current_state.getDate()
            inertial = current_state.getFrame()
            position = current_state.getPosition()

            if station.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation() > math.radians(30.0):
                solver = BracketingNthOrderBrentSolver(1.0e-12, 5)

                @JImplements(UnivariateFunction)
                class DownLinkDelay:
                    @JOverride
                    def value(self_inner, x):
                        t = station.getOffsetToInertial(inertial, date.shiftedBy(x), False)
                        d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                        return d - x * Constants.SPEED_OF_LIGHT

                down_link_delay = solver.solve(1000, DownLinkDelay(), -1.0, 1.0)
                satellite_at_departure = current_state.shiftedBy(-down_link_delay).getPosition()

                inertial_frame = self.context.initialOrbit.getFrame()

                # Set reference dates for offset drivers
                station.getPrimeMeridianOffsetDriver().setReferenceDate(date)
                station.getPolarOffsetXDriver().setReferenceDate(date)
                station.getPolarOffsetYDriver().setReferenceDate(date)

                offset_to_inertial_arrival = station.getOffsetToInertial(inertial_frame, date, False)
                station_p_arrival = offset_to_inertial_arrival.transformPosition(Vector3D.ZERO)

                sta_sat = satellite_at_departure.subtract(station_p_arrival)

                base_ra = sta_sat.getAlpha()
                ra = MathUtils.normalizeAngle(base_ra, 0.0)
                dec = sta_sat.getDelta()

                angular = JArray(JDouble)([ra, dec])
                sigma = JArray(JDouble)([1.0, 1.0])
                baseweight = JArray(JDouble)([10.0, 10.0])

                self.addMeasurement(AngularRaDec(station, inertial_frame, date, angular, sigma, baseweight, self.satellite))
