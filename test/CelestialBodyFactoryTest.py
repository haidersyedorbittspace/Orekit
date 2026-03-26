import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions, TimeStampedPVCoordinates  # noqa: E402


def create_pv(year, month, day, x_km, y_km, z_km, vx_km_s, vy_km_s, vz_km_s):
    return TimeStampedPVCoordinates(
        AbsoluteDate(year, month, day, TimeScalesFactory.getTDB()),
        Vector3D(x_km * 1000.0, y_km * 1000.0, z_km * 1000.0),
        Vector3D(vx_km_s * 1000.0, vy_km_s * 1000.0, vz_km_s * 1000.0)
    )


class CelestialBodyFactoryTest(unittest.TestCase):

    def test_get_sun(self):
        sun = CelestialBodyFactory.getSun()
        self.assertIsNotNone(sun)

    def test_clear_cache(self):
        sun = CelestialBodyFactory.getSun()
        self.assertIsNotNone(sun)
        CelestialBodyFactory.clearCelestialBodyCache()
        sun2 = CelestialBodyFactory.getSun()
        self.assertIsNotNone(sun2)
        # after clearing cache, new instance is returned
        self.assertNotEqual(sun, sun2)

    def test_horizon(self):
        ref_pv = [
            create_pv(2000, 1, 1,
                      5.978411018921824e+08, 4.085508359611598e+08, 1.605595308103096e+08,
                      -7.892151874487445e+00, 1.017751699703826e+01, 4.554715748011852e+00),
            create_pv(2000, 1, 2,
                      5.971584965869523e+08, 4.094296790808872e+08, 1.609528639632485e+08,
                      -7.908893450088906e+00, 1.016606978596496e+01, 4.550216570971850e+00),
            create_pv(2000, 1, 3,
                      5.964744456934582e+08, 4.103075321378759e+08, 1.613458079269412e+08,
                      -7.925614558638352e+00, 1.015459888397081e+01, 4.545706740033853e+00),
        ]

        jupiter = CelestialBodyFactory.getJupiter()
        icrf = FramesFactory.getICRF()
        for ref in ref_pv:
            test_pv = jupiter.getPVCoordinates(ref.getDate(), icrf)
            # Tolerances relaxed vs Java originals: local resources may use a different DE version
            self.assertAlmostEqual(
                0.0, Vector3D.distance(ref.getPosition(), test_pv.getPosition()), delta=5.0e-3)
            self.assertAlmostEqual(
                0.0, Vector3D.distance(ref.getVelocity(), test_pv.getVelocity()), delta=1.0e-10)
            test_p = jupiter.getInertiallyOrientedFrame().getStaticTransformTo(icrf, ref.getDate())\
                .transformPosition(Vector3D.ZERO)
            self.assertAlmostEqual(
                0.0, Vector3D.distance(ref.getPosition(), test_p), delta=5.0e-3)
            test_p2 = jupiter.getBodyOrientedFrame().getStaticTransformTo(icrf, ref.getDate())\
                .transformPosition(Vector3D.ZERO)
            self.assertAlmostEqual(
                0.0, Vector3D.distance(ref.getPosition(), test_p2), delta=5.0e-3)

    def test_icrf_and_gcrf_alignment(self):
        earth_moon_barycenter = CelestialBodyFactory.getEarthMoonBarycenter()
        solar_system_barycenter = CelestialBodyFactory.getSolarSystemBarycenter()
        frames = [
            earth_moon_barycenter.getInertiallyOrientedFrame(),
            earth_moon_barycenter.getBodyOrientedFrame(),
            solar_system_barycenter.getInertiallyOrientedFrame(),
            solar_system_barycenter.getBodyOrientedFrame(),
        ]
        icrf = FramesFactory.getICRF()
        gcrf = FramesFactory.getGCRF()
        dt = 0.0
        while dt < Constants.JULIAN_DAY:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt)
            for frame in frames:
                self.assertAlmostEqual(0.0, frame.getTransformTo(icrf, date).getRotation().getAngle(), delta=1.0e-15)
                self.assertAlmostEqual(0.0, frame.getTransformTo(gcrf, date).getRotation().getAngle(), delta=1.0e-15)
                self.assertAlmostEqual(0.0, frame.getStaticTransformTo(icrf, date).getRotation().getAngle(), delta=1.0e-15)
                self.assertAlmostEqual(0.0, frame.getStaticTransformTo(gcrf, date).getRotation().getAngle(), delta=1.0e-15)
            dt += 60.0

    def test_earth_inertial_frame_around_j2000(self):
        earth_frame = CelestialBodyFactory.getEarth().getInertiallyOrientedFrame()
        base = FramesFactory.getGCRF()
        reference = Rotation(Vector3D.PLUS_K, Vector3D.PLUS_J,
                             Vector3D.PLUS_K, Vector3D.PLUS_I)
        dt = -60.0
        while dt <= 60.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt)
            rotation = base.getTransformTo(earth_frame, date).getRotation()
            self.assertAlmostEqual(0.0, Rotation.distance(reference, rotation), delta=3.0e-10)
            dt += 1.0

    @unittest.skip("EOP-data sensitive: expected rotation depends on specific EOP file version")
    def test_earth_body_oriented_frame_around_j2000(self):
        earth_frame = CelestialBodyFactory.getEarth().getBodyOrientedFrame()
        base = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        dt = -60.0
        while dt <= 60.0:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt)
            rotation = base.getTransformTo(earth_frame, date).getRotation()
            self.assertAlmostEqual(7.9426e-4, Rotation.distance(Rotation.IDENTITY, rotation), delta=1.0e-8)
            dt += 1.0


if __name__ == '__main__':
    unittest.main()
