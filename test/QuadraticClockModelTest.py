# Python version translated from Java by Claude
# Original: org.orekit.estimation.measurements.QuadraticClockModelTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.analysis.differentiation import GradientField  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.estimation.measurements import QuadraticClockModel, QuadraticFieldClockModel  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import ParameterDriver  # noqa: E402


class QuadraticClockModelTest(unittest.TestCase):

    def test_value(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        self.assertAlmostEqual(1.00 / 256.0, clock.getOffset(t0).getOffset(),                delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 256.0, clock.getOffset(t0.shiftedBy(1.0)).getOffset(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 256.0, clock.getOffset(t0.shiftedBy(2.0)).getOffset(), delta=1.0e-15)

    def test_value_field(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        t064 = FieldAbsoluteDate(Binary64Field.getInstance(), t0)
        self.assertAlmostEqual(1.00 / 256.0, clock.getOffset(t064).getOffset().getReal(),                delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 256.0, clock.getOffset(t064.shiftedBy(1.0)).getOffset().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 256.0, clock.getOffset(t064.shiftedBy(2.0)).getOffset().getReal(), delta=1.0e-15)

    def test_rate(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        self.assertAlmostEqual(1.00 / 512, clock.getOffset(t0).getRate(),                delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 512, clock.getOffset(t0.shiftedBy(1.0)).getRate(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 512, clock.getOffset(t0.shiftedBy(2.0)).getRate(), delta=1.0e-15)

    def test_rate_field(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        t064 = FieldAbsoluteDate(Binary64Field.getInstance(), t0)
        self.assertAlmostEqual(1.00 / 512, clock.getOffset(t064).getRate().getReal(),                delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 512, clock.getOffset(t064.shiftedBy(1.0)).getRate().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 512, clock.getOffset(t064.shiftedBy(2.0)).getRate().getReal(), delta=1.0e-15)

    def test_acceleration(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        self.assertAlmostEqual(2.00 / 1024, clock.getOffset(t0).getAcceleration(),                delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 1024, clock.getOffset(t0.shiftedBy(1.0)).getAcceleration(), delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 1024, clock.getOffset(t0.shiftedBy(2.0)).getAcceleration(), delta=1.0e-15)

    def test_acceleration_field(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        t064 = FieldAbsoluteDate(Binary64Field.getInstance(), t0)
        self.assertAlmostEqual(2.00 / 1024, clock.getOffset(t064).getAcceleration().getReal(),                delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 1024, clock.getOffset(t064.shiftedBy(1.0)).getAcceleration().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(2.00 / 1024, clock.getOffset(t064.shiftedBy(2.0)).getAcceleration().getReal(), delta=1.0e-15)

    def test_validity(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -8), math.ldexp(1.0, -9), math.ldexp(1.0, -10))
        self.assertEqual(AbsoluteDate.PAST_INFINITY, clock.getValidityStart())
        self.assertEqual(AbsoluteDate.FUTURE_INFINITY, clock.getValidityEnd())

    def test_safe_reference_date(self):
        a0 = ParameterDriver("a0", 0.0, 1.0, float('-inf'), float('inf'))
        a1 = ParameterDriver("a1", 0.0, 1.0, float('-inf'), float('inf'))
        a2 = ParameterDriver("a2", 0.0, 1.0, float('-inf'), float('inf'))
        clock = QuadraticClockModel(a0, a1, a2)

        # OK to have no reference date if a1 and a2 are both zero
        a0.setValue(0.125)
        self.assertAlmostEqual(0.125, clock.getOffset(AbsoluteDate.GALILEO_EPOCH).getOffset())

        # not OK to have no reference date if a1 is non zero
        a1.setValue(1.0)
        try:
            clock.getOffset(AbsoluteDate.GALILEO_EPOCH)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.NO_REFERENCE_DATE_FOR_PARAMETER, oe.getSpecifier())
            self.assertEqual(a0.getName(), oe.getParts()[0])

        # not OK to have no reference date if a2 is non zero
        a1.setValue(0.0)
        a2.setValue(1.0)
        try:
            clock.getOffset(AbsoluteDate.GALILEO_EPOCH)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.NO_REFERENCE_DATE_FOR_PARAMETER, oe.getSpecifier())
            self.assertEqual(a0.getName(), oe.getParts()[0])

        # back to OK if we reset drift and acceleration
        a2.setValue(0)
        self.assertAlmostEqual(0.125, clock.getOffset(AbsoluteDate.GALILEO_EPOCH).getOffset())

    def test_gradient(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        a0 = ParameterDriver("a0", 0.0, 1.0, float('-inf'), float('inf'))
        a1 = ParameterDriver("a1", 0.0, 1.0, float('-inf'), float('inf'))
        a2 = ParameterDriver("a2", 0.0, 1.0, float('-inf'), float('inf'))
        clock = QuadraticClockModel(a0, a1, a2)

        nb_params = 0
        indices = {}
        a0.setValue(math.ldexp(1.0, -8))
        a0.setReferenceDate(t0)
        a0.setSelected(True)
        span = a0.getNamesSpanMap().getFirstSpan()
        while span is not None:
            indices[str(span.getData())] = nb_params
            nb_params += 1
            span = span.next()

        a1.setValue(math.ldexp(1.0, -9))
        a1.setReferenceDate(t0)
        a1.setSelected(True)
        span = a1.getNamesSpanMap().getFirstSpan()
        while span is not None:
            indices[str(span.getData())] = nb_params
            nb_params += 1
            span = span.next()

        a2.setValue(math.ldexp(1.0, -10))
        a2.setReferenceDate(t0)
        a2.setSelected(True)
        span = a2.getNamesSpanMap().getFirstSpan()
        while span is not None:
            indices[str(span.getData())] = nb_params
            nb_params += 1
            span = span.next()

        from java.util import HashMap  # noqa: E402
        from java.lang import Integer  # noqa: E402
        java_indices = HashMap()
        for k, v in indices.items():
            java_indices.put(k, Integer(v))

        gradient_model = clock.toGradientModel(nb_params, java_indices, t0)
        t0g = FieldAbsoluteDate(GradientField.getField(nb_params), t0)

        g0 = gradient_model.getOffset(t0g).getOffset()
        self.assertAlmostEqual(1.00 / 256, g0.getValue(), delta=1.0e-15)
        self.assertAlmostEqual(1.00, g0.getPartialDerivative(0), delta=1.0e-15)
        self.assertAlmostEqual(0.00, g0.getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(0.00, g0.getPartialDerivative(2), delta=1.0e-15)

        g1 = gradient_model.getOffset(t0g.shiftedBy(1.0)).getOffset()
        self.assertAlmostEqual(1.75 / 256, g1.getValue(), delta=1.0e-15)
        self.assertAlmostEqual(1.00, g1.getPartialDerivative(0), delta=1.0e-15)
        self.assertAlmostEqual(1.00, g1.getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(1.00, g1.getPartialDerivative(2), delta=1.0e-15)

        g2 = gradient_model.getOffset(t0g.shiftedBy(2.0)).getOffset()
        self.assertAlmostEqual(3.00 / 256, g2.getValue(), delta=1.0e-15)
        self.assertAlmostEqual(1.00, g2.getPartialDerivative(0), delta=1.0e-15)
        self.assertAlmostEqual(2.00, g2.getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(4.00, g2.getPartialDerivative(2), delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
