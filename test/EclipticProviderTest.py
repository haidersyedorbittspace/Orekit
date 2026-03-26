"""
Translated from Java EclipticProviderTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402


class EclipticProviderTest(unittest.TestCase):

    def testAgreementWith406Ephemerides(self):
        utc = TimeScalesFactory.getUTC()
        self._check_alignment(AbsoluteDate(1969, 5, 27, utc), AbsoluteDate(1969, 9, 20, utc))
        self._check_alignment(AbsoluteDate(1969, 12, 5, utc), AbsoluteDate(1970, 4, 1, utc))
        self._check_alignment(AbsoluteDate(1970, 6, 15, utc), AbsoluteDate(1970, 8, 1, utc))
        self._check_alignment(AbsoluteDate(2002, 12, 16, utc), AbsoluteDate(2004, 2, 3, utc))
        self._check_alignment(AbsoluteDate(1999, 11, 22, utc), AbsoluteDate(2000, 5, 21, utc))

    def _check_alignment(self, start, end):
        sun = CelestialBodyFactory.getSun()
        emb = CelestialBodyFactory.getEarthMoonBarycenter()
        heliocentric = sun.getInertiallyOrientedFrame()
        ecliptic = FramesFactory.getEcliptic(IERSConventions.IERS_2010)

        precise_tol = 0.50 * Constants.ARC_SECONDS_TO_RADIANS
        date = start
        while date.compareTo(end) < 0:
            helio_to_ecliptic = heliocentric.getTransformTo(ecliptic, date)
            momentum = emb.getPVCoordinates(date, heliocentric).getMomentum()
            actual = helio_to_ecliptic.transformVector(momentum)
            angle = Vector3D.angle(Vector3D.PLUS_K, actual)
            self.assertAlmostEqual(0, angle, delta=precise_tol)
            date = date.shiftedBy(Constants.JULIAN_YEAR / 12.0)

    def testGetName(self):
        self.assertEqual("Ecliptic/1996",
                         FramesFactory.getEcliptic(IERSConventions.IERS_1996).getName())
        self.assertEqual("Ecliptic/2003",
                         FramesFactory.getEcliptic(IERSConventions.IERS_2003).getName())
        self.assertEqual("Ecliptic/2010",
                         FramesFactory.getEcliptic(IERSConventions.IERS_2010).getName())

    def testGetParent(self):
        frame = FramesFactory.getEcliptic(IERSConventions.IERS_2003)
        provider = frame.getParent().getTransformProvider()
        self.assertIn('MODProvider', provider.getClass().getName())


if __name__ == '__main__':
    unittest.main()
