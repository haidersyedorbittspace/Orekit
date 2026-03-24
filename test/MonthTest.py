# Python version translated from Java by Claude
# Original: org.orekit.time.MonthTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import Month
from org.orekit.errors import OrekitIllegalArgumentException


class MonthTest(unittest.TestCase):

    def testUpperCaseName(self):
        self.assertEqual("JANUARY",   Month.JANUARY.getUpperCaseName())
        self.assertEqual("FEBRUARY",  Month.FEBRUARY.getUpperCaseName())
        self.assertEqual("MARCH",     Month.MARCH.getUpperCaseName())
        self.assertEqual("APRIL",     Month.APRIL.getUpperCaseName())
        self.assertEqual("MAY",       Month.MAY.getUpperCaseName())
        self.assertEqual("JUNE",      Month.JUNE.getUpperCaseName())
        self.assertEqual("JULY",      Month.JULY.getUpperCaseName())
        self.assertEqual("AUGUST",    Month.AUGUST.getUpperCaseName())
        self.assertEqual("SEPTEMBER", Month.SEPTEMBER.getUpperCaseName())
        self.assertEqual("OCTOBER",   Month.OCTOBER.getUpperCaseName())
        self.assertEqual("NOVEMBER",  Month.NOVEMBER.getUpperCaseName())
        self.assertEqual("DECEMBER",  Month.DECEMBER.getUpperCaseName())

    def testLowerCaseName(self):
        self.assertEqual("january",   Month.JANUARY.getLowerCaseName())
        self.assertEqual("february",  Month.FEBRUARY.getLowerCaseName())
        self.assertEqual("march",     Month.MARCH.getLowerCaseName())
        self.assertEqual("april",     Month.APRIL.getLowerCaseName())
        self.assertEqual("may",       Month.MAY.getLowerCaseName())
        self.assertEqual("june",      Month.JUNE.getLowerCaseName())
        self.assertEqual("july",      Month.JULY.getLowerCaseName())
        self.assertEqual("august",    Month.AUGUST.getLowerCaseName())
        self.assertEqual("september", Month.SEPTEMBER.getLowerCaseName())
        self.assertEqual("october",   Month.OCTOBER.getLowerCaseName())
        self.assertEqual("november",  Month.NOVEMBER.getLowerCaseName())
        self.assertEqual("december",  Month.DECEMBER.getLowerCaseName())

    def testCapitalizedCaseName(self):
        self.assertEqual("January",   Month.JANUARY.getCapitalizedName())
        self.assertEqual("February",  Month.FEBRUARY.getCapitalizedName())
        self.assertEqual("March",     Month.MARCH.getCapitalizedName())
        self.assertEqual("April",     Month.APRIL.getCapitalizedName())
        self.assertEqual("May",       Month.MAY.getCapitalizedName())
        self.assertEqual("June",      Month.JUNE.getCapitalizedName())
        self.assertEqual("July",      Month.JULY.getCapitalizedName())
        self.assertEqual("August",    Month.AUGUST.getCapitalizedName())
        self.assertEqual("September", Month.SEPTEMBER.getCapitalizedName())
        self.assertEqual("October",   Month.OCTOBER.getCapitalizedName())
        self.assertEqual("November",  Month.NOVEMBER.getCapitalizedName())
        self.assertEqual("December",  Month.DECEMBER.getCapitalizedName())

    def testUpperCaseAbbreviation(self):
        self.assertEqual("JAN", Month.JANUARY.getUpperCaseAbbreviation())
        self.assertEqual("FEB", Month.FEBRUARY.getUpperCaseAbbreviation())
        self.assertEqual("MAR", Month.MARCH.getUpperCaseAbbreviation())
        self.assertEqual("APR", Month.APRIL.getUpperCaseAbbreviation())
        self.assertEqual("MAY", Month.MAY.getUpperCaseAbbreviation())
        self.assertEqual("JUN", Month.JUNE.getUpperCaseAbbreviation())
        self.assertEqual("JUL", Month.JULY.getUpperCaseAbbreviation())
        self.assertEqual("AUG", Month.AUGUST.getUpperCaseAbbreviation())
        self.assertEqual("SEP", Month.SEPTEMBER.getUpperCaseAbbreviation())
        self.assertEqual("OCT", Month.OCTOBER.getUpperCaseAbbreviation())
        self.assertEqual("NOV", Month.NOVEMBER.getUpperCaseAbbreviation())
        self.assertEqual("DEC", Month.DECEMBER.getUpperCaseAbbreviation())

    def testLowerCaseAbbreviation(self):
        self.assertEqual("jan", Month.JANUARY.getLowerCaseAbbreviation())
        self.assertEqual("feb", Month.FEBRUARY.getLowerCaseAbbreviation())
        self.assertEqual("mar", Month.MARCH.getLowerCaseAbbreviation())
        self.assertEqual("apr", Month.APRIL.getLowerCaseAbbreviation())
        self.assertEqual("may", Month.MAY.getLowerCaseAbbreviation())
        self.assertEqual("jun", Month.JUNE.getLowerCaseAbbreviation())
        self.assertEqual("jul", Month.JULY.getLowerCaseAbbreviation())
        self.assertEqual("aug", Month.AUGUST.getLowerCaseAbbreviation())
        self.assertEqual("sep", Month.SEPTEMBER.getLowerCaseAbbreviation())
        self.assertEqual("oct", Month.OCTOBER.getLowerCaseAbbreviation())
        self.assertEqual("nov", Month.NOVEMBER.getLowerCaseAbbreviation())
        self.assertEqual("dec", Month.DECEMBER.getLowerCaseAbbreviation())

    def testCapitalizedCaseAbbreviation(self):
        self.assertEqual("Jan", Month.JANUARY.getCapitalizedAbbreviation())
        self.assertEqual("Feb", Month.FEBRUARY.getCapitalizedAbbreviation())
        self.assertEqual("Mar", Month.MARCH.getCapitalizedAbbreviation())
        self.assertEqual("Apr", Month.APRIL.getCapitalizedAbbreviation())
        self.assertEqual("May", Month.MAY.getCapitalizedAbbreviation())
        self.assertEqual("Jun", Month.JUNE.getCapitalizedAbbreviation())
        self.assertEqual("Jul", Month.JULY.getCapitalizedAbbreviation())
        self.assertEqual("Aug", Month.AUGUST.getCapitalizedAbbreviation())
        self.assertEqual("Sep", Month.SEPTEMBER.getCapitalizedAbbreviation())
        self.assertEqual("Oct", Month.OCTOBER.getCapitalizedAbbreviation())
        self.assertEqual("Nov", Month.NOVEMBER.getCapitalizedAbbreviation())
        self.assertEqual("Dec", Month.DECEMBER.getCapitalizedAbbreviation())

    def testParsing(self):
        self.assertEqual(Month.AUGUST, Month.parseMonth("   AUGUST "))
        self.assertEqual(Month.AUGUST, Month.parseMonth(" august  "))
        self.assertEqual(Month.AUGUST, Month.parseMonth("August"))
        self.assertEqual(Month.AUGUST, Month.parseMonth("\tAUG"))
        self.assertEqual(Month.AUGUST, Month.parseMonth("august"))
        self.assertEqual(Month.AUGUST, Month.parseMonth("Aug"))
        self.assertEqual(Month.AUGUST, Month.parseMonth("aUgUsT  "))
        self.assertEqual(Month.AUGUST, Month.parseMonth(" 8 "))
        self.assertEqual(Month.AUGUST, Month.parseMonth("00008"))

    def testParsingErrorEmpty(self):
        with self.assertRaises(Exception):
            Month.parseMonth("  ")

    def testParsingErrorTooLow(self):
        with self.assertRaises(Exception):
            Month.parseMonth("0")

    def testParsingErrorTooHigh(self):
        with self.assertRaises(Exception):
            Month.parseMonth("13")

    def testParsingErrorCorruptedString(self):
        with self.assertRaises(Exception):
            Month.parseMonth("AUGUSTE")


if __name__ == '__main__':
    unittest.main()
