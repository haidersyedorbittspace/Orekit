# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.QuadraticFieldClockModelTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.estimation.measurements import QuadraticFieldClockModel  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402


class QuadraticFieldClockModelTest(unittest.TestCase):

    def test_value_field(self):
        field = Binary64Field.getInstance()
        t0 = FieldAbsoluteDate(field, AbsoluteDate.GALILEO_EPOCH)
        clock = QuadraticFieldClockModel(
            t0,
            field.getZero().newInstance(math.ldexp(1.0, -8)),
            field.getZero().newInstance(math.ldexp(1.0, -9)),
            field.getZero().newInstance(math.ldexp(1.0, -10))
        )
        self.assertAlmostEqual(1.00 / 256.0, clock.getOffset(t0).getOffset().getReal(),                delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 256.0, clock.getOffset(t0.shiftedBy(1.0)).getOffset().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 256.0, clock.getOffset(t0.shiftedBy(2.0)).getOffset().getReal(), delta=1.0e-15)

    def test_rate_field(self):
        field = Binary64Field.getInstance()
        t0 = FieldAbsoluteDate(field, AbsoluteDate.GALILEO_EPOCH)
        clock = QuadraticFieldClockModel(
            t0,
            field.getZero().newInstance(math.ldexp(1.0, -8)),
            field.getZero().newInstance(math.ldexp(1.0, -9)),
            field.getZero().newInstance(math.ldexp(1.0, -10))
        )
        self.assertAlmostEqual(1.00 / 512, clock.getOffset(t0).getRate().getReal(),                delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 512, clock.getOffset(t0.shiftedBy(1.0)).getRate().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 512, clock.getOffset(t0.shiftedBy(2.0)).getRate().getReal(), delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
