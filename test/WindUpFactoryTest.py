import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.estimation.measurements.gnss import Dipole, WindUp, WindUpFactory  # noqa: E402
from org.orekit.gnss import SatelliteSystem  # noqa: E402


class WindUpFactoryTest(unittest.TestCase):

    def test_different_factories(self):
        wind_up1 = WindUpFactory().getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "ABC123")
        self.assertEqual(0, wind_up1.getParametersDrivers().size())

        wind_up2 = WindUpFactory().getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "ABC123")
        self.assertEqual(0, wind_up2.getParametersDrivers().size())

        self.assertNotEqual(wind_up1, wind_up2)

    def test_same_factory(self):
        factory = WindUpFactory()
        wind_up1 = factory.getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "ABC123")
        self.assertEqual(0, wind_up1.getParametersDrivers().size())

        wind_up2 = factory.getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "ABC123")
        self.assertEqual(0, wind_up2.getParametersDrivers().size())

        self.assertEqual(wind_up1, wind_up2)

    def test_cached_instances(self):
        factory = WindUpFactory()
        wind_up1 = [
            factory.getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GLONASS, 1, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GALILEO, 2, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GLONASS, 2, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "XYZ789"),
            factory.getWindUp(SatelliteSystem.GLONASS, 1, Dipole.CANONICAL_I_J, "XYZ789"),
            factory.getWindUp(SatelliteSystem.GALILEO, 2, Dipole.CANONICAL_I_J, "XYZ789"),
            factory.getWindUp(SatelliteSystem.GLONASS, 2, Dipole.CANONICAL_I_J, "XYZ789"),
        ]
        wind_up2 = [
            factory.getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GLONASS, 1, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GALILEO, 2, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GLONASS, 2, Dipole.CANONICAL_I_J, "ABC123"),
            factory.getWindUp(SatelliteSystem.GALILEO, 1, Dipole.CANONICAL_I_J, "XYZ789"),
            factory.getWindUp(SatelliteSystem.GLONASS, 1, Dipole.CANONICAL_I_J, "XYZ789"),
            factory.getWindUp(SatelliteSystem.GALILEO, 2, Dipole.CANONICAL_I_J, "XYZ789"),
            factory.getWindUp(SatelliteSystem.GLONASS, 2, Dipole.CANONICAL_I_J, "XYZ789"),
        ]

        for i in range(len(wind_up1)):
            for j in range(len(wind_up1)):
                if i != j:
                    self.assertNotEqual(wind_up1[i], wind_up1[j])
                    self.assertNotEqual(wind_up2[i], wind_up2[j])
            self.assertEqual(wind_up1[i], wind_up2[i])


if __name__ == '__main__':
    unittest.main()
