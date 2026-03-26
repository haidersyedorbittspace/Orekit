import math
import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import MathUtils  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import (CartesianOrbit, EquinoctialOrbit, KeplerianOrbit,  # noqa: E402
                                OrbitType, PositionAngleType)
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402

EPSILON_TEST = 1.0e-12
EPSILON_E = 1.0e-7   # 1e+5 * epsilonTest
EPSILON_ANGLE = 1.0e-7  # 1e+5 * epsilonTest


class CartesianOrbitTest(unittest.TestCase):

    def setUp(self):
        self.date = AbsoluteDate.J2000_EPOCH
        self.mu = 3.9860047e14

    def test_cartesian_to_equinoctial(self):
        position = Vector3D(-29536113.0, 30329259.0, -100125.0)
        velocity = Vector3D(-2194.0, -2141.0, -8.0)
        pv = PVCoordinates(position, velocity)
        p = CartesianOrbit(pv, FramesFactory.getEME2000(), self.date, self.mu)

        self.assertAlmostEqual(42255170.0028257, p.getA(),
                               delta=EPSILON_TEST * p.getA())
        self.assertAlmostEqual(0.592732497856475e-03, p.getEquinoctialEx(),
                               delta=EPSILON_E * abs(p.getE()))
        self.assertAlmostEqual(-0.206274396964359e-02, p.getEquinoctialEy(),
                               delta=EPSILON_E * abs(p.getE()))

        ex = p.getEquinoctialEx()
        ey = p.getEquinoctialEy()
        self.assertAlmostEqual(math.sqrt(ex * ex + ey * ey), p.getE(),
                               delta=EPSILON_ANGLE * abs(p.getE()))
        self.assertFalse(p.hasNonKeplerianAcceleration())

        # copy constructor
        q = CartesianOrbit(p)
        self.assertAlmostEqual(42255170.0028257, q.getA(),
                               delta=EPSILON_TEST * q.getA())
        self.assertFalse(q.hasNonKeplerianAcceleration())

    def test_cartesian_to_keplerian(self):
        position = Vector3D(-26655470.0, 29881667.0, -113657.0)
        velocity = Vector3D(-1125.0, -1122.0, 195.0)
        pv = PVCoordinates(position, velocity)
        p = CartesianOrbit(pv, FramesFactory.getEME2000(), self.date, self.mu)
        kep = KeplerianOrbit(p)

        self.assertAlmostEqual(22979265.3030773, p.getA(),
                               delta=EPSILON_TEST * p.getA())
        self.assertAlmostEqual(0.743502611664700, p.getE(),
                               delta=EPSILON_E * abs(p.getE()))
        self.assertAlmostEqual(0.122182096220906, p.getI(),
                               delta=EPSILON_ANGLE * abs(p.getI()))
        pa = kep.getPerigeeArgument()
        self.assertAlmostEqual(MathUtils.normalizeAngle(3.09909041016672, pa), pa,
                               delta=EPSILON_ANGLE * abs(pa))
        raan = kep.getRightAscensionOfAscendingNode()
        self.assertAlmostEqual(MathUtils.normalizeAngle(2.32231010979999, raan), raan,
                               delta=EPSILON_ANGLE * abs(raan))

    def test_position_velocity_norms(self):
        position = Vector3D(-29536113.0, 30329259.0, -100125.0)
        velocity = Vector3D(-2194.0, -2141.0, -8.0)
        pv = PVCoordinates(position, velocity)
        p = CartesianOrbit(pv, FramesFactory.getEME2000(), self.date, self.mu)

        e = p.getE()
        v = KeplerianOrbit(p).getTrueAnomaly()
        ksi = 1 + e * math.cos(v)
        nu = e * math.sin(v)
        epsilon = math.sqrt((1 - e) * (1 + e))

        a = p.getA()
        na = math.sqrt(self.mu / a)

        # r = a.(1-e^2) / (1 + e.cos(v))
        self.assertAlmostEqual(a * epsilon * epsilon / ksi, p.getPosition().getNorm(),
                               delta=EPSILON_TEST * abs(p.getPosition().getNorm()))
        # V = sqrt(mu.(1+2e.cos(v)+e^2) / a.(1-e^2))
        self.assertAlmostEqual(na * math.sqrt(ksi * ksi + nu * nu) / epsilon,
                               p.getVelocity().getNorm(),
                               delta=EPSILON_TEST * abs(p.getVelocity().getNorm()))

    def test_numerical_issue_25(self):
        position = Vector3D(3782116.14107698, 416663.11924914, 5875541.62103057)
        velocity = Vector3D(-6349.7848910501, 288.4061811651, 4066.9366759691)
        orbit = CartesianOrbit(
            PVCoordinates(position, velocity),
            FramesFactory.getEME2000(),
            AbsoluteDate("2004-01-01T23:00:00.000", TimeScalesFactory.getUTC()),
            3.986004415e14)
        self.assertAlmostEqual(0.0, orbit.getE(), delta=2.0e-14)

    def test_hyperbola1(self):
        orbit = CartesianOrbit(KeplerianOrbit(
            -10000000.0, 2.5, 0.3, 0.0, 0.0, 0.0,
            PositionAngleType.TRUE,
            FramesFactory.getEME2000(), AbsoluteDate.J2000_EPOCH, self.mu))
        perigee_p = orbit.getPosition()
        u = perigee_p.normalize()
        focus1 = Vector3D.ZERO
        focus2 = Vector3D(-2 * orbit.getA() * orbit.getE(), u)
        dt = -5000.0
        while dt < 5000.0:
            pv = orbit.shiftedBy(dt).getPVCoordinates()
            d1 = Vector3D.distance(pv.getPosition(), focus1)
            d2 = Vector3D.distance(pv.getPosition(), focus2)
            self.assertAlmostEqual(-2 * orbit.getA(), abs(d1 - d2), delta=1.0e-6)
            rebuilt = CartesianOrbit(pv, orbit.getFrame(), orbit.getDate().shiftedBy(dt), self.mu)
            self.assertAlmostEqual(-10000000.0, rebuilt.getA(), delta=1.0e-6)
            self.assertAlmostEqual(2.5, rebuilt.getE(), delta=1.0e-13)
            dt += 60.0

    def test_derivatives_conversion_symmetry(self):
        date = AbsoluteDate("2003-05-01T00:01:20.000", TimeScalesFactory.getUTC())
        position = Vector3D(6893443.400234382, 1886406.1073757345, -589265.1150359757)
        velocity = Vector3D(-281.1261461082365, -1231.6165642450928, -7348.756363469432)
        acceleration = Vector3D(-7.460341170581685, -2.0415957334584527, 0.6393322823627762)
        pv = PVCoordinates(position, velocity, acceleration)
        orbit = CartesianOrbit(pv, FramesFactory.getEME2000(), date, Constants.EIGEN5C_EARTH_MU)
        self.assertTrue(orbit.hasNonKeplerianAcceleration())

        r2 = position.getNormSq()
        r = math.sqrt(r2)
        keplerian_acc = Vector3D(-orbit.getMu() / (r2 * r), position)
        self.assertAlmostEqual(0.0101, Vector3D.distance(keplerian_acc, acceleration), delta=1.0e-4)

        for orbit_type in OrbitType.values():
            converted = orbit_type.convertType(orbit)
            self.assertTrue(converted.hasNonKeplerianAcceleration())
            rebuilt = OrbitType.CARTESIAN.convertType(converted)
            self.assertTrue(rebuilt.hasNonKeplerianAcceleration())
            self.assertAlmostEqual(0.0, Vector3D.distance(rebuilt.getPosition(), position), delta=2.0e-9)
            self.assertAlmostEqual(0.0, Vector3D.distance(rebuilt.getVelocity(), velocity), delta=2.5e-12)
            self.assertAlmostEqual(
                0.0,
                Vector3D.distance(rebuilt.getPVCoordinates().getAcceleration(), acceleration),
                delta=4.9e-15)

    def test_in_frame_keplerian(self):
        self._test_template_in_frame(Vector3D.ZERO)

    def test_in_frame_non_keplerian(self):
        self._test_template_in_frame(Vector3D.PLUS_K)

    def _test_template_in_frame(self, acceleration):
        position = Vector3D(-29536113.0, 30329259.0, -100125.0)
        velocity = Vector3D(-2194.0, -2141.0, -8.0)
        pv = PVCoordinates(position, velocity, acceleration)
        mu_earth = 3.9860047e14
        orbit = CartesianOrbit(pv, FramesFactory.getEME2000(), self.date, mu_earth)

        other_frame_orbit = orbit.inFrame(FramesFactory.getGCRF())
        self.assertNotEqual(orbit.getFrame(), other_frame_orbit.getFrame())
        self.assertEqual(orbit.getDate(), other_frame_orbit.getDate())
        self.assertAlmostEqual(orbit.getMu(), other_frame_orbit.getMu())
        self.assertEqual(orbit.hasNonKeplerianAcceleration(),
                         other_frame_orbit.hasNonKeplerianAcceleration())


if __name__ == '__main__':
    unittest.main()
