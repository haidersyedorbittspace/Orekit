"""
Translated from Java EstimatedMeasurementTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JArray  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.estimation.measurements import (  # noqa: E402
    EstimatedMeasurement, EstimatedMeasurementBase, ObservableSatellite, Position
)
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import TimeStampedPVCoordinates  # noqa: E402


class EstimatedMeasurementTest(unittest.TestCase):

    def testConstructor(self):
        """Parameterized over all EstimatedMeasurementBase.Status enum values."""
        satellite = ObservableSatellite(0)
        date = AbsoluteDate.J2000_EPOCH
        pos3d = Vector3D(7.0e6, 0.0, 0.0)
        position = Position(date, pos3d, 1.0, 1.0, satellite)

        expected_iteration = 2
        expected_count = 3
        states = JArray(SpacecraftState)(0)
        tspv = JArray(TimeStampedPVCoordinates)(0)
        from jpype import JDouble
        expected_value = JArray(JDouble)([1.0, 2.0, 3.0])

        for status in EstimatedMeasurementBase.Status.values():
            with self.subTest(status=str(status)):
                base = EstimatedMeasurementBase(position, expected_iteration,
                                                expected_count, states, tspv)
                base.setEstimatedValue(expected_value)
                base.setStatus(status)

                em = EstimatedMeasurement(base)

                self.assertEqual(position, em.getObservedMeasurement())
                self.assertEqual(expected_count, em.getCount())
                self.assertEqual(expected_iteration, em.getIteration())
                self.assertEqual(status, em.getStatus())

                actual = em.getEstimatedValue()
                for i in range(3):
                    self.assertAlmostEqual(float(expected_value[i]), float(actual[i]), delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
