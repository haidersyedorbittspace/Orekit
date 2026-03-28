# Python version translated from Java by Claude
# Original: org.orekit.propagation.semianalytical.dsst.utilities.NewcombOperatorTest

import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, clear_factories
setup_orekit_curdir("resources/regular-data")

from org.orekit.propagation.semianalytical.dsst.utilities import NewcombOperators  # noqa: E402


class NewcombOperatorTest(unittest.TestCase):

    def setUp(self):
        clear_factories()

    def test_recursion(self):
        for n in range(2, 10):
            mnm1 = -n - 1
            for s in range(10):
                newcomb10 = NewcombOperators.getValue(1, 0, mnm1, s)
                newcalc10 = s - mnm1 / 2.0
                self.assertAlmostEqual(newcalc10, newcomb10, delta=0.0)

                newcomb11 = NewcombOperators.getValue(1, 1, mnm1, s)
                newcalc11 = (-8 * s * s + 2 * mnm1 * mnm1 + 10 * mnm1 + 12) / 8.0
                self.assertAlmostEqual(newcalc11, newcomb11, delta=0.0)

                newcomb20 = NewcombOperators.getValue(2, 0, mnm1, s)
                newcalc20 = (4.0 * s * s + 5 * s - 4 * mnm1 * s + mnm1 * mnm1 - 3 * mnm1) / 8.0
                self.assertAlmostEqual(newcalc20, newcomb20, delta=0.0)

                newcomb02 = NewcombOperators.getValue(0, 2, mnm1, s)
                newcalc02 = (4.0 * s * s - 5 * s + 4 * mnm1 * s + mnm1 * mnm1 - 3 * mnm1) / 8.0
                self.assertAlmostEqual(newcalc02, newcomb02, delta=0.0)

                newcomb21 = NewcombOperators.getValue(2, 1, mnm1, s)
                newcalc21 = (-s*s*s/2.0 + (mnm1*s*s)/4.0 - (5.0*s*s)/8.0 +
                             (mnm1*mnm1*s)/8.0 + (21.0*mnm1*s)/16.0 + (11*s)/8.0 -
                             mnm1*mnm1*mnm1/16.0 - (7.0*mnm1*mnm1)/16.0 - (9.0*mnm1)/16.0)
                self.assertAlmostEqual(newcalc21, newcomb21, delta=1e-14)

                newcomb12 = NewcombOperators.getValue(1, 2, mnm1, s)
                newcalc12 = (s*s*s/2.0 + (mnm1*s*s)/4.0 - (5.0*s*s)/8.0 -
                             (mnm1*mnm1*s)/8.0 - (21.0*mnm1*s)/16.0 - (11*s)/8.0 -
                             mnm1*mnm1*mnm1/16.0 - (7.0*mnm1*mnm1)/16.0 - (9.0*mnm1)/16.0)
                self.assertAlmostEqual(newcalc12, newcomb12, delta=1e-14)

                newcomb22 = NewcombOperators.getValue(2, 2, mnm1, s)
                newcalc22 = (s*s*s*s/4.0 - (mnm1*mnm1*s*s)/8.0 - mnm1*s*s -
                             (105.0*s*s)/64.0 + mnm1*mnm1*mnm1*mnm1/64.0 +
                             (7.0*mnm1*mnm1*mnm1)/32.0 + (71.0*mnm1*mnm1)/64.0 +
                             (77.0*mnm1)/32.0 + 15.0/8.0)
                self.assertAlmostEqual(newcalc22, newcomb22, delta=1e-14)

    def test_value_ref(self):
        n = -17
        s = 14
        rho = 12
        sig = 12
        value = NewcombOperators.getValue(rho, sig, n, s)
        self.assertAlmostEqual(90061805802.16286, value, delta=0.1)


if __name__ == '__main__':
    unittest.main()
