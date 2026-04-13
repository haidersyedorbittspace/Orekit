"""Python translation of org.orekit.time.UTCTAIHistoryFilesLoaderNoDataTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import clear_factories, setup_orekit_curdir  # noqa: E402

from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402


class UTCTAIHistoryFilesLoaderNoDataTest(unittest.TestCase):

    def setUp(self):
        clear_factories()

    def tearDown(self):
        clear_factories()
        setup_orekit_curdir("resources/regular-data")

    def test_no_data(self):
        with self.assertRaises(OrekitException):
            setup_orekit_curdir("resources/no-data")
            TimeScalesFactory.getUTC().offsetFromTAI(AbsoluteDate.J2000_EPOCH)


if __name__ == '__main__':
    unittest.main()
