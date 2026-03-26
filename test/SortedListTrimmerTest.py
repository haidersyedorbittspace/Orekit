# Python version translated from Java by Claude
# Original: org.orekit.utils.SortedListTrimmerTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from java.util import ArrayList  # noqa: E402
from org.orekit.errors import OrekitMessages  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import SortedListTrimmer  # noqa: E402

# Arbitrary date used in all tests
DATE = AbsoluteDate.CCSDS_EPOCH


def _make_list(*dates):
    lst = ArrayList()
    for d in dates:
        lst.add(d)
    return lst


def _assert_sublist_equals(test_case, expected_java_list, actual_java_list):
    exp = list(expected_java_list)
    act = list(actual_java_list)
    test_case.assertEqual(len(exp), len(act))
    for e, a in zip(exp, act):
        test_case.assertEqual(e, a)


class SortedListTrimmerTest(unittest.TestCase):

    def setUp(self):
        self.data = _make_list(
            DATE,
            DATE.shiftedBy(1),
            DATE.shiftedBy(2),
            DATE.shiftedBy(3),
            DATE.shiftedBy(4),
            DATE.shiftedBy(5),
        )
        self.trimmer = SortedListTrimmer(3)

    def test_get_neighbors_sub_list(self):
        # exception for neighborsSize > data.size()
        with self.assertRaises(Exception) as ctx:
            SortedListTrimmer(self.data.size() + 1).getNeighborsSubList(DATE, self.data)
        self.assertEqual(OrekitMessages.NOT_ENOUGH_DATA, ctx.exception.getSpecifier())

        # exception for non-positive neighborsSize
        with self.assertRaises(Exception):
            SortedListTrimmer(0)

        # exception for null data
        with self.assertRaises(Exception):
            SortedListTrimmer(1).getNeighborsSubList(DATE, None)

        # exception for zero data
        from java.util import Collections  # noqa: E402
        with self.assertRaises(Exception) as ctx:
            SortedListTrimmer(1).getNeighborsSubList(DATE, Collections.emptyList())
        self.assertEqual(OrekitMessages.NOT_ENOUGH_DATA, ctx.exception.getSpecifier())

    def test_get_neighbors(self):
        size = self.data.size()

        # before first data — should throw UNABLE_TO_GENERATE_NEW_DATA_BEFORE
        with self.assertRaises(Exception) as ctx:
            self.trimmer.getNeighborsSubList(self.data.get(0).shiftedBy(-1), self.data)
        self.assertEqual(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE,
                         ctx.exception.getSpecifier())

        # on first date
        _assert_sublist_equals(self,
                               self.data.subList(0, 3),
                               self.trimmer.getNeighborsSubList(self.data.get(0), self.data))
        # between first and second date
        _assert_sublist_equals(self,
                               self.data.subList(0, 3),
                               self.trimmer.getNeighborsSubList(self.data.get(0).shiftedBy(0.5), self.data))
        # in the middle on a date
        _assert_sublist_equals(self,
                               self.data.subList(1, 4),
                               self.trimmer.getNeighborsSubList(self.data.get(2), self.data))
        # in the middle between dates
        _assert_sublist_equals(self,
                               self.data.subList(1, 4),
                               self.trimmer.getNeighborsSubList(self.data.get(2).shiftedBy(0.5), self.data))
        # just before last date
        _assert_sublist_equals(self,
                               self.data.subList(size - 3, size),
                               self.trimmer.getNeighborsSubList(self.data.get(size - 1).shiftedBy(-0.5), self.data))
        # on last date
        _assert_sublist_equals(self,
                               self.data.subList(size - 3, size),
                               self.trimmer.getNeighborsSubList(self.data.get(size - 1), self.data))

        # after last date — should throw UNABLE_TO_GENERATE_NEW_DATA_AFTER
        with self.assertRaises(Exception) as ctx:
            self.trimmer.getNeighborsSubList(self.data.get(size - 1).shiftedBy(1), self.data)
        self.assertEqual(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_AFTER,
                         ctx.exception.getSpecifier())

    def test_get_neighbors_single(self):
        trimmer = SortedListTrimmer(1)
        size = self.data.size()

        _assert_sublist_equals(self,
                               self.data.subList(0, 1),
                               trimmer.getNeighborsSubList(self.data.get(0), self.data))
        _assert_sublist_equals(self,
                               self.data.subList(0, 1),
                               trimmer.getNeighborsSubList(self.data.get(0).shiftedBy(0.5), self.data))
        _assert_sublist_equals(self,
                               self.data.subList(2, 3),
                               trimmer.getNeighborsSubList(self.data.get(2), self.data))
        _assert_sublist_equals(self,
                               self.data.subList(2, 3),
                               trimmer.getNeighborsSubList(self.data.get(2).shiftedBy(0.1), self.data))
        _assert_sublist_equals(self,
                               self.data.subList(size - 2, size - 1),
                               trimmer.getNeighborsSubList(self.data.get(size - 1).shiftedBy(-0.1), self.data))
        _assert_sublist_equals(self,
                               self.data.subList(size - 1, size),
                               trimmer.getNeighborsSubList(self.data.get(size - 1), self.data))

    def test_get_neighbors_size(self):
        self.assertEqual(3, self.trimmer.getNeighborsSize())

    def test_non_linear(self):
        non_linear_cache = _make_list(
            DATE.shiftedBy(10),
            DATE.shiftedBy(14),
            DATE.shiftedBy(18),
            DATE.shiftedBy(23),
            DATE.shiftedBy(30),
            DATE.shiftedBy(36),
            DATE.shiftedBy(45),
            DATE.shiftedBy(55),
            DATE.shiftedBy(67),
            DATE.shiftedBy(90),
            DATE.shiftedBy(118),
        )
        nl_trimmer = SortedListTrimmer(2)
        dt = 10.0
        while dt < 118:
            self._check_neighbors(nl_trimmer, non_linear_cache, dt)
            dt += 0.01

    def _check_neighbors(self, nl_trimmer, non_linear_cache, offset):
        s = nl_trimmer.getNeighborsSubList(DATE.shiftedBy(offset), non_linear_cache)
        self.assertEqual(2, s.size())
        self.assertLessEqual(float(s.get(0).durationFrom(DATE)), offset)
        self.assertGreater(float(s.get(1).durationFrom(DATE)), offset)


if __name__ == '__main__':
    unittest.main()
