# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.PositionMeasurementCreator

import orekit_jpype as orekit
orekit.initVM()

from MeasurementCreator import MeasurementCreator  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.measurements import ObservableSatellite, Position  # noqa: E402


class PositionMeasurementCreator(MeasurementCreator):

    def __init__(self):
        super().__init__()
        self.satellite = ObservableSatellite(0)

    def handleStep(self, current_state):
        p = current_state.getPosition()
        measurement = Position(current_state.getDate(), p, 1.0, 1.0, self.satellite)
        assert Vector3D.distance(p, measurement.getPosition()) < 1.0e-10
        self.addMeasurement(measurement)
