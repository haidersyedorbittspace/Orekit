# Python version translated from Java by Claude
# Original: org.orekit.utils.TimeStampedGeodeticPointTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.bodies import GeodeticPoint, TimeStampedGeodeticPoint  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402


class TimeStampedGeodeticPointTest(unittest.TestCase):

    def test_equals(self):
        date = AbsoluteDate.J2000_EPOCH
        geo = TimeStampedGeodeticPoint(date, 1.0, 2.0, 3.0)
        self.assertEqual(geo, TimeStampedGeodeticPoint(geo.getDate(), geo.getLatitude(), geo.getLongitude(), geo.getAltitude()))
        self.assertNotEqual(geo, date)
        self.assertNotEqual(geo, TimeStampedGeodeticPoint(geo.getDate().shiftedBy(1.0), geo.getLatitude(), geo.getLongitude(), geo.getAltitude()))

    def test_full_constructor(self):
        date = AbsoluteDate.J2000_EPOCH
        geo = TimeStampedGeodeticPoint(date, 1.0, 2.0, 3.0)
        self.assertEqual(date, geo.getDate())
        self.assertEqual(1.0, geo.getLatitude())
        self.assertEqual(2.0, geo.getLongitude())
        self.assertEqual(3.0, geo.getAltitude())

    def test_geodetic_point_constructor(self):
        date = AbsoluteDate.J2000_EPOCH
        gp = GeodeticPoint(1.0, 2.0, 3.0)
        timed = TimeStampedGeodeticPoint(date, gp)
        self.assertEqual(date, timed.getDate())
        self.assertEqual(gp.getLatitude(),  timed.getLatitude())
        self.assertEqual(gp.getLongitude(), timed.getLongitude())
        self.assertEqual(gp.getAltitude(),  timed.getAltitude())

    def test_shifted_by(self):
        date = AbsoluteDate.J2000_EPOCH
        gp = GeodeticPoint(1.0, 2.0, 3.0)
        timed = TimeStampedGeodeticPoint(date, gp)
        dt = 3600.0
        shifted = timed.shiftedBy(dt)
        self.assertEqual(date.shiftedBy(dt), shifted.getDate())
        self.assertEqual(gp.getLatitude(),  shifted.getLatitude())
        self.assertEqual(gp.getLongitude(), shifted.getLongitude())
        self.assertEqual(gp.getAltitude(),  shifted.getAltitude())

    def test_to_string(self):
        date = AbsoluteDate.J2000_EPOCH
        geo = TimeStampedGeodeticPoint(date, 1.0, 2.0, 3.0)
        self.assertEqual("{date: 2000-01-01T11:58:55.816Z, lat: 57.29577951308232 deg, lon: 114.59155902616465 deg, alt: 3.0}",
                         geo.toString())


if __name__ == '__main__':
    unittest.main()
