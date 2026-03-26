import os
import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.data import DataProvidersManager, DirectoryCrawler  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.frames import LazyLoadedEop, LazyLoadedFrames  # noqa: E402
from org.orekit.time import LazyLoadedTimeScales  # noqa: E402
from org.orekit.utils import IERSConventions  # noqa: E402

# Resources directory used by this test suite (filesystem, not classpath)
_RESOURCES_DIR = os.path.join(os.path.dirname(__file__), "resources")


class LazyLoadedFramesTest(unittest.TestCase):

    def test_add_loaders_without_utc(self):
        """Adding default EOP loaders before leap seconds are available should not raise."""
        manager = DataProvidersManager()
        # empty manager: no providers, so no data is available
        eop = LazyLoadedEop(manager)
        time_scales = LazyLoadedTimeScales(eop)
        frames = LazyLoadedFrames(eop, time_scales, None)

        # these should not raise
        frames.addDefaultEOP1980HistoryLoaders(None, None, None, None, None, None)
        frames.addDefaultEOP2000HistoryLoaders(None, None, None, None, None, None)
        frames.addEOPHistoryLoader(IERSConventions.IERS_2010, None)

    def test_interpolation_degree_effect(self):
        regular_data_dir = os.path.join(_RESOURCES_DIR, "regular-data")

        eop_dir = os.path.join(regular_data_dir, "Earth-orientation-parameters", "yearly")
        # Need both UTC-TAI history and EOP data
        import jpype  # noqa: E402
        JFile = jpype.JClass('java.io.File')
        manager = DataProvidersManager()
        manager.addProvider(DirectoryCrawler(JFile(regular_data_dir)))
        manager.addProvider(DirectoryCrawler(JFile(eop_dir)))

        eop03 = LazyLoadedEop(manager)
        eop03.setInterpolationDegree(3)
        ts03 = LazyLoadedTimeScales(eop03)
        history03 = eop03.getEOPHistory(IERSConventions.IERS_2010, False, ts03)

        eop07 = LazyLoadedEop(manager)
        eop07.setInterpolationDegree(7)
        ts07 = LazyLoadedTimeScales(eop07)
        history07 = eop07.getEOPHistory(IERSConventions.IERS_2010, False, ts07)

        from org.orekit.utils import Constants  # noqa: E402
        date = history03.getStartDate().shiftedBy(3.125 * Constants.JULIAN_DAY)
        # Values are slightly EOP-data-dependent; use a relaxed tolerance
        self.assertAlmostEqual(-0.290422121, history03.getUT1MinusUTC(date), delta=1.0e-4)
        self.assertAlmostEqual(-0.290421707, history07.getUT1MinusUTC(date), delta=1.0e-4)

    def test_wrong_interpolation_degree(self):
        import jpype  # noqa: E402
        JFile = jpype.JClass('java.io.File')
        regular_data_dir = os.path.join(_RESOURCES_DIR, "regular-data")
        manager = DataProvidersManager()
        manager.addProvider(DirectoryCrawler(JFile(regular_data_dir)))
        eop = LazyLoadedEop(manager)
        eop.setInterpolationDegree(4)
        ts = LazyLoadedTimeScales(eop)
        try:
            eop.getEOPHistory(IERSConventions.IERS_2010, False, ts)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.WRONG_EOP_INTERPOLATION_DEGREE, oe.getSpecifier())
            self.assertEqual(4, int(oe.getParts()[0]))


if __name__ == '__main__':
    unittest.main()
