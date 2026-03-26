"""
Translated from Java EventDetectionSettingsTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.propagation.events import EventDetectionSettings, FieldEventDetectionSettings  # noqa: E402
from org.orekit.propagation.events.intervals import AdaptableInterval  # noqa: E402


class EventDetectionSettingsTest(unittest.TestCase):

    def testGetDefaultEventDetectionSettings(self):
        default_settings = EventDetectionSettings.getDefaultEventDetectionSettings()
        self.assertEqual(FieldEventDetectionSettings.DEFAULT_MAX_ITER,
                         default_settings.getMaxIterationCount())
        self.assertAlmostEqual(FieldEventDetectionSettings.DEFAULT_THRESHOLD,
                               default_settings.getThreshold(), delta=0.0)
        # DEFAULT_MAX_CHECK is a constant interval — pass None as state
        self.assertAlmostEqual(FieldEventDetectionSettings.DEFAULT_MAX_CHECK,
                               default_settings.getMaxCheckInterval().currentInterval(None, True),
                               delta=0.0)

    def testWithThreshold(self):
        default_settings = EventDetectionSettings.getDefaultEventDetectionSettings()
        expected_threshold = 123.0
        detection_settings = default_settings.withThreshold(expected_threshold)
        self.assertAlmostEqual(expected_threshold, detection_settings.getThreshold(), delta=0.0)

    def testWithMaxIter(self):
        default_settings = EventDetectionSettings.getDefaultEventDetectionSettings()
        expected_count = 123
        detection_settings = default_settings.withMaxIter(expected_count)
        self.assertEqual(expected_count, detection_settings.getMaxIterationCount())

    def testWithMaxCheckInterval(self):
        default_settings = EventDetectionSettings.getDefaultEventDetectionSettings()
        # Use a concrete AdaptableInterval with a known value
        expected_value = 42.0
        expected_interval = AdaptableInterval.of(expected_value)
        detection_settings = default_settings.withMaxCheckInterval(expected_interval)
        self.assertAlmostEqual(expected_value,
                               detection_settings.getMaxCheckInterval().currentInterval(None, True),
                               delta=0.0)


if __name__ == '__main__':
    unittest.main()
