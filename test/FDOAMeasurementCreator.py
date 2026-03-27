# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.FDOAMeasurementCreator

import math

import orekit_jpype as orekit
orekit.initVM()

from jpype import JImplements, JOverride  # noqa: E402
from org.hipparchus.analysis import UnivariateFunction  # noqa: E402
from org.hipparchus.analysis.solvers import BracketingNthOrderBrentSolver  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.measurements import FDOA, ObservableSatellite  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402

from MeasurementCreator import MeasurementCreator  # noqa: E402


class FDOAMeasurementCreator(MeasurementCreator):

    def __init__(self, context, centre_frequency):
        super().__init__()
        self.context = context
        # Note: Java assigns TDOAstations.getKey() to secondary and getValue() to primary
        self.secondary = context.TDOAstations[0]
        self.primary = context.TDOAstations[1]
        self.satellite = ObservableSatellite(0)
        self.centre_frequency = centre_frequency

    def getSatellite(self):
        return self.satellite

    def init(self, s0, t, step):
        self.measurements = []
        for station in [self.context.TDOAstations[0], self.context.TDOAstations[1]]:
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
        velocity = current_state.getVelocity()

        secondary = self.secondary
        primary = self.primary

        elev_secondary = secondary.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation()
        elev_primary = primary.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation()

        if elev_secondary > math.radians(30.0) and elev_primary > math.radians(30.0):
            solver = BracketingNthOrderBrentSolver(1.0e-12, 5)

            @JImplements(UnivariateFunction)
            class PrimaryDelay:
                @JOverride
                def value(self_inner, x):
                    t = primary.getOffsetToInertial(inertial, date.shiftedBy(x), False)
                    d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                    return d - x * Constants.SPEED_OF_LIGHT

            primary_delay = solver.solve(1000, PrimaryDelay(), -1.0, 1.0)
            primary_reception_date = date.shiftedBy(primary_delay)
            primary_pv = primary.getOffsetToInertial(inertial, primary_reception_date, False).transformPVCoordinates(PVCoordinates.ZERO)

            primary_los = position.subtract(primary_pv.getPosition()).normalize()
            delta_vp = velocity.subtract(primary_pv.getVelocity())

            @JImplements(UnivariateFunction)
            class SecondaryDelay:
                @JOverride
                def value(self_inner, x):
                    t = secondary.getOffsetToInertial(inertial, date.shiftedBy(x), False)
                    d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                    return d - x * Constants.SPEED_OF_LIGHT

            secondary_delay = solver.solve(1000, SecondaryDelay(), -1.0, 1.0)
            secondary_reception_date = date.shiftedBy(secondary_delay)
            secondary_pv = secondary.getOffsetToInertial(inertial, secondary_reception_date, False).transformPVCoordinates(PVCoordinates.ZERO)

            secondary_los = position.subtract(secondary_pv.getPosition()).normalize()
            delta_vs = velocity.subtract(secondary_pv.getVelocity())

            rr_difference = delta_vp.dotProduct(primary_los) - delta_vs.dotProduct(secondary_los)
            fdoa = rr_difference * self.centre_frequency / Constants.SPEED_OF_LIGHT

            self.addMeasurement(FDOA(secondary, primary, self.centre_frequency, primary_reception_date,
                                    fdoa, 1.0, 10, self.satellite))
