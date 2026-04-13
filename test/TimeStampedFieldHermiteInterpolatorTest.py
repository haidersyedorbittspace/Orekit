"""Python translation of org.orekit.time.TimeStampedFieldHermiteInterpolatorTest by Codex."""

from concurrent.futures import ThreadPoolExecutor
import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.time import (  # noqa: E402
    AbstractTimeInterpolator,
    FieldAbsoluteDate,
    TimeStampedField,
    TimeStampedFieldHermiteInterpolator,
)


class TimeStampedFieldHermiteInterpolatorTest(unittest.TestCase):

    def test_default_constructor(self):
        interpolator = TimeStampedFieldHermiteInterpolator()
        self.assertEqual(AbstractTimeInterpolator.DEFAULT_INTERPOLATION_POINTS,
                         interpolator.getNbInterpolationPoints())
        self.assertEqual(AbstractTimeInterpolator.DEFAULT_EXTRAPOLATION_THRESHOLD_SEC,
                         interpolator.getExtrapolationThreshold())

    def test_issue_1164(self):
        for _ in range(10):
            field = Binary64Field.getInstance()
            interpolator = TimeStampedFieldHermiteInterpolator()
            sample_size = 100
            initial_date = FieldAbsoluteDate(field)
            sample = []
            dates = []
            for i in range(sample_size + 1):
                sample.append(TimeStampedField(Binary64(i * i), initial_date.shiftedBy(i * 60)))
                dates.append(initial_date.shiftedBy(i * 60))

            def task(date):
                return int(interpolator.interpolate(date, sample).getValue().getReal())

            with ThreadPoolExecutor(max_workers=sample_size) as executor:
                values = list(executor.map(task, dates))

            expected_sum = sample_size * (sample_size + 1) * (2 * sample_size + 1) // 6
            self.assertEqual(expected_sum, sum(values))


if __name__ == '__main__':
    unittest.main()
