# Python version translated from Java by Claude
# Original: org.orekit.gnss.YUMAParserTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/gnss")

from org.orekit.gnss import YUMAParser, SatelliteSystem  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.time import GNSSDate  # noqa: E402
from java.io import FileInputStream  # noqa: E402


class YUMAParserTest(unittest.TestCase):

    def test_no_file(self):
        reader = YUMAParser(".*\\.yum$")
        with self.assertRaises(Exception):
            reader.loadData()

    def test_wrong_file(self):
        reader = YUMAParser(".*\\.yum$")
        file_path = "resources/gnss/wrong_yuma.txt"
        in_stream = FileInputStream(file_path)
        try:
            with self.assertRaises(Exception):
                reader.loadData(in_stream, "/gnss/wrong_yuma.txt")
        finally:
            in_stream.close()

    def test_load_data(self):
        reader = YUMAParser(".*\\.yum$")
        file_path = "resources/gnss/yuma.txt"
        in_stream = FileInputStream(file_path)
        try:
            reader.loadData(in_stream, "/gnss/yuma.txt")
        finally:
            in_stream.close()

        self.assertEqual(".*\\.yum$", reader.getSupportedNames())
        self.assertEqual(31, reader.getAlmanacs().size())
        self.assertEqual(31, reader.getPRNNumbers().size())

        alm = reader.getAlmanacs().get(reader.getAlmanacs().size() - 1)
        self.assertEqual(32, alm.getPRN())
        self.assertEqual(-1, alm.getSVN())
        self.assertEqual(862, alm.getWeek())
        self.assertAlmostEqual(319488.0, alm.getTime(), delta=0.0)
        self.assertAlmostEqual(5165.591309, math.sqrt(alm.getSma()), delta=math.ulp(5.e+03))
        self.assertAlmostEqual(0.7963180542e-004, alm.getE(), delta=math.ulp(8e-05))
        self.assertAlmostEqual(0.9598609143, alm.getI0(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getIDot(), delta=0.0)
        self.assertAlmostEqual(0.1426272192e+001, alm.getOmega0(), delta=0.0)
        self.assertAlmostEqual(-0.7737465154e-008, alm.getOmegaDot(), delta=math.ulp(-8e-09))
        self.assertAlmostEqual(0.248929953, alm.getPa(), delta=0.0)
        self.assertAlmostEqual(0.1209154364e+001, alm.getM0(), delta=0.0)
        self.assertAlmostEqual(0.9536743164e-005, alm.getAf0(), delta=0.0)
        self.assertAlmostEqual(0.3637978807e-011, alm.getAf1(), delta=0.0)
        self.assertEqual(63, alm.getHealth())
        self.assertEqual(-1, alm.getURA())
        self.assertEqual(-1, alm.getSatConfiguration())
        self.assertEqual("YUMA", alm.getSource())
        self.assertAlmostEqual(0.0, alm.getDate().durationFrom(GNSSDate(862, 319488.0, SatelliteSystem.GPS).getDate()),
                               delta=1.0e-15)
        self.assertAlmostEqual(0.0, alm.getCic(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCis(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrs(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCuc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCus(), delta=0.0)
        self.assertAlmostEqual(1.4484676210186782e-4, alm.getMeanMotion0(), delta=0.0)

    def test_load_default(self):
        reader = YUMAParser(None)
        reader.loadData()

        self.assertEqual(".*\\.alm$", reader.getSupportedNames())
        self.assertEqual(31, reader.getAlmanacs().size())
        self.assertEqual(31, reader.getPRNNumbers().size())

        alm = reader.getAlmanacs().get(0)
        self.assertEqual(1, alm.getPRN())
        self.assertEqual(-1, alm.getSVN())
        self.assertEqual(866, alm.getWeek())
        self.assertAlmostEqual(589824.0, alm.getTime(), delta=0.0)
        self.assertAlmostEqual(5153.602051, math.sqrt(alm.getSma()), delta=math.ulp(5.e+03))
        self.assertAlmostEqual(0.5221366882e-02, alm.getE(), delta=0.0)
        self.assertAlmostEqual(0.963785748, alm.getI0(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getIDot(), delta=0.0)
        self.assertAlmostEqual(-1.159458779e+000, alm.getOmega0(), delta=1.e-9)
        self.assertAlmostEqual(-0.7897471819e-008, alm.getOmegaDot(), delta=math.ulp(-8e-09))
        self.assertAlmostEqual(0.451712027, alm.getPa(), delta=1.e-9)
        self.assertAlmostEqual(-0.2105941778e+001, alm.getM0(), delta=1.e-9)
        self.assertAlmostEqual(0.1621246338e-004, alm.getAf0(), delta=1.e-14)
        self.assertAlmostEqual(0.0, alm.getAf1(), delta=0.0)
        self.assertEqual(0, alm.getHealth())
        self.assertEqual(-1, alm.getURA())
        self.assertEqual(-1, alm.getSatConfiguration())
        self.assertEqual("YUMA", alm.getSource())
        self.assertAlmostEqual(0.0, alm.getDate().durationFrom(GNSSDate(866, 589824.0, SatelliteSystem.GPS).getDate()),
                               delta=1.0e-15)
        self.assertAlmostEqual(0.0, alm.getCic(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCis(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrs(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCuc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCus(), delta=0.0)
        self.assertAlmostEqual(1.45860023309e-4, alm.getMeanMotion0(), delta=1.e-15)


if __name__ == '__main__':
    unittest.main()
