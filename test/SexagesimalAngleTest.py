# Python version translated from Java by Claude
# Original: org.orekit.bodies.SexagesimalAngleTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.bodies import SexagesimalAngle  # noqa: E402


class SexagesimalAngleTest(unittest.TestCase):

    def test_zero_dms(self):
        self.assertAlmostEqual(0.0, SexagesimalAngle(1, 0, 0, 0.0).getAngle(), delta=1.0e-15)

    def test_zero_radians(self):
        angle = SexagesimalAngle(0.0)
        self.assertEqual(1,   angle.getSign())
        self.assertEqual(0,   angle.getDegree())
        self.assertEqual(0,   angle.getArcMinute())
        self.assertAlmostEqual(0.0, angle.getArcSecond(), delta=1.0e-15)

    def test_positive_right_angle_dms(self):
        self.assertAlmostEqual(math.pi / 2, SexagesimalAngle(1, 90, 0, 0.0).getAngle(), delta=1.0e-15)

    def test_positive_right_angle_radians(self):
        angle = SexagesimalAngle(math.pi / 2)
        self.assertEqual( 1,   angle.getSign())
        self.assertEqual(90,   angle.getDegree())
        self.assertEqual( 0,   angle.getArcMinute())
        self.assertAlmostEqual(0.0, angle.getArcSecond(), delta=1.0e-15)

    def test_negative_right_angle_dms(self):
        self.assertAlmostEqual(-math.pi / 2, SexagesimalAngle(-1, 90, 0, 0.0).getAngle(), delta=1.0e-15)

    def test_negative_right_angle_radians(self):
        angle = SexagesimalAngle(-math.pi / 2)
        self.assertEqual(-1,   angle.getSign())
        self.assertEqual(90,   angle.getDegree())
        self.assertEqual( 0,   angle.getArcMinute())
        self.assertAlmostEqual(0.0, angle.getArcSecond(), delta=1.0e-15)

    def test_iter(self):
        expected = [
            "00W 10' 15.0\"", "00W 09' 45.0\"", "00W 09' 15.0\"", "00W 08' 45.0\"", "00W 08' 15.0\"", "00W 07' 45.0\"",
            "00W 07' 15.0\"", "00W 06' 45.0\"", "00W 06' 15.0\"", "00W 05' 45.0\"", "00W 05' 15.0\"", "00W 04' 45.0\"",
            "00W 04' 15.0\"", "00W 03' 45.0\"", "00W 03' 15.0\"", "00W 02' 45.0\"", "00W 02' 15.0\"", "00W 01' 45.0\"",
            "00W 01' 15.0\"", "00W 00' 45.0\"", "00W 00' 15.0\"", "00E 00' 15.0\"", "00E 00' 45.0\"", "00E 01' 15.0\"",
            "00E 01' 45.0\"", "00E 02' 15.0\"", "00E 02' 45.0\"", "00E 03' 15.0\"", "00E 03' 45.0\"", "00E 04' 15.0\"",
            "00E 04' 45.0\"", "00E 05' 15.0\"", "00E 05' 45.0\"", "00E 06' 15.0\"", "00E 06' 45.0\"", "00E 07' 15.0\"",
            "00E 07' 45.0\"", "00E 08' 15.0\"", "00E 08' 45.0\"", "00E 09' 15.0\"", "00E 09' 45.0\"", "00E 10' 15.0\"",
        ]

        for i, exp in enumerate(expected):
            angle = SexagesimalAngle(math.radians(30.0 / 3600.0) * (i - 20.5))
            direction = 'W' if angle.getSign() < 0 else 'E'
            formatted = "%02d%c %02d' %04.1f\"" % (
                angle.getDegree(), direction, angle.getArcMinute(), angle.getArcSecond()
            )
            self.assertEqual(exp, formatted)


if __name__ == '__main__':
    unittest.main()
