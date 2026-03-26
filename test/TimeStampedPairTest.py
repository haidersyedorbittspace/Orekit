"""
Translated from Java TimeStampedPairTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from jpype import JImplements, JOverride

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import AbsoluteDate, TimeStamped, TimeStampedPair  # noqa: E402
from org.orekit.errors import OrekitIllegalArgumentException  # noqa: E402


def make_time_stamped(date):
    """Create a Python object implementing TimeStamped with a fixed date."""
    @JImplements('org.orekit.time.TimeStamped')
    class _TS:
        @JOverride
        def getDate(self):
            return date
    return _TS()


class TimeStampedPairTest(unittest.TestCase):

    def testErrorThrownWhenUsingDifferentDates(self):
        value1 = make_time_stamped(AbsoluteDate())
        value2 = make_time_stamped(AbsoluteDate().shiftedBy(1.0))

        with self.assertRaises(Exception) as ctx:
            TimeStampedPair(value1, value2)

        self.assertIn("does not match second date", str(ctx.exception))

    def testGetters(self):
        default_date = AbsoluteDate()
        value1 = make_time_stamped(default_date)
        value2 = make_time_stamped(default_date)

        pair = TimeStampedPair(value1, value2)

        self.assertEqual(default_date, pair.getDate())
        self.assertEqual(value1, pair.getFirst())
        self.assertEqual(value2, pair.getSecond())


if __name__ == '__main__':
    unittest.main()
