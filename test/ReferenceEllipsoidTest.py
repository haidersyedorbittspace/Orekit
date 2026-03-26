import math
import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.forces.gravity.potential import GravityFieldFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.models.earth import ReferenceEllipsoid  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402


def _wgs84():
    """Return a WGS84 ReferenceEllipsoid."""
    a = 6378137.00
    f = 1.0 / 298.257223563
    gm = 3.986004418e14
    spin = 7292115e-11
    return ReferenceEllipsoid(a, f, FramesFactory.getGCRF(), gm, spin)


class ReferenceEllipsoidTest(unittest.TestCase):

    def test_reference_ellipsoid(self):
        a, f, gm, omega = 1.0, 0.5, 2.0, 3.0
        ellipsoid = ReferenceEllipsoid(a, f, FramesFactory.getGCRF(), gm, omega)
        self.assertEqual(a, ellipsoid.getEquatorialRadius())
        self.assertEqual(f, ellipsoid.getFlattening())
        self.assertEqual(gm, ellipsoid.getGM())
        self.assertEqual(omega, ellipsoid.getSpin())

    def test_get_normal_gravity(self):
        ellipsoid = _wgs84()
        lats_deg = [-90.0, -45.0, 0.0, 45.0, 90.0]
        expected = [
            9.833276738917813685281,
            9.8064684244573317502963,
            9.779777598918278489352,
            9.8064684244573317502963,
            9.833276738917813685281,
        ]
        for lat_deg, exp in zip(lats_deg, expected):
            with self.subTest(lat=lat_deg):
                # relativelyCloseTo(expected, 1 ULP): ULP of ~9.8 ≈ 1.8e-15; use 1e-13 tolerance
                self.assertAlmostEqual(exp, ellipsoid.getNormalGravity(lat_deg * math.pi / 180.0),
                                       delta=1e-13)

    def test_get_c2n0(self):
        ellipsoid = _wgs84()
        # J2 term from NIMA TR 8350.2
        expected_c20 = -0.484166774985e-3
        self.assertAlmostEqual(expected_c20, ellipsoid.getC2n0(1), delta=1.31e-9)

        # Higher-degree terms from DMA TR 8350.2 Table 3.8, 4 correct digits
        expecteds = [7.90304054e-7, -1.687251e-9, 3.461e-12]
        for i, exp in enumerate(expecteds):
            with self.subTest(n=i + 2):
                c2n = float(ellipsoid.getC2n0(2 + i))
                self.assertAlmostEqual(c2n, exp, delta=abs(2e-4 * exp))

    def test_get_c2n0_bad(self):
        with self.assertRaises(Exception):
            _wgs84().getC2n0(0)

    def test_get_polar_radius(self):
        self.assertAlmostEqual(6356752.314245179, _wgs84().getPolarRadius(), delta=1e-6)

    def test_get_wgs84(self):
        c20_factor = GravityFieldFactory.getUnnormalizationFactors(2, 0)[2][0]
        frame = FramesFactory.getGCRF()
        wgs84 = ReferenceEllipsoid.getWgs84(frame)
        self.assertAlmostEqual(Constants.WGS84_EARTH_C20 / c20_factor, wgs84.getC2n0(1), delta=3e-9)
        self.assertEqual(frame, wgs84.getBodyFrame())

    def test_get_grs80(self):
        c20_factor = GravityFieldFactory.getUnnormalizationFactors(2, 0)[2][0]
        frame = FramesFactory.getGCRF()
        grs80 = ReferenceEllipsoid.getGrs80(frame)
        self.assertAlmostEqual(Constants.GRS80_EARTH_C20 / c20_factor, grs80.getC2n0(1), delta=3e-9)
        self.assertEqual(frame, grs80.getBodyFrame())

    def test_get_iers96(self):
        c20_factor = GravityFieldFactory.getUnnormalizationFactors(2, 0)[2][0]
        frame = FramesFactory.getGCRF()
        iers96 = ReferenceEllipsoid.getIers96(frame)
        self.assertAlmostEqual(Constants.IERS96_EARTH_C20 / c20_factor, iers96.getC2n0(1), delta=3e-9)
        self.assertEqual(frame, iers96.getBodyFrame())

    def test_get_iers2003(self):
        c20_factor = GravityFieldFactory.getUnnormalizationFactors(2, 0)[2][0]
        frame = FramesFactory.getGCRF()
        iers2003 = ReferenceEllipsoid.getIers2003(frame)
        self.assertAlmostEqual(Constants.IERS2003_EARTH_C20 / c20_factor, iers2003.getC2n0(1), delta=3e-9)
        self.assertEqual(frame, iers2003.getBodyFrame())

    def test_get_iers2010(self):
        c20_factor = GravityFieldFactory.getUnnormalizationFactors(2, 0)[2][0]
        frame = FramesFactory.getGCRF()
        iers2010 = ReferenceEllipsoid.getIers2010(frame)
        self.assertAlmostEqual(Constants.IERS2010_EARTH_C20 / c20_factor, iers2010.getC2n0(1), delta=3e-9)
        self.assertEqual(frame, iers2010.getBodyFrame())

    def test_get_ellipsoid(self):
        ellipsoid = _wgs84()
        self.assertEqual(ellipsoid, ellipsoid.getEllipsoid())


if __name__ == '__main__':
    unittest.main()
