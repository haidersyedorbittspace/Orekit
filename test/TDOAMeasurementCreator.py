# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.TDOAMeasurementCreator

import math

import orekit_jpype as orekit
orekit.initVM()

from jpype import JImplements, JOverride  # noqa: E402
from org.hipparchus.analysis import UnivariateFunction  # noqa: E402
from org.hipparchus.analysis.solvers import BracketingNthOrderBrentSolver  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.measurements import ObservableSatellite, TDOA  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

from MeasurementCreator import MeasurementCreator  # noqa: E402


class TDOAMeasurementCreator(MeasurementCreator):

    def __init__(self, context):
        super().__init__()
        self.context = context
        self.primary = context.TDOAstations[0]
        self.secondary = context.TDOAstations[1]
        self.satellite = ObservableSatellite(0)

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

        primary = self.primary
        secondary = self.secondary

        elev_primary = primary.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation()
        elev_secondary = secondary.getBaseFrame().getTrackingCoordinates(position, inertial, date).getElevation()

        if elev_primary > math.radians(30.0) and elev_secondary > math.radians(30.0):
            solver = BracketingNthOrderBrentSolver(1.0e-12, 5)

            @JImplements(UnivariateFunction)
            class PrimaryDelay:
                @JOverride
                def value(self_inner, x):
                    t = primary.getOffsetToInertial(inertial, date.shiftedBy(x), False)
                    d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                    return d - x * Constants.SPEED_OF_LIGHT

            reference_delay = solver.solve(1000, PrimaryDelay(), -1.0, 1.0)
            reception_date = date.shiftedBy(reference_delay)

            @JImplements(UnivariateFunction)
            class SecondaryDelay:
                @JOverride
                def value(self_inner, x):
                    t = secondary.getOffsetToInertial(inertial, date.shiftedBy(x), False)
                    d = Vector3D.distance(position, t.transformPosition(Vector3D.ZERO))
                    return d - x * Constants.SPEED_OF_LIGHT

            relative_delay = solver.solve(1000, SecondaryDelay(), -1.0, 1.0)

            tdoa = reference_delay - relative_delay
            self.addMeasurement(TDOA(primary, secondary, reception_date, tdoa, 1.0, 10, self.satellite))
