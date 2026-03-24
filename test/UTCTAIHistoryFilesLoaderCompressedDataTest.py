# Python version translated from Java by Claude
# Original: org.orekit.time.UTCTAIHistoryFilesLoaderCompressedDataTest
#
# This test loads from 'compressed-data' subfolder rather than the default resources.
# setUp/tearDown reload/reset Orekit state around each test.

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources")

from org.orekit.time import TimeScalesFactory, AbsoluteDate
from org.orekit.data import DataContext


class UTCTAIHistoryFilesLoaderCompressedDataTest(unittest.TestCase):

    def setUp(self):
        # Reset Orekit factories and reload from compressed-data
        DataContext.getDefault().getTimeScales()  # ensure default context exists
        setup_orekit_data(filenames='resources/compressed-data', from_pip_library=False)

    def tearDown(self):
        from org.orekit.data import DataProvidersManager
        DataContext.getDefault().getDataProvidersManager().clearLoadedDataNames()

    def testCompressed(self):
        self.assertAlmostEqual(-32.0,
                               TimeScalesFactory.getUTC().offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble(),
                               delta=1.0e-8)


if __name__ == '__main__':
    unittest.main()
