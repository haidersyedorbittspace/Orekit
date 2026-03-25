# Python version translated from Java by Claude
# Original: org.orekit.utils.AngularDerivativesFilterTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.utils import AngularDerivativesFilter  # noqa: E402


class AngularDerivativesFilterTest(unittest.TestCase):

    def test_list(self):
        self.assertEqual(3, len(AngularDerivativesFilter.values()))

    def test_order(self):
        self.assertEqual(0, AngularDerivativesFilter.USE_R.getMaxOrder())
        self.assertEqual(1, AngularDerivativesFilter.USE_RR.getMaxOrder())
        self.assertEqual(2, AngularDerivativesFilter.USE_RRA.getMaxOrder())

    def test_build_from_order(self):
        self.assertEqual(AngularDerivativesFilter.USE_R,   AngularDerivativesFilter.getFilter(0))
        self.assertEqual(AngularDerivativesFilter.USE_RR,  AngularDerivativesFilter.getFilter(1))
        self.assertEqual(AngularDerivativesFilter.USE_RRA, AngularDerivativesFilter.getFilter(2))

    def test_no_negative_order(self):
        with self.assertRaises(Exception):
            AngularDerivativesFilter.getFilter(-1)

    def test_no_order3(self):
        with self.assertRaises(Exception):
            AngularDerivativesFilter.getFilter(3)


if __name__ == '__main__':
    unittest.main()
