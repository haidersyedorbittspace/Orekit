import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JLong

from org.orekit.estimation.measurements.gnss import (
    IntegerLeastSquareComparator, IntegerLeastSquareSolution)


class IntegerLeastSquareComparatorTest(unittest.TestCase):

    def test_compare(self):
        comparator = IntegerLeastSquareComparator()

        empty = JArray(JLong)([])
        self.assertEqual(-1, comparator.compare(IntegerLeastSquareSolution(empty, 1.0),
                                                 IntegerLeastSquareSolution(empty, 2.0)))
        self.assertEqual(1,  comparator.compare(IntegerLeastSquareSolution(empty, 2.0),
                                                 IntegerLeastSquareSolution(empty, 1.0)))
        self.assertEqual(0,  comparator.compare(IntegerLeastSquareSolution(empty, 1.0),
                                                 IntegerLeastSquareSolution(empty, 1.0)))
        self.assertEqual(-1, comparator.compare(None, IntegerLeastSquareSolution(empty, 1.0)))
        self.assertEqual(0,  comparator.compare(None, None))
        self.assertEqual(1,  comparator.compare(IntegerLeastSquareSolution(empty, 1.0), None))


if __name__ == '__main__':
    unittest.main()
