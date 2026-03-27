# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.BistaticRangeMeasurementCreator

import math

import orekit_jpype as orekit
orekit.initVM()

from jpype import JImplements, JOverride  # noqa: E402
from org.hipparchus.analysis import UnivariateFunction  # noqa: E402
from org.hipparchus.analysis.solvers import BracketingNthOrderBrentSolver  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.measurements import BistaticRange, ObservableSatellite  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

from MeasurementCreator import MeasurementCreator  # noqa: E402


class BistaticRangeMeasurementCreator(MeasurementCreator):

    def __init__(self, context):
        super().__init__()
        self.context = context
        self.emitter = context.BRRstations[0]   # getKey()
        self.receiver = context.BRRstations[1]  # getValue()
        self.satellite = ObservableSatellite(0)

    def getSatellite(self):
        return self.satellite

    def init(self, s0, t, step):
        self.measurements = []
        for station in [self.context.BRRstations[0], self.context.BRRstations[1]]:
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
        date = current_state.getDate()
        inertial = current_state.getFrame()
        position = current_state.getPosition()

        emitter = self.emitter
        receiver = self.receiver

        elev_emitter = emitter.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation()
        elev_receiver = receiver.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation()

        if elev_emitter > math.radians(30.0) and elev_receiver > math.radians(30.0):
            clock_offset = receiver.getClockOffsetDriver().getValue()
            solver = BracketingNthOrderBrentSolver(1.0e-12, 5)

            @JImplements(UnivariateFunction)
            class DownLinkDelay:
                @JOverride
                def value(self_inner, x):
                    t = receiver.getOffsetToInertial(inertial, date.shiftedBy(clock_offset + x), False)
                    d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                    return d - x * Constants.SPEED_OF_LIGHT

            down_link_delay = solver.solve(1000, DownLinkDelay(), -1.0, 1.0)
            reception_date = current_state.getDate().shiftedBy(down_link_delay)
            station_at_reception = receiver.getOffsetToInertial(
                inertial, reception_date.shiftedBy(clock_offset), False).transformPosition(Vector3D.ZERO)
            down_link_distance = Vector3D.distance(position, station_at_reception)

            @JImplements(UnivariateFunction)
            class UpLinkDelay:
                @JOverride
                def value(self_inner, x):
                    t = emitter.getOffsetToInertial(inertial, date.shiftedBy(clock_offset - x), False)
                    d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                    return d - x * Constants.SPEED_OF_LIGHT

            up_link_delay = solver.solve(1000, UpLinkDelay(), -1.0, 1.0)
            emission_date = current_state.getDate().shiftedBy(-up_link_delay)
            station_at_emission = emitter.getOffsetToInertial(
                inertial, emission_date.shiftedBy(clock_offset), False).transformPosition(Vector3D.ZERO)
            up_link_distance = Vector3D.distance(position, station_at_emission)

            self.addMeasurement(BistaticRange(
                emitter, receiver, reception_date.shiftedBy(clock_offset),
                down_link_distance + up_link_distance, 1.0, 10, self.satellite))
