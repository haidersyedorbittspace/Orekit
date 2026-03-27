# Python version translated from Java by Claude
# Original: org.orekit.gnss.SEMParserTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/gnss")

from org.orekit.gnss import SEMParser, SatelliteSystem  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.propagation.analytical.gnss.data import GNSSConstants  # noqa: E402
from org.orekit.time import GNSSDate  # noqa: E402
from java.io import FileInputStream  # noqa: E402


class SEMParserTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/gnss")

    def test_no_file(self):
        reader = SEMParser(".*\\.sem$")
        with self.assertRaises(Exception):
            reader.loadData()

    def test_wrong_file(self):
        reader = SEMParser(None)
        file_path = "resources/gnss/wrong_sem.txt"
        in_stream = FileInputStream(file_path)
        try:
            with self.assertRaises(Exception):
                reader.loadData(in_stream, "/gnss/wrong_sem.txt")
        finally:
            in_stream.close()

    def test_load_data(self):
        reader = SEMParser(".*\\.sem$")
        file_path = "resources/gnss/current.al3"
        in_stream = FileInputStream(file_path)
        try:
            reader.loadData(in_stream, "/gnss/current.al3")
        finally:
            in_stream.close()

        self.assertEqual(".*\\.sem$", reader.getSupportedNames())
        self.assertEqual(31, reader.getAlmanacs().size())
        self.assertEqual(31, reader.getPRNNumbers().size())

        alm = reader.getAlmanacs().get(0)
        self.assertEqual(1, alm.getPRN())
        self.assertEqual(63, alm.getSVN())
        self.assertEqual(862, alm.getWeek())
        self.assertAlmostEqual(319488.0, alm.getTime(), delta=0.0)
        self.assertAlmostEqual(5.15360253906250e+03, math.sqrt(alm.getSma()), delta=math.ulp(5.e+03))
        self.assertAlmostEqual(5.10072708129883e-03, alm.getE(), delta=math.ulp(8e-05))
        self.assertAlmostEqual(6.84547424316406e-03, (alm.getI0() / GNSSConstants.GNSS_PI) - 0.30, delta=1.e-17)
        self.assertAlmostEqual(0.0, alm.getIDot(), delta=0.0)
        self.assertAlmostEqual(-2.08778738975525e-01, alm.getOmega0() / GNSSConstants.GNSS_PI,
                               delta=math.ulp(-2e-01))
        self.assertAlmostEqual(-2.48837750405073e-09, alm.getOmegaDot() / GNSSConstants.GNSS_PI,
                               delta=math.ulp(-3e-09))
        self.assertAlmostEqual(1.46086812019348e-01, alm.getPa() / GNSSConstants.GNSS_PI, delta=math.ulp(1e-01))
        self.assertAlmostEqual(4.55284833908081e-01, alm.getM0() / GNSSConstants.GNSS_PI, delta=math.ulp(4e-01))
        self.assertAlmostEqual(1.33514404296875e-05, alm.getAf0(), delta=math.ulp(1e-05))
        self.assertAlmostEqual(0.0, alm.getAf1(), delta=0.0)
        self.assertEqual(0, alm.getHealth())
        self.assertEqual(0, alm.getURA())
        self.assertEqual(11, alm.getSatConfiguration())
        self.assertEqual("SEM", alm.getSource())
        self.assertAlmostEqual(0.0, alm.getDate().durationFrom(GNSSDate(862, 319488.0, SatelliteSystem.GPS).getDate()),
                               delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCic(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCis(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrs(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCuc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCus(), delta=0.0)
        self.assertAlmostEqual(1.4585998186870066e-4, alm.getMeanMotion0(), delta=0.0)

    def test_load_default(self):
        reader = SEMParser(None)
        reader.loadData()

        self.assertEqual(".*\\.al3$", reader.getSupportedNames())
        self.assertEqual(31, reader.getAlmanacs().size())
        self.assertEqual(31, reader.getPRNNumbers().size())

        alm = reader.getAlmanacs().get(reader.getAlmanacs().size() - 1)
        self.assertEqual(32, alm.getPRN())
        self.assertEqual(70, alm.getSVN())
        self.assertEqual(862, alm.getWeek())
        self.assertAlmostEqual(319488.0, alm.getTime(), delta=0.0)
        self.assertAlmostEqual(5.16559130859375e+03, math.sqrt(alm.getSma()), delta=math.ulp(5.e+03))
        self.assertAlmostEqual(7.96318054199219e-05, alm.getE(), delta=math.ulp(8e-05))
        self.assertAlmostEqual(5.53321838378906e-03, (alm.getI0() / GNSSConstants.GNSS_PI) - 0.30, delta=1.e-17)
        self.assertAlmostEqual(0.0, alm.getIDot(), delta=0.0)
        self.assertAlmostEqual(4.53996539115906e-01, alm.getOmega0() / GNSSConstants.GNSS_PI,
                               delta=math.ulp(5e-01))
        self.assertAlmostEqual(-2.46291165240109e-09, alm.getOmegaDot() / GNSSConstants.GNSS_PI,
                               delta=math.ulp(-3e-09))
        self.assertAlmostEqual(7.92368650436401e-02, alm.getPa() / GNSSConstants.GNSS_PI, delta=math.ulp(8e-02))
        self.assertAlmostEqual(3.84885787963867e-01, alm.getM0() / GNSSConstants.GNSS_PI, delta=math.ulp(4e-01))
        self.assertAlmostEqual(9.5367431640625e-6, alm.getAf0(), delta=0.0)
        self.assertAlmostEqual(3.63797880709171e-12, alm.getAf1(), delta=0.0)
        self.assertEqual(63, alm.getHealth())
        self.assertEqual(0, alm.getURA())
        self.assertEqual(11, alm.getSatConfiguration())
        self.assertEqual("SEM", alm.getSource())
        self.assertAlmostEqual(0.0, alm.getDate().durationFrom(GNSSDate(862, 319488.0, SatelliteSystem.GPS).getDate()),
                               delta=1.0e-15)
        self.assertAlmostEqual(0.0, alm.getCic(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCis(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCrs(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCuc(), delta=0.0)
        self.assertAlmostEqual(0.0, alm.getCus(), delta=0.0)
        self.assertAlmostEqual(1.4484676213604242e-4, alm.getMeanMotion0(), delta=0.0)


if __name__ == '__main__':
    unittest.main()
