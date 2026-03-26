"""
Translated from Java AnalyticalSolarPositionProviderTest.java
Field-type tests (Complex, UnivariateDerivative1) and testPropagation are omitted
as they require complex Java interface implementations beyond scope.
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import AnalyticalSolarPositionProvider, CelestialBodyFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, DateTimeComponents, TimeScalesFactory  # noqa: E402


class AnalyticalSolarPositionProviderTest(unittest.TestCase):

    def testGetPosition(self):
        """Parameterized test over months 1-5."""
        solar_position_provider = AnalyticalSolarPositionProvider()
        frame = FramesFactory.getGCRF()
        celestial_body = CelestialBodyFactory.getSun()

        for month in range(1, 6):
            with self.subTest(month=month):
                date = AbsoluteDate(DateTimeComponents(2000, month, 1, 0, 0, 0.0),
                                    TimeScalesFactory.getUTC())
                actual_position = solar_position_provider.getPosition(date, frame)
                expected_position = celestial_body.getPosition(date, frame)

                self.assertAlmostEqual(0.0, Vector3D.angle(expected_position, actual_position),
                                       delta=5e-5)
                self.assertAlmostEqual(0.0,
                                       expected_position.subtract(actual_position).getNorm(),
                                       delta=1e7)


if __name__ == '__main__':
    unittest.main()
