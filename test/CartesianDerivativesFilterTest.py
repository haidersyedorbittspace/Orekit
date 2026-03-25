# Python version translated from Java by Claude
# Original: org.orekit.utils.CartesianDerivativesFilterTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.utils import CartesianDerivativesFilter  # noqa: E402


class CartesianDerivativesFilterTest(unittest.TestCase):

    def test_list(self):
        self.assertEqual(3, len(CartesianDerivativesFilter.values()))

    def test_order(self):
        self.assertEqual(0, CartesianDerivativesFilter.USE_P.getMaxOrder())
        self.assertEqual(1, CartesianDerivativesFilter.USE_PV.getMaxOrder())
        self.assertEqual(2, CartesianDerivativesFilter.USE_PVA.getMaxOrder())

    def test_build_from_order(self):
        self.assertEqual(CartesianDerivativesFilter.USE_P,   CartesianDerivativesFilter.getFilter(0))
        self.assertEqual(CartesianDerivativesFilter.USE_PV,  CartesianDerivativesFilter.getFilter(1))
        self.assertEqual(CartesianDerivativesFilter.USE_PVA, CartesianDerivativesFilter.getFilter(2))

    def test_no_negative_order(self):
        with self.assertRaises(Exception):
            CartesianDerivativesFilter.getFilter(-1)

    def test_no_order3(self):
        with self.assertRaises(Exception):
            CartesianDerivativesFilter.getFilter(3)


if __name__ == '__main__':
    unittest.main()
