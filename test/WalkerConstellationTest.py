# Python version translated from Java by Claude
# Original: org.orekit.orbits.WalkerConstellationTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources")

from org.hipparchus.util import MathUtils  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import (CircularOrbit, PositionAngleType,  # noqa: E402
                                WalkerConstellation, WalkerConstellationSlot)
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402


class WalkerConstellationTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        setup_orekit_data(["resources/regular-data"], from_pip_library=False)

    @classmethod
    def tearDownClass(cls):
        setup_orekit_curdir("resources")

    def test_container(self):
        w = WalkerConstellation(60, 15, 1)
        self.assertEqual(60, w.getT())
        self.assertEqual(15, w.getP())
        self.assertEqual(1,  w.getF())
        self.assertEqual(WalkerConstellation.Pattern.DELTA, w.getPattern())

    def test_inconsistent_planes(self):
        try:
            WalkerConstellation(60, 14, 1)
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.WALKER_INCONSISTENT_PLANES, e.getSpecifier())
            self.assertEqual(14, int(e.getParts()[0]))
            self.assertEqual(60, int(e.getParts()[1]))

    def test_delta_regular_phasing(self):
        reference = CircularOrbit(29600000.0, 1.0e-3, 1.2e-4,
                                  math.radians(56.0), math.radians(0.0),
                                  math.radians(0.0), PositionAngleType.MEAN,
                                  FramesFactory.getEME2000(),
                                  AbsoluteDate.J2000_EPOCH,
                                  Constants.EIGEN5C_EARTH_MU)
        w = WalkerConstellation(24, 3, 1)
        all_slots = w.buildRegularSlots(reference)
        self.assertEqual(3, all_slots.size())
        for i in range(3):
            plane = all_slots.get(i)
            self.assertEqual(8, plane.size())
            for j in range(8):
                s = plane.get(j)
                self.assertEqual(w, s.getConstellation())
                self.assertEqual(i, s.getPlane())
                self.assertAlmostEqual(j, s.getSatellite(), delta=1.0e-15)
                c = s.getOrbit()
                self.assertAlmostEqual(reference.getA(),          c.getA(),          delta=4.0e-8)
                self.assertAlmostEqual(reference.getCircularEx(), c.getCircularEx(), delta=1.0e-15)
                self.assertAlmostEqual(reference.getCircularEy(), c.getCircularEy(), delta=1.0e-15)
                self.assertAlmostEqual(math.degrees(reference.getI()),
                                       math.degrees(c.getI()),
                                       delta=1.0e-14)
                self.assertAlmostEqual(i * 120.0,
                                       math.degrees(MathUtils.normalizeAngle(
                                           c.getRightAscensionOfAscendingNode(), math.pi)),
                                       delta=9.0e-14)
                self.assertAlmostEqual(i * 15.0 + j * 45.0,
                                       math.degrees(MathUtils.normalizeAngle(c.getAlphaM(), math.pi)),
                                       delta=6.0e-14)

    def test_delta_in_orbit_spares(self):
        reference = CircularOrbit(29600000.0, 1.0e-3, 1.2e-4,
                                  math.radians(56.0), math.radians(0.0),
                                  math.radians(0.0), PositionAngleType.MEAN,
                                  FramesFactory.getEME2000(),
                                  AbsoluteDate.J2000_EPOCH,
                                  Constants.EIGEN5C_EARTH_MU)
        w = WalkerConstellation(24, 3, 1)
        regular = w.buildRegularSlots(reference)
        self.assertEqual(3, regular.size())
        slot00 = regular.get(0).get(0)

        spare0 = w.buildSlot(slot00, 0, 4.5)
        self.assertEqual(0,   spare0.getPlane())
        self.assertAlmostEqual(4.5, spare0.getSatellite(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getA(),          spare0.getOrbit().getA(),          delta=4.0e-8)
        self.assertAlmostEqual(reference.getCircularEx(), spare0.getOrbit().getCircularEx(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getCircularEy(), spare0.getOrbit().getCircularEy(), delta=1.0e-15)
        self.assertAlmostEqual(math.degrees(reference.getI()),
                               math.degrees(spare0.getOrbit().getI()), delta=1.0e-14)
        self.assertAlmostEqual(0.0,
                               math.degrees(MathUtils.normalizeAngle(
                                   spare0.getOrbit().getRightAscensionOfAscendingNode(), math.pi)),
                               delta=9.0e-14)
        self.assertAlmostEqual(202.5,
                               math.degrees(MathUtils.normalizeAngle(spare0.getOrbit().getAlphaM(), math.pi)),
                               delta=6.0e-14)

        spare1 = w.buildSlot(slot00, 1, 3.5)
        self.assertEqual(1,   spare1.getPlane())
        self.assertAlmostEqual(3.5, spare1.getSatellite(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getA(),          spare1.getOrbit().getA(),          delta=4.0e-8)
        self.assertAlmostEqual(reference.getCircularEx(), spare1.getOrbit().getCircularEx(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getCircularEy(), spare1.getOrbit().getCircularEy(), delta=1.0e-15)
        self.assertAlmostEqual(math.degrees(reference.getI()),
                               math.degrees(spare1.getOrbit().getI()), delta=1.0e-14)
        self.assertAlmostEqual(120.0,
                               math.degrees(MathUtils.normalizeAngle(
                                   spare1.getOrbit().getRightAscensionOfAscendingNode(), math.pi)),
                               delta=9.0e-14)
        self.assertAlmostEqual(172.5,
                               math.degrees(MathUtils.normalizeAngle(spare1.getOrbit().getAlphaM(), math.pi)),
                               delta=6.0e-14)

        spare2 = w.buildSlot(slot00, 2, 1.5)
        self.assertEqual(2,   spare2.getPlane())
        self.assertAlmostEqual(1.5, spare2.getSatellite(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getA(),          spare2.getOrbit().getA(),          delta=4.0e-8)
        self.assertAlmostEqual(reference.getCircularEx(), spare2.getOrbit().getCircularEx(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getCircularEy(), spare2.getOrbit().getCircularEy(), delta=1.0e-15)
        self.assertAlmostEqual(math.degrees(reference.getI()),
                               math.degrees(spare2.getOrbit().getI()), delta=1.0e-14)
        self.assertAlmostEqual(240.0,
                               math.degrees(MathUtils.normalizeAngle(
                                   spare2.getOrbit().getRightAscensionOfAscendingNode(), math.pi)),
                               delta=9.0e-14)
        self.assertAlmostEqual(97.5,
                               math.degrees(MathUtils.normalizeAngle(spare2.getOrbit().getAlphaM(), math.pi)),
                               delta=6.0e-14)

    def test_star_regular_phasing(self):
        reference = CircularOrbit(7200000.0, -5.0e-4, 1.2e-3,
                                  math.radians(98.7), math.radians(0.0),
                                  math.radians(0.0), PositionAngleType.MEAN,
                                  FramesFactory.getEME2000(),
                                  AbsoluteDate.J2000_EPOCH,
                                  Constants.EIGEN5C_EARTH_MU)
        w = WalkerConstellation(24, 3, 1, WalkerConstellation.Pattern.STAR)
        all_slots = w.buildRegularSlots(reference)
        self.assertEqual(3, all_slots.size())
        for i in range(3):
            plane = all_slots.get(i)
            self.assertEqual(8, plane.size())
            for j in range(8):
                s = plane.get(j)
                self.assertEqual(w, s.getConstellation())
                self.assertEqual(i, s.getPlane())
                self.assertAlmostEqual(j, s.getSatellite(), delta=1.0e-15)
                c = s.getOrbit()
                self.assertAlmostEqual(reference.getA(),          c.getA(),          delta=4.0e-8)
                self.assertAlmostEqual(reference.getCircularEx(), c.getCircularEx(), delta=1.0e-15)
                self.assertAlmostEqual(reference.getCircularEy(), c.getCircularEy(), delta=1.0e-15)
                self.assertAlmostEqual(math.degrees(reference.getI()),
                                       math.degrees(c.getI()),
                                       delta=1.0e-14)
                self.assertAlmostEqual(i * 60.0,
                                       math.degrees(MathUtils.normalizeAngle(
                                           c.getRightAscensionOfAscendingNode(), math.pi)),
                                       delta=9.0e-14)
                self.assertAlmostEqual(i * 15.0 + j * 45.0,
                                       math.degrees(MathUtils.normalizeAngle(c.getAlphaM(), math.pi)),
                                       delta=6.0e-13)

    def test_star_in_orbit_spares(self):
        reference = CircularOrbit(7200000.0, -5.0e-4, 1.2e-3,
                                  math.radians(98.7), math.radians(0.0),
                                  math.radians(0.0), PositionAngleType.MEAN,
                                  FramesFactory.getEME2000(),
                                  AbsoluteDate.J2000_EPOCH,
                                  Constants.EIGEN5C_EARTH_MU)
        w = WalkerConstellation(24, 3, 1, WalkerConstellation.Pattern.STAR)
        regular = w.buildRegularSlots(reference)
        self.assertEqual(3, regular.size())
        slot00 = regular.get(0).get(0)

        spare0 = w.buildSlot(slot00, 0, 4.5)
        self.assertEqual(0,   spare0.getPlane())
        self.assertAlmostEqual(4.5, spare0.getSatellite(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getA(),          spare0.getOrbit().getA(),          delta=4.0e-8)
        self.assertAlmostEqual(reference.getCircularEx(), spare0.getOrbit().getCircularEx(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getCircularEy(), spare0.getOrbit().getCircularEy(), delta=1.0e-15)
        self.assertAlmostEqual(math.degrees(reference.getI()),
                               math.degrees(spare0.getOrbit().getI()), delta=1.0e-14)
        self.assertAlmostEqual(0.0,
                               math.degrees(MathUtils.normalizeAngle(
                                   spare0.getOrbit().getRightAscensionOfAscendingNode(), math.pi)),
                               delta=9.0e-14)
        self.assertAlmostEqual(202.5,
                               math.degrees(MathUtils.normalizeAngle(spare0.getOrbit().getAlphaM(), math.pi)),
                               delta=6.0e-14)

        spare1 = w.buildSlot(slot00, 1, 3.5)
        self.assertEqual(1,   spare1.getPlane())
        self.assertAlmostEqual(3.5, spare1.getSatellite(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getA(),          spare1.getOrbit().getA(),          delta=4.0e-8)
        self.assertAlmostEqual(reference.getCircularEx(), spare1.getOrbit().getCircularEx(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getCircularEy(), spare1.getOrbit().getCircularEy(), delta=1.0e-15)
        self.assertAlmostEqual(math.degrees(reference.getI()),
                               math.degrees(spare1.getOrbit().getI()), delta=1.0e-14)
        self.assertAlmostEqual(60.0,
                               math.degrees(MathUtils.normalizeAngle(
                                   spare1.getOrbit().getRightAscensionOfAscendingNode(), math.pi)),
                               delta=9.0e-14)
        self.assertAlmostEqual(172.5,
                               math.degrees(MathUtils.normalizeAngle(spare1.getOrbit().getAlphaM(), math.pi)),
                               delta=6.0e-14)

        spare2 = w.buildSlot(slot00, 2, 1.5)
        self.assertEqual(2,   spare2.getPlane())
        self.assertAlmostEqual(1.5, spare2.getSatellite(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getA(),          spare2.getOrbit().getA(),          delta=4.0e-8)
        self.assertAlmostEqual(reference.getCircularEx(), spare2.getOrbit().getCircularEx(), delta=1.0e-15)
        self.assertAlmostEqual(reference.getCircularEy(), spare2.getOrbit().getCircularEy(), delta=1.0e-15)
        self.assertAlmostEqual(math.degrees(reference.getI()),
                               math.degrees(spare2.getOrbit().getI()), delta=1.0e-14)
        self.assertAlmostEqual(120.0,
                               math.degrees(MathUtils.normalizeAngle(
                                   spare2.getOrbit().getRightAscensionOfAscendingNode(), math.pi)),
                               delta=9.0e-14)
        self.assertAlmostEqual(97.5,
                               math.degrees(MathUtils.normalizeAngle(spare2.getOrbit().getAlphaM(), math.pi)),
                               delta=6.0e-14)


if __name__ == '__main__':
    unittest.main()
