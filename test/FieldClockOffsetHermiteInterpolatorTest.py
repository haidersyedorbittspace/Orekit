"""Python translation of org.orekit.time.FieldClockOffsetHermiteInterpolatorTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from java.util import Arrays  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.time import (  # noqa: E402
    FieldAbsoluteDate,
    FieldClockOffset,
    FieldClockOffsetHermiteInterpolator,
)


class FieldClockOffsetHermiteInterpolatorTest(unittest.TestCase):

    def test_no_rate(self):
        field = Binary64Field.getInstance()
        zero = field.getZero()
        t0 = FieldAbsoluteDate.getGalileoEpoch(field)
        interpolator = FieldClockOffsetHermiteInterpolator(4)
        interpolated = interpolator.interpolate(
            t0.shiftedBy(2.5),
            Arrays.asList(
                FieldClockOffset(t0.shiftedBy(0), zero.newInstance(0.0), zero.newInstance(float('nan')), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(1), zero.newInstance(1.0), zero.newInstance(float('nan')), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(2), zero.newInstance(4.0), zero.newInstance(float('nan')), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(3), zero.newInstance(9.0), zero.newInstance(float('nan')), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(4), zero.newInstance(16.0), zero.newInstance(float('nan')), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(5), zero.newInstance(25.0), zero.newInstance(float('nan')), zero.newInstance(float('nan'))),
            ),
        )
        self.assertAlmostEqual(6.25, interpolated.getOffset().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(5.00, interpolated.getRate().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(2.00, interpolated.getAcceleration().getReal(), delta=1.0e-15)

    def test_no_acceleration(self):
        field = Binary64Field.getInstance()
        zero = field.getZero()
        t0 = FieldAbsoluteDate.getGalileoEpoch(field)
        interpolator = FieldClockOffsetHermiteInterpolator(4)
        interpolated = interpolator.interpolate(
            t0.shiftedBy(2.5),
            Arrays.asList(
                FieldClockOffset(t0.shiftedBy(0), zero.newInstance(0.0), zero.newInstance(0.0), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(1), zero.newInstance(1.0), zero.newInstance(2.0), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(2), zero.newInstance(4.0), zero.newInstance(4.0), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(3), zero.newInstance(9.0), zero.newInstance(6.0), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(4), zero.newInstance(16.0), zero.newInstance(8.0), zero.newInstance(float('nan'))),
                FieldClockOffset(t0.shiftedBy(5), zero.newInstance(25.0), zero.newInstance(10.0), zero.newInstance(float('nan'))),
            ),
        )
        self.assertAlmostEqual(6.25, interpolated.getOffset().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(5.00, interpolated.getRate().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(2.00, interpolated.getAcceleration().getReal(), delta=1.0e-15)

    def test_complete(self):
        field = Binary64Field.getInstance()
        zero = field.getZero()
        t0 = FieldAbsoluteDate.getGalileoEpoch(field)
        interpolator = FieldClockOffsetHermiteInterpolator(4)
        interpolated = interpolator.interpolate(
            t0.shiftedBy(2.5),
            Arrays.asList(
                FieldClockOffset(t0.shiftedBy(0), zero.newInstance(0.0), zero.newInstance(0.0), zero.newInstance(2.0)),
                FieldClockOffset(t0.shiftedBy(1), zero.newInstance(1.0), zero.newInstance(2.0), zero.newInstance(2.0)),
                FieldClockOffset(t0.shiftedBy(2), zero.newInstance(4.0), zero.newInstance(4.0), zero.newInstance(2.0)),
                FieldClockOffset(t0.shiftedBy(3), zero.newInstance(9.0), zero.newInstance(6.0), zero.newInstance(2.0)),
                FieldClockOffset(t0.shiftedBy(4), zero.newInstance(16.0), zero.newInstance(8.0), zero.newInstance(2.0)),
                FieldClockOffset(t0.shiftedBy(5), zero.newInstance(25.0), zero.newInstance(10.0), zero.newInstance(2.0)),
            ),
        )
        self.assertAlmostEqual(6.25, interpolated.getOffset().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(5.00, interpolated.getRate().getReal(), delta=1.0e-15)
        self.assertAlmostEqual(2.00, interpolated.getAcceleration().getReal(), delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
