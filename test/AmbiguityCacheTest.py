import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.estimation.measurements.gnss import AmbiguityCache  # noqa: E402
from org.orekit.gnss import PredefinedGnssSignal  # noqa: E402


class AmbiguityCacheTest(unittest.TestCase):

    def test_cache(self):
        cache = AmbiguityCache()
        driver01 = cache.getAmbiguity("E18", "TUKT", PredefinedGnssSignal.E01.getWavelength())
        self.assertEqual("E18",  driver01.getEmitter())
        self.assertEqual("TUKT", driver01.getReceiver())
        self.assertAlmostEqual(PredefinedGnssSignal.E01.getWavelength(), driver01.getWavelength(), delta=1.0e-10)
        self.assertEqual("ambiguity-E18-TUKT-154.00", driver01.getName())

        driver05 = cache.getAmbiguity("E18", "TUKT", PredefinedGnssSignal.E05.getWavelength())
        self.assertEqual("E18",  driver05.getEmitter())
        self.assertEqual("TUKT", driver05.getReceiver())
        self.assertAlmostEqual(PredefinedGnssSignal.E05.getWavelength(), driver05.getWavelength(), delta=1.0e-10)
        self.assertEqual("ambiguity-E18-TUKT-115.00", driver05.getName())

        driver_b = cache.getAmbiguity("E19", "AGGO", PredefinedGnssSignal.E01.getWavelength())
        self.assertEqual("E19",  driver_b.getEmitter())
        self.assertEqual("AGGO", driver_b.getReceiver())
        self.assertAlmostEqual(PredefinedGnssSignal.E01.getWavelength(), driver_b.getWavelength(), delta=1.0e-10)
        self.assertEqual("ambiguity-E19-AGGO-154.00", driver_b.getName())

        # same key returns same cached instance
        driver01_again = cache.getAmbiguity("E18", "TUKT", PredefinedGnssSignal.E01.getWavelength())
        self.assertEqual(driver01, driver01_again)


if __name__ == '__main__':
    unittest.main()
