import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import AbsoluteDate, TimeInterval  # noqa: E402


class TimeIntervalTest(unittest.TestCase):

    def test_of(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(1.0)
        time_interval = TimeInterval.of(max_date, min_date)
        self.assertEqual(min_date, time_interval.getStartDate())
        self.assertEqual(max_date, time_interval.getEndDate())

    def test_contains_date(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(1.0)
        time_interval = TimeInterval.of(max_date, min_date)
        self.assertFalse(time_interval.contains(min_date.shiftedBy(-1.0)))
        self.assertTrue(time_interval.contains(min_date))
        self.assertTrue(time_interval.contains(min_date.shiftedBy(time_interval.duration() / 2)))
        self.assertTrue(time_interval.contains(max_date))
        self.assertFalse(time_interval.contains(max_date.shiftedBy(2.0)))

    def test_contains_interval(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(1.0)
        time_interval = TimeInterval.of(max_date, min_date)
        all_times = TimeInterval.of(AbsoluteDate.PAST_INFINITY, AbsoluteDate.FUTURE_INFINITY)

        self.assertFalse(time_interval.contains(TimeInterval.of(max_date.shiftedBy(1.0), max_date.shiftedBy(10.0))))
        self.assertFalse(time_interval.contains(all_times))
        self.assertFalse(time_interval.contains(TimeInterval.of(AbsoluteDate.PAST_INFINITY, max_date)))
        self.assertFalse(time_interval.contains(TimeInterval.of(min_date, AbsoluteDate.FUTURE_INFINITY)))
        self.assertTrue(TimeInterval.of(AbsoluteDate.PAST_INFINITY, max_date).contains(time_interval))
        self.assertTrue(TimeInterval.of(min_date, AbsoluteDate.FUTURE_INFINITY).contains(time_interval))
        self.assertTrue(all_times.contains(time_interval))
        self.assertTrue(time_interval.contains(TimeInterval.of(min_date, min_date)))
        self.assertTrue(time_interval.contains(TimeInterval.of(max_date, max_date)))
        self.assertTrue(time_interval.contains(time_interval))
        self.assertTrue(time_interval.contains(TimeInterval.of(min_date.shiftedBy(0.5), max_date.shiftedBy(-0.1))))

    def test_intersects(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        max_date = min_date.shiftedBy(1.0)
        time_interval = TimeInterval.of(max_date, min_date)
        all_times = TimeInterval.of(AbsoluteDate.PAST_INFINITY, AbsoluteDate.FUTURE_INFINITY)

        self.assertFalse(time_interval.intersects(TimeInterval.of(min_date.shiftedBy(-10.0), min_date.shiftedBy(-1.0))))
        self.assertFalse(time_interval.intersects(TimeInterval.of(max_date.shiftedBy(1.0), max_date.shiftedBy(10.0))))
        self.assertTrue(time_interval.intersects(all_times))
        self.assertTrue(all_times.intersects(time_interval))
        self.assertTrue(time_interval.intersects(time_interval))
        self.assertTrue(time_interval.intersects(TimeInterval.of(min_date, min_date)))
        self.assertTrue(time_interval.intersects(TimeInterval.of(max_date, max_date)))
        self.assertTrue(time_interval.intersects(TimeInterval.of(min_date.shiftedBy(0.1), max_date.shiftedBy(-0.5))))

    def test_duration(self):
        min_date = AbsoluteDate.ARBITRARY_EPOCH
        expected_duration = 42.0
        max_date = min_date.shiftedBy(expected_duration)
        time_interval = TimeInterval.of(min_date, max_date)
        actual_duration = time_interval.duration()
        self.assertEqual(expected_duration, actual_duration)


if __name__ == '__main__':
    unittest.main()
