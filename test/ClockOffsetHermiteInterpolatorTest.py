"""Python translation of org.orekit.time.ClockOffsetHermiteInterpolatorTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from java.lang import Double  # noqa: E402
from java.util import Arrays  # noqa: E402
from org.orekit.time import AbsoluteDate, ClockOffset, ClockOffsetHermiteInterpolator  # noqa: E402


class ClockOffsetHermiteInterpolatorTest(unittest.TestCase):

    def test_no_rate(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        interpolator = ClockOffsetHermiteInterpolator(4)
        interpolated = interpolator.interpolate(
            t0.shiftedBy(2.5),
            Arrays.asList(
                ClockOffset(t0.shiftedBy(0), 0.0, Double.NaN, Double.NaN),
                ClockOffset(t0.shiftedBy(1), 1.0, Double.NaN, Double.NaN),
                ClockOffset(t0.shiftedBy(2), 4.0, Double.NaN, Double.NaN),
                ClockOffset(t0.shiftedBy(3), 9.0, Double.NaN, Double.NaN),
                ClockOffset(t0.shiftedBy(4), 16.0, Double.NaN, Double.NaN),
                ClockOffset(t0.shiftedBy(5), 25.0, Double.NaN, Double.NaN),
            ),
        )
        self.assertAlmostEqual(6.25, interpolated.getOffset(), delta=1.0e-15)
        self.assertAlmostEqual(5.00, interpolated.getRate(), delta=1.0e-15)
        self.assertAlmostEqual(2.00, interpolated.getAcceleration(), delta=1.0e-15)

    def test_no_acceleration(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        interpolator = ClockOffsetHermiteInterpolator(4)
        interpolated = interpolator.interpolate(
            t0.shiftedBy(2.5),
            Arrays.asList(
                ClockOffset(t0.shiftedBy(0), 0.0, 0.0, Double.NaN),
                ClockOffset(t0.shiftedBy(1), 1.0, 2.0, Double.NaN),
                ClockOffset(t0.shiftedBy(2), 4.0, 4.0, Double.NaN),
                ClockOffset(t0.shiftedBy(3), 9.0, 6.0, Double.NaN),
                ClockOffset(t0.shiftedBy(4), 16.0, 8.0, Double.NaN),
                ClockOffset(t0.shiftedBy(5), 25.0, 10.0, Double.NaN),
            ),
        )
        self.assertAlmostEqual(6.25, interpolated.getOffset(), delta=1.0e-15)
        self.assertAlmostEqual(5.00, interpolated.getRate(), delta=1.0e-15)
        self.assertAlmostEqual(2.00, interpolated.getAcceleration(), delta=1.0e-15)

    def test_complete(self):
        t0 = AbsoluteDate.GALILEO_EPOCH
        interpolator = ClockOffsetHermiteInterpolator(4)
        interpolated = interpolator.interpolate(
            t0.shiftedBy(2.5),
            Arrays.asList(
                ClockOffset(t0.shiftedBy(0), 0.0, 0.0, 2.0),
                ClockOffset(t0.shiftedBy(1), 1.0, 2.0, 2.0),
                ClockOffset(t0.shiftedBy(2), 4.0, 4.0, 2.0),
                ClockOffset(t0.shiftedBy(3), 9.0, 6.0, 2.0),
                ClockOffset(t0.shiftedBy(4), 16.0, 8.0, 2.0),
                ClockOffset(t0.shiftedBy(5), 25.0, 10.0, 2.0),
            ),
        )
        self.assertAlmostEqual(6.25, interpolated.getOffset(), delta=1.0e-15)
        self.assertAlmostEqual(5.00, interpolated.getRate(), delta=1.0e-15)
        self.assertAlmostEqual(2.00, interpolated.getAcceleration(), delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
