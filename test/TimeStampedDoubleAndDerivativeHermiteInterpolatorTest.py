"""Python translation of org.orekit.time.TimeStampedDoubleAndDerivativeHermiteInterpolatorTest by Codex."""

from concurrent.futures import ThreadPoolExecutor
import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.time import (  # noqa: E402
    AbsoluteDate,
    AbstractTimeInterpolator,
    TimeStampedDoubleAndDerivative,
    TimeStampedDoubleAndDerivativeHermiteInterpolator,
)


class TimeStampedDoubleAndDerivativeHermiteInterpolatorTest(unittest.TestCase):

    def test_default_constructor(self):
        interpolator = TimeStampedDoubleAndDerivativeHermiteInterpolator()
        self.assertEqual(AbstractTimeInterpolator.DEFAULT_INTERPOLATION_POINTS,
                         interpolator.getNbInterpolationPoints())
        self.assertEqual(AbstractTimeInterpolator.DEFAULT_EXTRAPOLATION_THRESHOLD_SEC,
                         interpolator.getExtrapolationThreshold())

    def test_issue_1164(self):
        for _ in range(10):
            interpolator = TimeStampedDoubleAndDerivativeHermiteInterpolator()
            sample_size = 100
            initial_date = AbsoluteDate()
            sample = []
            dates = []
            for i in range(1, sample_size + 1):
                sample.append(TimeStampedDoubleAndDerivative(initial_date.shiftedBy(i * 60), i * i, i / 30.0))
                dates.append(initial_date.shiftedBy(i * 60))

            def task(date):
                interpolated = interpolator.interpolate(date, sample)
                return interpolated.getValue(), interpolated.getDerivative()

            with ThreadPoolExecutor(max_workers=sample_size) as executor:
                values = list(executor.map(task, dates))

            expected_sum0 = sample_size * (sample_size + 1) * (2 * sample_size + 1) / 6.0
            expected_sum1 = sample_size * (sample_size + 1) / 60.0
            self.assertAlmostEqual(expected_sum0, sum(v for v, _ in values), delta=1.0e-12)
            self.assertAlmostEqual(expected_sum1, sum(d for _, d in values), delta=1.0e-12)


if __name__ == '__main__':
    unittest.main()
