import math
import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.models.earth import EarthStandardAtmosphereRefraction  # noqa: E402


class EarthStandardAtmosphereRefractionTest(unittest.TestCase):

    epsilon = 1e-15

    def test_default_constructor(self):
        model = EarthStandardAtmosphereRefraction()
        self.assertAlmostEqual(EarthStandardAtmosphereRefraction.DEFAULT_PRESSURE,
                               model.getPressure(), delta=self.epsilon)
        self.assertAlmostEqual(EarthStandardAtmosphereRefraction.DEFAULT_TEMPERATURE,
                               model.getTemperature(), delta=self.epsilon)

    def test_constructor_with_values(self):
        pressure = 100e3
        temperature = 270.0
        model = EarthStandardAtmosphereRefraction(pressure, temperature)
        self.assertAlmostEqual(pressure, model.getPressure(), delta=self.epsilon)
        self.assertAlmostEqual(temperature, model.getTemperature(), delta=self.epsilon)

    def test_set_get_pressure(self):
        pressure = 100e3
        temperature = 270.0
        model = EarthStandardAtmosphereRefraction(pressure, temperature)
        self.assertAlmostEqual(pressure, model.getPressure(), delta=self.epsilon)

        pressure = 105389.2
        model.setPressure(pressure)
        self.assertAlmostEqual(pressure, model.getPressure(), delta=self.epsilon)

    def test_set_get_temperature(self):
        pressure = 100e3
        temperature = 270.0
        model = EarthStandardAtmosphereRefraction(pressure, temperature)
        self.assertAlmostEqual(temperature, model.getTemperature(), delta=self.epsilon)

        temperature = 273.0
        model.setTemperature(temperature)
        self.assertAlmostEqual(temperature, model.getTemperature(), delta=self.epsilon)

    def test_get_refraction(self):
        pressure = 101325.0
        temperature = 290.0
        model = EarthStandardAtmosphereRefraction(pressure, temperature)
        refracted_elevation = model.getRefraction(math.radians(1.0))
        self.assertAlmostEqual(0.0061922285, refracted_elevation, delta=1e-9)


if __name__ == '__main__':
    unittest.main()
