import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JDouble  # noqa: E402

from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.estimation.measurements import EstimatedMeasurement  # noqa: E402
from org.orekit.estimation.measurements.EstimatedMeasurementBase import Status  # noqa: E402
from org.orekit.estimation.sequential import KalmanEstimatorUtil  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.utils import ParameterDriver, ParameterDriversList, TimeStampedPVCoordinates  # noqa: E402


class KalmanEstimatorUtilTest(unittest.TestCase):

    def test_dimension(self):
        orbital = ParameterDriversList()
        orbital.add(self._create_driver("a", False))
        orbital.add(self._create_driver("e", True))

        prop = ParameterDriversList()
        prop.add(self._create_driver("Cr", False))
        prop.add(self._create_driver("Cd", True))

        meas = ParameterDriversList()
        meas.add(self._create_driver("Range_bias", False))
        meas.add(self._create_driver("Clock", True))

        # Works: 3 selected drivers total (e, Cd, Clock)
        KalmanEstimatorUtil.checkDimension(3, orbital, prop, meas)

        # Too many: should throw
        try:
            KalmanEstimatorUtil.checkDimension(4, orbital, prop, meas)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.DIMENSION_INCONSISTENT_WITH_PARAMETERS, oe.getSpecifier())

    def test_rejected_measurement(self):
        states = JArray(SpacecraftState)(1)
        pv_coords = JArray(TimeStampedPVCoordinates)(1)
        estimated = EstimatedMeasurement(None, 1, 1, states, pv_coords)
        estimated.setStatus(Status.REJECTED)
        result = KalmanEstimatorUtil.computeInnovationVector(estimated, JArray(JDouble)(1))
        self.assertIsNone(result)

    def _create_driver(self, name, selected):
        driver = ParameterDriver(name, 1.0, 1.0, 0.0, 2.0)
        driver.setSelected(selected)
        return driver


if __name__ == '__main__':
    unittest.main()
