"""Python translation of org.orekit.time.AbsoluteDateInitializationTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.time import AbsoluteDate  # noqa: E402


class AbsoluteDateInitializationTest(unittest.TestCase):

    def test_absolute_date_initialization_without_leap_seconds(self):
        setup_orekit_curdir("resources/no-data")
        date = AbsoluteDate.J2000_EPOCH
        self.assertAlmostEqual(10.0, AbsoluteDate(date, 10.0).durationFrom(date), delta=0.0)


if __name__ == '__main__':
    unittest.main()
