import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JInt, JLong  # noqa: E402

from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.hipparchus.random import Well19937a  # noqa: E402
from org.hipparchus.util import MathArrays  # noqa: E402
from org.orekit.estimation.measurements.gnss import (  # noqa: E402
    IntegerBootstrapping, IntegerLeastSquareSolution, IntegerLeastSquareComparator)


class IntegerBootstrappingTest(unittest.TestCase):

    def test_joosten_tiberius_faq(self):
        # this test corresponds to the "LAMBDA: FAQs" paper by Peter Joosten and Christian Tiberius
        float_ambiguities = [5.450, 3.100, 2.970]
        indirection = JArray(JInt)([0, 1, 2])
        covariance = MatrixUtils.createRealMatrix([
            [6.290, 5.978, 0.544],
            [5.978, 6.292, 2.340],
            [0.544, 2.340, 6.288]
        ])

        bootstrap = IntegerBootstrapping(0.8)
        solutions = bootstrap.solveILS(1, float_ambiguities, indirection, covariance)
        if len(solutions) != 0:
            self.assertEqual(1, len(solutions))

    def test_random_problems(self):
        random = Well19937a(JLong(0x1c68f36088a9133a))
        count = [0, 0, 0]
        for _ in range(10000):
            n = max(2, 1 + random.nextInt(20))
            covariance = self._create_random_spd_matrix(n, random)
            indirection = self._create_random_indirection_array(n, random)
            result = self._do_test_ils(random, indirection, covariance)
            count[result] += 1

        self.assertEqual(50,   count[0])
        self.assertEqual(9950, count[1])

    def test_equals(self):
        comparator = IntegerLeastSquareComparator()
        from jpype import JArray, JLong
        sol_a = IntegerLeastSquareSolution(JArray(JLong)([1, 2, 3]), 4.0)
        sol_b = IntegerLeastSquareSolution(JArray(JLong)([9, 9, 9]), 4.0)
        sol_c = IntegerLeastSquareSolution(JArray(JLong)([9, 9, 9]), 9.0)
        self.assertEqual(0,  comparator.compare(sol_a, sol_b))
        self.assertEqual(-1, comparator.compare(sol_a, sol_c))

    def _do_test_ils(self, random, indirection, covariance):
        float_ambiguities = [2 * random.nextDouble() - 1.0 for _ in range(len(indirection))]
        bootstrap = IntegerBootstrapping(0.3)
        solutions = bootstrap.solveILS(1, float_ambiguities, indirection, covariance)
        if len(solutions) != 0:
            self.assertGreater(1 / solutions[0].getSquaredDistance(), 0.3)
        return len(solutions)

    def _create_random_spd_matrix(self, n, random):
        matrix = MatrixUtils.createRealMatrix(n, n)
        for i in range(n):
            for j in range(n):
                matrix.setEntry(i, j, 20 * random.nextDouble() - 10)
        return matrix.transposeMultiply(matrix)

    def _create_random_indirection_array(self, n, random):
        all_arr = JArray(JInt)(list(range(n)))
        MathArrays.shuffle(all_arr, 0, MathArrays.Position.TAIL, random)
        size = max(2, 1 + random.nextInt(n))
        return JArray(JInt)([all_arr[i] for i in range(size)])


if __name__ == '__main__':
    unittest.main()
