# Python version translated from Java by Claude
# Original: org.orekit.orbits.KeplerianMotionCartesianUtilityTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import (CartesianOrbit, EquinoctialOrbit,  # noqa: E402
                                KeplerianOrbit, KeplerianMotionCartesianUtility)  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402

TOLERANCE_DISTANCE = 1e-13
TOLERANCE_SPEED = 1e-14


class KeplerianMotionCartesianUtilityTest(unittest.TestCase):

    def _compare_pv(self, expected, actual, tol_dist=TOLERANCE_DISTANCE, tol_speed=TOLERANCE_SPEED):
        relative = PVCoordinates(expected, actual)
        self.assertAlmostEqual(0.0, relative.getPosition().getNorm(), delta=tol_dist)
        self.assertAlmostEqual(0.0, relative.getVelocity().getNorm(), delta=tol_speed)

    def test_predict_position_velocity_elliptic(self):
        mu = 1.0
        position = Vector3D(10., 1., 0.)
        velocity = Vector3D(0., 0.1, 0.2)
        gcrf = FramesFactory.getGCRF()
        orbit = CartesianOrbit(PVCoordinates(position, velocity), gcrf,
                               AbsoluteDate.ARBITRARY_EPOCH, mu)
        equinoctial = EquinoctialOrbit(orbit)

        dt = -10.0
        while dt <= 10.0:
            actual_pv = KeplerianMotionCartesianUtility.predictPositionVelocity(
                dt, position, velocity, mu)
            expected_pv = equinoctial.shiftedBy(dt).getPVCoordinates()
            self._compare_pv(expected_pv, actual_pv)
            dt += 0.1

    def test_predict_position_velocity_hyperbolic(self):
        mu = 1.0
        position = Vector3D(10., 1., 0.)
        velocity = Vector3D(0., 0.1, 1.)
        gcrf = FramesFactory.getGCRF()
        orbit = CartesianOrbit(PVCoordinates(position, velocity), gcrf,
                               AbsoluteDate.ARBITRARY_EPOCH, mu)
        keplerian = KeplerianOrbit(orbit)

        dt = -10.0
        while dt <= 10.0:
            actual_pv = KeplerianMotionCartesianUtility.predictPositionVelocity(
                dt, position, velocity, mu)
            expected_pv = keplerian.shiftedBy(dt).getPVCoordinates()
            self._compare_pv(expected_pv, actual_pv)
            dt += 0.1


if __name__ == '__main__':
    unittest.main()
