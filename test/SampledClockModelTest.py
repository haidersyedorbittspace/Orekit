"""Python translation of org.orekit.time.SampledClockModelTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from java.util import ArrayList  # noqa: E402
from jpype import JArray, JDouble  # noqa: E402
from org.hipparchus.analysis.polynomials import PolynomialFunction  # noqa: E402
from org.hipparchus.util import Binary64Field, FastMath  # noqa: E402
from org.orekit.time import AbsoluteDate, ClockOffset, FieldAbsoluteDate, SampledClockModel, TimeScalesFactory  # noqa: E402


class SampledClockModelTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_cubic_no_rate(self):
        c = PolynomialFunction(JArray(JDouble)([
            FastMath.scalb(1.0, -6),
            FastMath.scalb(1.0, -7),
            FastMath.scalb(1.0, -8),
            FastMath.scalb(1.0, -9),
        ]))
        c_dot = c.polynomialDerivative()
        c_dot_dot = c_dot.polynomialDerivative()
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        sample = ArrayList()
        dt = 0.0
        while dt < 10:
            sample.add(ClockOffset(t0.shiftedBy(dt), c.value(dt), float('nan'), float('nan')))
            dt += FastMath.scalb(1, -4)
        clock_model = SampledClockModel(sample, 4)
        dt = 0.02
        while dt < 0.98:
            co = clock_model.getOffset(t0.shiftedBy(dt))
            self.assertAlmostEqual(dt, co.getDate().durationFrom(t0), delta=1.0e-15)
            self.assertAlmostEqual(c.value(dt), co.getOffset(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot.value(dt), co.getRate(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot_dot.value(dt), co.getAcceleration(), delta=1.0e-15)
            dt += 0.02

        self.assertEqual(t0, clock_model.getCache().getEarliest().getDate())
        self.assertEqual(t0.shiftedBy(9.9375), clock_model.getCache().getLatest().getDate())
        self.assertEqual(4, clock_model.getCache().getMaxNeighborsSize())
        self.assertEqual(160, clock_model.getCache().getAll().size())

    def test_cubic_no_acceleration(self):
        c = PolynomialFunction(JArray(JDouble)([
            FastMath.scalb(1.0, -6),
            FastMath.scalb(1.0, -7),
            FastMath.scalb(1.0, -8),
            FastMath.scalb(1.0, -9),
        ]))
        c_dot = c.polynomialDerivative()
        c_dot_dot = c_dot.polynomialDerivative()
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        sample = ArrayList()
        dt = 0.0
        while dt < 10:
            sample.add(ClockOffset(t0.shiftedBy(dt), c.value(dt), c_dot.value(dt), float('nan')))
            dt += FastMath.scalb(1, -4)
        clock_model = SampledClockModel(sample, 2)
        dt = 0.02
        while dt < 0.98:
            co = clock_model.getOffset(t0.shiftedBy(dt))
            self.assertAlmostEqual(dt, co.getDate().durationFrom(t0), delta=1.0e-15)
            self.assertAlmostEqual(c.value(dt), co.getOffset(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot.value(dt), co.getRate(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot_dot.value(dt), co.getAcceleration(), delta=1.0e-15)
            dt += 0.02

    def test_cubic_no_rate_field(self):
        self._do_test_cubic_no_rate(Binary64Field.getInstance())

    def _do_test_cubic_no_rate(self, field):
        c = PolynomialFunction(JArray(JDouble)([
            FastMath.scalb(1.0, -6),
            FastMath.scalb(1.0, -7),
            FastMath.scalb(1.0, -8),
            FastMath.scalb(1.0, -9),
        ]))
        c_dot = c.polynomialDerivative()
        c_dot_dot = c_dot.polynomialDerivative()
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        t0f = FieldAbsoluteDate(field, t0)
        sample = ArrayList()
        dt = 0.0
        while dt < 10:
            sample.add(ClockOffset(t0.shiftedBy(dt), c.value(dt), float('nan'), float('nan')))
            dt += FastMath.scalb(1, -4)
        clock_model = SampledClockModel(sample, 4)
        dt = 0.02
        while dt < 0.98:
            dtf = field.getZero().newInstance(dt)
            co = clock_model.getOffset(t0f.shiftedBy(dtf))
            self.assertAlmostEqual(dt, co.getDate().durationFrom(t0).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(c.value(dtf).getReal(), co.getOffset().getReal(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot.value(dtf).getReal(), co.getRate().getReal(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot_dot.value(dtf).getReal(), co.getAcceleration().getReal(), delta=1.0e-15)
            dt += 0.02

    def test_cubic_no_acceleration_field(self):
        self._do_test_cubic_no_acceleration(Binary64Field.getInstance())

    def _do_test_cubic_no_acceleration(self, field):
        c = PolynomialFunction(JArray(JDouble)([
            FastMath.scalb(1.0, -6),
            FastMath.scalb(1.0, -7),
            FastMath.scalb(1.0, -8),
            FastMath.scalb(1.0, -9),
        ]))
        c_dot = c.polynomialDerivative()
        c_dot_dot = c_dot.polynomialDerivative()
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        t0f = FieldAbsoluteDate(field, t0)
        sample = ArrayList()
        dt = 0.0
        while dt < 10:
            sample.add(ClockOffset(t0.shiftedBy(dt), c.value(dt), c_dot.value(dt), float('nan')))
            dt += FastMath.scalb(1, -4)
        clock_model = SampledClockModel(sample, 2)
        dt = 0.02
        while dt < 0.98:
            dtf = field.getZero().newInstance(dt)
            co = clock_model.getOffset(t0f.shiftedBy(dtf))
            self.assertAlmostEqual(dt, co.getDate().durationFrom(t0).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(c.value(dtf).getReal(), co.getOffset().getReal(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot.value(dtf).getReal(), co.getRate().getReal(), delta=1.0e-15)
            self.assertAlmostEqual(c_dot_dot.value(dtf).getReal(), co.getAcceleration().getReal(), delta=1.0e-15)
            dt += 0.02


if __name__ == '__main__':
    unittest.main()
