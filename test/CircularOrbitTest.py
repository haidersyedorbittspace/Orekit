import math
import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import MathUtils  # noqa: E402
from org.orekit.errors import OrekitIllegalArgumentException, OrekitMessages  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import (CartesianOrbit, CircularOrbit, EquinoctialOrbit,  # noqa: E402
                                KeplerianOrbit, OrbitType, PositionAngleType)
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates  # noqa: E402


EPSILON_TEST = 1.0e-12
EPSILON_E = 1.0e-7       # 1e+5 * epsilonTest
EPSILON_ECIR = 1.0e-4    # 1e+8 * epsilonTest
EPSILON_ANGLE = 1.0e-7   # 1e+5 * epsilonTest
MU = 3.9860047e14


class CircularOrbitTest(unittest.TestCase):

    def setUp(self):
        self.date = AbsoluteDate.J2000_EPOCH
        self.mu = MU

    def test_circular_to_equinoctial_ell(self):
        ix = 1.200e-04
        iy = -1.16e-04
        i = 2 * math.asin(math.sqrt((ix * ix + iy * iy) / 4))
        raan = math.atan2(iy, ix)

        circ = CircularOrbit(42166712.0, 0.5, -0.5, i, raan,
                             5.300 - raan, PositionAngleType.MEAN,
                             FramesFactory.getEME2000(), self.date, self.mu)
        pos = circ.getPosition()
        vit = circ.getVelocity()
        pv = PVCoordinates(pos, vit)

        param = EquinoctialOrbit(pv, FramesFactory.getEME2000(), self.date, self.mu)
        self.assertAlmostEqual(param.getA(), circ.getA(),
                               delta=EPSILON_TEST * circ.getA())
        self.assertAlmostEqual(param.getEquinoctialEx(), circ.getEquinoctialEx(),
                               delta=EPSILON_E * abs(circ.getE()))
        self.assertAlmostEqual(param.getEquinoctialEy(), circ.getEquinoctialEy(),
                               delta=EPSILON_E * abs(circ.getE()))
        self.assertAlmostEqual(param.getHx(), circ.getHx(),
                               delta=EPSILON_ANGLE * abs(circ.getI()))
        self.assertAlmostEqual(param.getHy(), circ.getHy(),
                               delta=EPSILON_ANGLE * abs(circ.getI()))
        lv = circ.getLv()
        self.assertAlmostEqual(MathUtils.normalizeAngle(param.getLv(), lv), lv,
                               delta=EPSILON_ANGLE * abs(lv))

    def test_circular_to_equinoctial_circ(self):
        ix = 1.200e-04
        iy = -1.16e-04
        i = 2 * math.asin(math.sqrt((ix * ix + iy * iy) / 4))
        raan = math.atan2(iy, ix)

        circ_cir = EquinoctialOrbit(42166712.0, 0.1e-10, -0.1e-10, i, raan,
                                    5.300 - raan, PositionAngleType.MEAN,
                                    FramesFactory.getEME2000(), self.date, self.mu)
        pos_cir = circ_cir.getPosition()
        vit_cir = circ_cir.getVelocity()
        pv_cir = PVCoordinates(pos_cir, vit_cir)

        param_cir = EquinoctialOrbit(pv_cir, FramesFactory.getEME2000(), self.date, self.mu)
        self.assertAlmostEqual(param_cir.getA(), circ_cir.getA(),
                               delta=EPSILON_TEST * circ_cir.getA())
        self.assertAlmostEqual(param_cir.getEquinoctialEx(), circ_cir.getEquinoctialEx(),
                               delta=EPSILON_ECIR * abs(circ_cir.getE()))
        self.assertAlmostEqual(param_cir.getEquinoctialEy(), circ_cir.getEquinoctialEy(),
                               delta=EPSILON_ECIR * abs(circ_cir.getE()))
        self.assertAlmostEqual(param_cir.getHx(), circ_cir.getHx(),
                               delta=EPSILON_ANGLE * abs(circ_cir.getI()))
        self.assertAlmostEqual(param_cir.getHy(), circ_cir.getHy(),
                               delta=EPSILON_ANGLE * abs(circ_cir.getI()))
        lv = circ_cir.getLv()
        self.assertAlmostEqual(MathUtils.normalizeAngle(param_cir.getLv(), lv), lv,
                               delta=EPSILON_ANGLE * abs(lv))

    def test_circular_to_cartesian(self):
        ix = 1.200e-04
        iy = -1.16e-04
        i = 2 * math.asin(math.sqrt((ix * ix + iy * iy) / 4))
        raan = math.atan2(iy, ix)
        cos_raan = math.cos(raan)
        sin_raan = math.sin(raan)
        ex_tilde = -7.900e-6
        ey_tilde = 1.100e-4
        ex = ex_tilde * cos_raan + ey_tilde * sin_raan
        ey = ey_tilde * cos_raan - ex_tilde * sin_raan

        circ = CircularOrbit(42166712.0, ex, ey, i, raan,
                             5.300 - raan, PositionAngleType.MEAN,
                             FramesFactory.getEME2000(), self.date, self.mu)
        pos = circ.getPosition()
        vel = circ.getVelocity()

        r = pos.getNorm()
        v = vel.getNorm()
        self.assertAlmostEqual(2.0 / r - v * v / self.mu, 1.0 / circ.getA(), delta=1.0e-7)

        self.assertAlmostEqual(0.233745668678733e+08, pos.getX(), delta=EPSILON_TEST * r)
        self.assertAlmostEqual(-0.350998914352669e+08, pos.getY(), delta=EPSILON_TEST * r)
        self.assertAlmostEqual(-0.150053723123334e+04, pos.getZ(), delta=EPSILON_TEST * r)

        self.assertAlmostEqual(2558.7096558809967, vel.getX(), delta=EPSILON_TEST * v)
        self.assertAlmostEqual(1704.1586039092576, vel.getY(), delta=EPSILON_TEST * v)
        self.assertAlmostEqual(0.5013093577879, vel.getZ(), delta=EPSILON_TEST * v)

    def test_circular_to_keplerian(self):
        ix = 1.20e-4
        iy = -1.16e-4
        i = 2 * math.asin(math.sqrt((ix * ix + iy * iy) / 4))
        raan = math.atan2(iy, ix)
        cos_raan = math.cos(raan)
        sin_raan = math.sin(raan)
        ex_tilde = -7.900e-6
        ey_tilde = 1.100e-4
        ex = ex_tilde * cos_raan + ey_tilde * sin_raan
        ey = ey_tilde * cos_raan - ex_tilde * sin_raan

        circ = CircularOrbit(42166712.0, ex, ey, i, raan,
                             5.300 - raan, PositionAngleType.MEAN,
                             FramesFactory.getEME2000(), self.date, self.mu)
        kep = KeplerianOrbit(circ)

        self.assertAlmostEqual(42166712.000, circ.getA(), delta=EPSILON_TEST * kep.getA())
        self.assertAlmostEqual(0.110283316961361e-03, kep.getE(),
                               delta=EPSILON_E * abs(kep.getE()))
        self.assertAlmostEqual(0.166901168553917e-03, kep.getI(),
                               delta=EPSILON_ANGLE * abs(kep.getI()))
        pa = kep.getPerigeeArgument()
        self.assertAlmostEqual(MathUtils.normalizeAngle(-3.87224326008837, pa), pa,
                               delta=EPSILON_TEST * abs(pa))
        raan_out = kep.getRightAscensionOfAscendingNode()
        self.assertAlmostEqual(MathUtils.normalizeAngle(5.51473467358854, raan_out), raan_out,
                               delta=EPSILON_TEST * abs(raan_out))
        ma = kep.getMeanAnomaly()
        self.assertAlmostEqual(MathUtils.normalizeAngle(3.65750858649982, ma), ma,
                               delta=EPSILON_TEST * abs(ma))

    def test_hyperbolic_1(self):
        with self.assertRaises(Exception) as ctx:
            CircularOrbit(-42166712.0, 1.9, 0.5, 0.01, -0.02, 5.300,
                          PositionAngleType.MEAN, FramesFactory.getEME2000(), self.date, self.mu)
        # OrekitIllegalArgumentException: HYPERBOLIC_ORBIT_NOT_HANDLED_AS
        self.assertIn('HYPERBOLIC', str(ctx.exception).upper())

    def test_hyperbolic_2(self):
        orbit = KeplerianOrbit(-42166712.0, 1.9, 0.5, 0.01, -0.02, 5.300,
                               PositionAngleType.MEAN, FramesFactory.getEME2000(), self.date, self.mu)
        with self.assertRaises(Exception) as ctx:
            CircularOrbit(orbit.getPVCoordinates(), orbit.getFrame(), orbit.getMu())
        self.assertIn('HYPERBOLIC', str(ctx.exception).upper())

    def test_in_frame_keplerian(self):
        self._test_template_in_frame(Vector3D.ZERO)

    def test_in_frame_non_keplerian(self):
        self._test_template_in_frame(Vector3D.PLUS_K)

    def _test_template_in_frame(self, acceleration):
        position = Vector3D(-29536113.0, 30329259.0, -100125.0)
        velocity = Vector3D(-2194.0, -2141.0, -8.0)
        pv = PVCoordinates(position, velocity, acceleration)
        mu_earth = 3.9860047e14
        cart = CartesianOrbit(pv, FramesFactory.getEME2000(), self.date, mu_earth)
        circ = CircularOrbit(cart)

        other = circ.inFrame(FramesFactory.getGCRF())
        self.assertNotEqual(circ.getFrame(), other.getFrame())
        self.assertEqual(circ.getDate(), other.getDate())
        self.assertAlmostEqual(circ.getMu(), other.getMu())
        rel_pos = circ.getPosition(other.getFrame()).subtract(other.getPosition())
        self.assertAlmostEqual(0.0, rel_pos.getNorm(), delta=1e-6)
        self.assertEqual(circ.hasNonKeplerianAcceleration(), other.hasNonKeplerianAcceleration())


if __name__ == '__main__':
    unittest.main()
