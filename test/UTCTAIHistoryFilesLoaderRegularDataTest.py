# Python version translated from Java by Claude
# Original: org.orekit.time.UTCTAIHistoryFilesLoaderRegularDataTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import TimeScalesFactory, AbsoluteDate


class UTCTAIHistoryFilesLoaderRegularDataTest(unittest.TestCase):

    def testRegular(self):
        self.assertAlmostEqual(-32.0,
                               TimeScalesFactory.getUTC().offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble(),
                               delta=10e-8)

    def testFirstLeap(self):
        utc = TimeScalesFactory.getUTC()
        afterLeap = AbsoluteDate(1961, 1, 1, 0, 0, 0.0, utc)
        # No cast needed in JPype; getFirstKnownLeapSecond() is available on the returned object
        self.assertAlmostEqual(1.4228180,
                               afterLeap.durationFrom(utc.getFirstKnownLeapSecond()),
                               delta=1.0e-12)

    def testLastLeap(self):
        utc = TimeScalesFactory.getUTC()
        afterLeap = AbsoluteDate(2017, 1, 1, 0, 0, 0.0, utc)
        self.assertAlmostEqual(1.0,
                               afterLeap.durationFrom(utc.getLastKnownLeapSecond()),
                               delta=1.0e-12)


if __name__ == '__main__':
    unittest.main()
