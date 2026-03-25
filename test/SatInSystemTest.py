# Python version translated from Java by Claude
# Original: org.orekit.gnss.SatInSystemTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.gnss import SatInSystem, SatelliteSystem  # noqa: E402


class SatInSystemTest(unittest.TestCase):

    def test_regular_constructor(self):
        sis = SatInSystem(SatelliteSystem.GALILEO, 12)
        self.assertEqual(SatelliteSystem.GALILEO, sis.getSystem())
        self.assertEqual(12, sis.getPRN())

    def test_any_prn(self):
        sis = SatInSystem(SatelliteSystem.QZSS, SatInSystem.ANY_PRN)
        self.assertEqual(SatelliteSystem.QZSS, sis.getSystem())
        self.assertEqual(SatInSystem.ANY_PRN, sis.getPRN())

    def test_beidou(self):
        self.assertEqual(SatelliteSystem.BEIDOU, SatInSystem("C 7").getSystem())
        self.assertEqual(7, SatInSystem("C 7").getPRN())

    def test_galileo(self):
        self.assertEqual(SatelliteSystem.GALILEO, SatInSystem("E11").getSystem())
        self.assertEqual(11, SatInSystem("E11").getPRN())

    def test_glonass(self):
        self.assertEqual(SatelliteSystem.GLONASS, SatInSystem("R05").getSystem())
        self.assertEqual(5, SatInSystem("R05").getPRN())

    def test_gps(self):
        self.assertEqual(SatelliteSystem.GPS, SatInSystem("G01").getSystem())
        self.assertEqual(1, SatInSystem("G01").getPRN())

    def test_navic(self):
        self.assertEqual(SatelliteSystem.NAVIC, SatInSystem("I14").getSystem())
        self.assertEqual(14, SatInSystem("I14").getPRN())

    def test_qzss(self):
        self.assertEqual(SatelliteSystem.QZSS, SatInSystem("J03").getSystem())
        self.assertEqual(195, SatInSystem("J03").getPRN())

    def test_sbas(self):
        self.assertEqual(SatelliteSystem.SBAS, SatInSystem("S09").getSystem())
        self.assertEqual(109, SatInSystem("S09").getPRN())

    def test_user_defined(self):
        self.assertEqual(SatelliteSystem.USER_DEFINED_K, SatInSystem("K01").getSystem())
        self.assertEqual(1, SatInSystem("K01").getPRN())

    def test_parse_any(self):
        self.assertEqual(SatelliteSystem.GALILEO, SatInSystem("E  ").getSystem())
        self.assertEqual(SatInSystem.ANY_PRN,     SatInSystem("E  ").getPRN())
        self.assertEqual(SatelliteSystem.BEIDOU,  SatInSystem("C").getSystem())
        self.assertEqual(SatInSystem.ANY_PRN,     SatInSystem("C").getPRN())

    def test_hashcode(self):
        self.assertEqual(78, SatInSystem("E11").hashCode())

    def test_equals(self):
        self.assertEqual(SatInSystem(SatelliteSystem.GALILEO, 11), SatInSystem("E11"))
        self.assertNotEqual(SatInSystem(SatelliteSystem.GALILEO, 12), SatInSystem("E11"))
        self.assertNotEqual(SatInSystem(SatelliteSystem.GPS, 11),     SatInSystem("E11"))
        self.assertNotEqual(SatInSystem(SatelliteSystem.GALILEO, 11), "E11")

    def test_to_string(self):
        self.assertEqual("E01", SatInSystem(SatelliteSystem.GALILEO, 1).toString())
        self.assertEqual("E  ", SatInSystem(SatelliteSystem.GALILEO, SatInSystem.ANY_PRN).toString())
        self.assertEqual("S10", SatInSystem(SatelliteSystem.SBAS, 110).toString())
        self.assertEqual("J07", SatInSystem(SatelliteSystem.QZSS, 199).toString())


if __name__ == '__main__':
    unittest.main()
