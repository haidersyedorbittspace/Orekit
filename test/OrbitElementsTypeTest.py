import math
import unittest

from jpype import JArray, JDouble

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import OneAxisEllipsoid  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.files.ccsds.definitions import Units  # noqa: E402
from org.orekit.files.ccsds.ndm.odm.ocm import OrbitElementsType  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402
from org.orekit.utils.units import Unit  # noqa: E402

EPSILON_TEST = 1.0e-12


class OrbitElementsTypeTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_not_supported(self):
        for et in [
            OrbitElementsType.ADBARV,
            OrbitElementsType.DELAUNAY,
            OrbitElementsType.DELAUNAYMOD,
            OrbitElementsType.EIGVAL3EIGVEC3,
            OrbitElementsType.LDBARV,
            OrbitElementsType.ONSTATION,
            OrbitElementsType.POINCARE,
        ]:
            try:
                zeros = JArray(JDouble)(int(et.getUnits().size()))
                et.toCartesian(AbsoluteDate.J2000_EPOCH, zeros, None, Constants.EIGEN5C_EARTH_MU)
                self.fail("an exception should have been thrown")
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_UNSUPPORTED_ELEMENT_SET_TYPE, oe.getSpecifier())

    def test_unsupported_retrograde(self):
        for et in [OrbitElementsType.EQUINOCTIAL, OrbitElementsType.EQUINOCTIALMOD]:
            try:
                elements = JArray(JDouble)([7e6, 1.0e-3, 2.0e-3, 1.2, 0.4, 0.5, -1])
                et.toCartesian(AbsoluteDate.J2000_EPOCH, elements, None, Constants.EIGEN5C_EARTH_MU)
                self.fail("an exception should have been thrown")
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_UNSUPPORTED_RETROGRADE_EQUINOCTIAL, oe.getSpecifier())

    def test_cartesian(self):
        elements = JArray(JDouble)([1e6, 2e6, 3e6, 4e3, 5e3, 6e3, 7, 8, 9])

        p = OrbitElementsType.CARTP.toCartesian(AbsoluteDate.J2000_EPOCH, elements, None, Constants.EIGEN5C_EARTH_MU)
        self.assertAlmostEqual(14.0e12, p.getPosition().getNormSq(),     delta=1.0)
        self.assertAlmostEqual(0.0,     p.getVelocity().getNormSq(),     delta=1.0e-12)
        self.assertAlmostEqual(0.0,     p.getAcceleration().getNormSq(), delta=1.0e-12)

        pv = OrbitElementsType.CARTPV.toCartesian(AbsoluteDate.J2000_EPOCH, elements, None, Constants.EIGEN5C_EARTH_MU)
        self.assertAlmostEqual(14.0e12, pv.getPosition().getNormSq(),     delta=1.0)
        self.assertAlmostEqual(77.0e6,  pv.getVelocity().getNormSq(),     delta=1.0)
        self.assertAlmostEqual(0.0,     pv.getAcceleration().getNormSq(), delta=1.0e-12)

        pva = OrbitElementsType.CARTPVA.toCartesian(AbsoluteDate.J2000_EPOCH, elements, None, Constants.EIGEN5C_EARTH_MU)
        self.assertAlmostEqual(14.0e12, pva.getPosition().getNormSq(),     delta=1.0)
        self.assertAlmostEqual(77.0e6,  pva.getVelocity().getNormSq(),     delta=1.0)
        self.assertAlmostEqual(194.0,   pva.getAcceleration().getNormSq(), delta=1.0)

    def test_keplerian(self):
        cart = OrbitElementsType.KEPLERIAN.toCartesian(
            AbsoluteDate.ARBITRARY_EPOCH,
            JArray(JDouble)([24464560.0, 0.7311, 0.122138, 1.00681, 3.10686, 0.048363]),
            None, 3.9860047e14)
        pos = cart.getPosition()
        vel = cart.getVelocity()
        self.assertAlmostEqual(-3442769.3470219444, pos.getX(), delta=EPSILON_TEST * abs(pos.getX()))
        self.assertAlmostEqual(-5609538.400204982,  pos.getY(), delta=EPSILON_TEST * abs(pos.getY()))
        self.assertAlmostEqual(-10929.660213580295, pos.getZ(), delta=EPSILON_TEST * abs(pos.getZ()))
        self.assertAlmostEqual(8551.139870105022,   vel.getX(), delta=EPSILON_TEST * abs(vel.getX()))
        self.assertAlmostEqual(-5491.048921200239,  vel.getY(), delta=EPSILON_TEST * abs(vel.getY()))
        self.assertAlmostEqual(-1247.3904560056558, vel.getZ(), delta=EPSILON_TEST * abs(vel.getZ()))

    def test_keplerian_mean(self):
        cart = OrbitElementsType.KEPLERIANMEAN.toCartesian(
            AbsoluteDate.ARBITRARY_EPOCH,
            JArray(JDouble)([24464560.0, 0.7311, 0.122138, 1.00681, 3.10686, 0.048363]),
            None, 3.9860047e14)
        pos = cart.getPosition()
        vel = cart.getVelocity()
        self.assertAlmostEqual(-0.107622532467967e+07, pos.getX(), delta=EPSILON_TEST * abs(pos.getX()))
        self.assertAlmostEqual(-0.676589636432773e+07, pos.getY(), delta=EPSILON_TEST * abs(pos.getY()))
        self.assertAlmostEqual(-0.332308783350379e+06, pos.getZ(), delta=EPSILON_TEST * abs(pos.getZ()))
        self.assertAlmostEqual( 0.935685775154103e+04, vel.getX(), delta=EPSILON_TEST * abs(vel.getX()))
        self.assertAlmostEqual(-0.331234775037644e+04, vel.getY(), delta=EPSILON_TEST * abs(vel.getY()))
        self.assertAlmostEqual(-0.118801577532701e+04, vel.getZ(), delta=EPSILON_TEST * abs(vel.getZ()))

    def test_equinoctial(self):
        cart = OrbitElementsType.EQUINOCTIAL.toCartesian(
            AbsoluteDate.ARBITRARY_EPOCH,
            JArray(JDouble)([7000000.0, 0.01, -0.02, math.radians(40.0), 2.1, 1.2, +1]),
            None, 3.9860047e14)
        p_ref = Vector3D(2004367.298657, 6575317.978060, -1518024.843914)
        v_ref = Vector3D(5574.049, -368.839, 5009.529)
        self.assertAlmostEqual(0, cart.getPosition().subtract(p_ref).getNorm(), delta=1.0e-6)
        self.assertAlmostEqual(0, cart.getVelocity().subtract(v_ref).getNorm(), delta=1.0e-3)

    def test_equinoctial_mod(self):
        cart = OrbitElementsType.EQUINOCTIALMOD.toCartesian(
            AbsoluteDate.ARBITRARY_EPOCH,
            JArray(JDouble)([7000000.0, 0.01, -0.02, math.radians(40.0), 2.1, 1.2, +1]),
            None, 3.9860047e14)
        p_ref = Vector3D(1777672.636613, 6587379.027297, -1720306.101389)
        v_ref = Vector3D(5660.262, -63.842, 4933.262)
        self.assertAlmostEqual(0, cart.getPosition().subtract(p_ref).getNorm(), delta=1.0e-6)
        self.assertAlmostEqual(0, cart.getVelocity().subtract(v_ref).getNorm(), delta=1.0e-3)

    def test_round_trip(self):
        orbit = KeplerianOrbit(24464560.0, 0.7311, 0.122138, 1.00681, 3.10686,
                               0.048363, PositionAngleType.MEAN,
                               FramesFactory.getEME2000(),
                               AbsoluteDate.ARBITRARY_EPOCH, Constants.EIGEN5C_EARTH_MU)
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))
        for etype in OrbitElementsType.values():
            try:
                frame = earth.getBodyFrame() if etype == OrbitElementsType.GEODETIC else orbit.getFrame()
                elements = etype.toRawElements(orbit.getPVCoordinates(frame), frame, earth, orbit.getMu())
                rebuilt = etype.toCartesian(orbit.getDate(), elements, earth, orbit.getMu())
                self.assertAlmostEqual(
                    0.0,
                    Vector3D.distance(orbit.getPVCoordinates(frame).getPosition(), rebuilt.getPosition()),
                    delta=2.0e-8)
                if len(elements) > 3:
                    self.assertAlmostEqual(
                        0.0,
                        Vector3D.distance(orbit.getPVCoordinates(frame).getVelocity(), rebuilt.getVelocity()),
                        delta=2.0e-11)
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_UNSUPPORTED_ELEMENT_SET_TYPE, oe.getSpecifier())

    def test_check_wrong_number(self):
        from java.util import Collections
        try:
            Unit.ensureCompatible(OrbitElementsType.CARTP.toString(),
                                  OrbitElementsType.CARTP.getUnits(),
                                  False,
                                  Collections.singletonList(Unit.KILOMETRE))
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.WRONG_NB_COMPONENTS, oe.getSpecifier())
            self.assertEqual(str(OrbitElementsType.CARTP), str(oe.getParts()[0]))
            self.assertEqual(3, int(oe.getParts()[1]))
            self.assertEqual(1, int(oe.getParts()[2]))

    def test_check_wrong_units_dimension(self):
        from java.util import Arrays
        try:
            Unit.ensureCompatible(OrbitElementsType.CARTPV.toString(),
                                  OrbitElementsType.CARTPV.getUnits(),
                                  False,
                                  Arrays.asList(Unit.KILOMETRE, Unit.KILOMETRE, Unit.KILOMETRE,
                                                Units.KM_PER_S, Units.KM_PER_S, Units.KM_PER_S2))
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.INCOMPATIBLE_UNITS, oe.getSpecifier())
            self.assertEqual("km/s",  str(oe.getParts()[0]))
            self.assertEqual("km/s²", str(oe.getParts()[1]))

    def test_check_wrong_units_scale(self):
        from java.util import Arrays
        try:
            Unit.ensureCompatible(OrbitElementsType.CARTPV.toString(),
                                  OrbitElementsType.CARTPV.getUnits(),
                                  False,
                                  Arrays.asList(Unit.KILOMETRE, Unit.KILOMETRE, Unit.KILOMETRE,
                                                Units.KM_PER_S, Units.KM_PER_S, Unit.parse("m/s")))
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.INCOMPATIBLE_UNITS, oe.getSpecifier())
            self.assertEqual("km/s", str(oe.getParts()[0]))
            self.assertEqual("m/s",  str(oe.getParts()[1]))

    def test_check_correct_units(self):
        from java.util import Arrays
        Unit.ensureCompatible(OrbitElementsType.CARTPV.toString(),
                              OrbitElementsType.CARTPV.getUnits(),
                              False,
                              Arrays.asList(Unit.KILOMETRE, Unit.KILOMETRE, Unit.KILOMETRE,
                                            Units.KM_PER_S, Units.KM_PER_S, Units.KM_PER_S))


if __name__ == '__main__':
    unittest.main()
