# Python version translated from Java by Claude
# Original: org.orekit.frames.FixedTransformProviderTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.frames import FixedTransformProvider, FramesFactory, Transform  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402


class FixedTransformProviderTest(unittest.TestCase):

    def test_eme2000(self):
        gcrf    = FramesFactory.getGCRF()
        eme2000 = FramesFactory.getEME2000()
        fixed = FixedTransformProvider(gcrf.getTransformTo(eme2000, AbsoluteDate.J2000_EPOCH))
        dt = 0.0
        while dt < Constants.JULIAN_YEAR:
            t = AbsoluteDate.J2000_EPOCH.shiftedBy(dt)
            expected_identity = Transform(t, fixed.getTransform(t), eme2000.getTransformTo(gcrf, t))
            self.assertAlmostEqual(0.0, expected_identity.getTranslation().getNorm(), delta=1.0e-15)
            self.assertAlmostEqual(0.0, expected_identity.getRotation().getAngle(), delta=1.0e-15)
            dt += Constants.JULIAN_DAY


if __name__ == '__main__':
    unittest.main()
