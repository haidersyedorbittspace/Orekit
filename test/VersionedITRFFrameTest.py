# Python version translated from Java by Claude
# Original: org.orekit.frames.VersionedITRFFrameTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory, ITRFVersion  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402


class VersionedITRFFrameTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Java original: @BeforeEach Utils.setDataRoot("itrf-jump")
        setup_orekit_data(["resources/itrf-jump"], from_pip_library=False)

    @classmethod
    def tearDownClass(cls):
        setup_orekit_curdir("resources")

    def _do_test_bulletin_a_2018_jump(self, date, expected_dist_2008,
                                      expected_dist_2014, tolerance):
        eme2000         = FramesFactory.getEME2000()
        unspecified     = FramesFactory.getITRF(IERSConventions.IERS_2010, False)
        itrf2008        = FramesFactory.getITRF(ITRFVersion.ITRF_2008, IERSConventions.IERS_2010, False)
        itrf2014        = FramesFactory.getITRF(ITRFVersion.ITRF_2014, IERSConventions.IERS_2010, False)

        self.assertEqual(ITRFVersion.ITRF_2008, itrf2008.getITRFVersion())
        self.assertEqual(ITRFVersion.ITRF_2014, itrf2014.getITRFVersion())

        la_paz = GeodeticPoint(math.radians(-16.50), math.radians(-68.15), 3640.0)
        earth  = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                  Constants.WGS84_EARTH_FLATTENING,
                                  unspecified)
        p = earth.transform(la_paz)

        p_unspec = unspecified.getTransformTo(eme2000, date).transformPosition(p)
        p_2008   = itrf2008.getTransformTo(eme2000, date).transformPosition(p)
        p_2014   = itrf2014.getTransformTo(eme2000, date).transformPosition(p)
        self.assertAlmostEqual(expected_dist_2008, Vector3D.distance(p_unspec, p_2008), delta=tolerance)
        self.assertAlmostEqual(expected_dist_2014, Vector3D.distance(p_unspec, p_2014), delta=tolerance)

        # non-interpolating transform
        p_unspec_ni = FramesFactory.getNonInterpolatingTransform(unspecified, eme2000, date).transformPosition(p)
        p_2008_ni   = FramesFactory.getNonInterpolatingTransform(itrf2008, eme2000, date).transformPosition(p)
        p_2014_ni   = FramesFactory.getNonInterpolatingTransform(itrf2014, eme2000, date).transformPosition(p)
        self.assertAlmostEqual(expected_dist_2008, Vector3D.distance(p_unspec_ni, p_2008_ni), delta=tolerance)
        self.assertAlmostEqual(expected_dist_2014, Vector3D.distance(p_unspec_ni, p_2014_ni), delta=tolerance)

    def test_bulletin_a_before_2018_jump(self):
        utc  = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2018, 3, 20, 12, 34, 56.7, utc)
        self._do_test_bulletin_a_2018_jump(date, 0.0, 2.943e-3, 1.0e-6)

    def test_bulletin_a_after_2018_jump(self):
        utc  = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2018, 3, 26, 12, 34, 56.7, utc)
        self._do_test_bulletin_a_2018_jump(date, 2.942e-3, 0.0, 1.0e-6)


if __name__ == '__main__':
    unittest.main()
