import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.estimation.measurements.gnss import (  # noqa: E402
    Dipole, InterSatellitesWindUp, InterSatellitesWindUpFactory)
from org.orekit.gnss import SatelliteSystem  # noqa: E402


class InterSatellitesWindUpFactoryTest(unittest.TestCase):

    def test_different_factories(self):
        wind_up1 = InterSatellitesWindUpFactory().getWindUp(
            SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
            SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J)
        self.assertEqual(0, wind_up1.getParametersDrivers().size())

        wind_up2 = InterSatellitesWindUpFactory().getWindUp(
            SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
            SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J)
        self.assertEqual(0, wind_up2.getParametersDrivers().size())

        self.assertNotEqual(wind_up1, wind_up2)

    def test_same_factory(self):
        factory = InterSatellitesWindUpFactory()
        wind_up1 = factory.getWindUp(
            SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
            SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J)
        self.assertEqual(0, wind_up1.getParametersDrivers().size())

        wind_up2 = factory.getWindUp(
            SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
            SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J)
        self.assertEqual(0, wind_up2.getParametersDrivers().size())

        self.assertEqual(wind_up1, wind_up2)

    def test_cached_instances(self):
        factory = InterSatellitesWindUpFactory()
        wind_up1 = [
            factory.getWindUp(SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GALILEO,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GALILEO,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
        ]
        wind_up2 = [
            factory.getWindUp(SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GALILEO,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_D, 17, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GALILEO,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         1, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GALILEO,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
            factory.getWindUp(SatelliteSystem.GLONASS,         2, Dipole.CANONICAL_I_J,
                              SatelliteSystem.USER_DEFINED_K, 32, Dipole.CANONICAL_I_J),
        ]

        for i in range(len(wind_up1)):
            for j in range(len(wind_up1)):
                if i != j:
                    self.assertNotEqual(wind_up1[i], wind_up1[j])
                    self.assertNotEqual(wind_up2[i], wind_up2[j])
            self.assertEqual(wind_up1[i], wind_up2[i])


if __name__ == '__main__':
    unittest.main()
