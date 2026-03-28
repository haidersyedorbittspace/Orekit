# Python version translated from Java by Claude
# Original: org.orekit.estimation.iod.IodLambertTest

import math
import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.estimation.iod import IodLambert  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation.analytical.tle import TLE, TLEPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from PVMeasurementCreator import PVMeasurementCreator  # noqa: E402


class IodLambertTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_lambert(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        mu = context.initialOrbit.getMu()
        frame = context.initialOrbit.getFrame()

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, PVMeasurementCreator(), 0.0, 1.0, 60.0)

        id1, id2 = 0, 10

        date1 = measurements[id1].getDate()
        position1 = Vector3D(float(measurements[id1].getObservedValue()[0]),
                             float(measurements[id1].getObservedValue()[1]),
                             float(measurements[id1].getObservedValue()[2]))

        date2 = measurements[id2].getDate()
        position2 = Vector3D(float(measurements[id2].getObservedValue()[0]),
                             float(measurements[id2].getObservedValue()[1]),
                             float(measurements[id2].getObservedValue()[2]))

        iod = IodLambert(mu)
        orbit = iod.estimate(frame, True, 0, position1, date1, position2, date2)

        self.assertAlmostEqual(context.initialOrbit.getA(), orbit.getA(),
                               delta=1.0e-9 * context.initialOrbit.getA())
        self.assertAlmostEqual(context.initialOrbit.getE(), orbit.getE(),
                               delta=1.0e-9 * context.initialOrbit.getE())
        self.assertAlmostEqual(context.initialOrbit.getI(), orbit.getI(),
                               delta=1.0e-9 * context.initialOrbit.getI())

    def test_lambert2(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        mu = context.initialOrbit.getMu()
        frame = context.initialOrbit.getFrame()

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)

        initial_state = propagator.getInitialState()
        ref_orbit = KeplerianOrbit(initial_state.getOrbit())
        position1 = ref_orbit.getPosition()
        date1 = ref_orbit.getDate()

        T = context.initialOrbit.getKeplerianPeriod()

        dts = [T/4, T/2, 3*T/4, 2*T + T/4, 3*T + 3*T/4]
        n_revs = [0, 0, 0, 2, 3]
        posigrades = [True, True, False, True, False]

        iod = IodLambert(mu)

        for i in range(len(dts)):
            propagator.resetInitialState(initial_state)
            date2 = date1.shiftedBy(dts[i])
            position2 = propagator.propagate(date2).getPosition()

            orbit = KeplerianOrbit(iod.estimate(frame, posigrades[i], n_revs[i], position1, date1, position2, date2))

            rel_tol = 1e-12
            self.assertAlmostEqual(ref_orbit.getA(), orbit.getA(), delta=rel_tol * ref_orbit.getA())
            self.assertAlmostEqual(ref_orbit.getE(), orbit.getE(), delta=rel_tol * ref_orbit.getE())
            self.assertAlmostEqual(ref_orbit.getI(), orbit.getI(), delta=rel_tol * ref_orbit.getI())
            self.assertAlmostEqual(ref_orbit.getPerigeeArgument(), orbit.getPerigeeArgument(),
                                   delta=rel_tol * ref_orbit.getPerigeeArgument())
            self.assertAlmostEqual(ref_orbit.getRightAscensionOfAscendingNode(),
                                   orbit.getRightAscensionOfAscendingNode(),
                                   delta=rel_tol * ref_orbit.getRightAscensionOfAscendingNode())
            self.assertAlmostEqual(ref_orbit.getTrueAnomaly(), orbit.getTrueAnomaly(),
                                   delta=rel_tol * ref_orbit.getTrueAnomaly())

    def test_multi_revolutions(self):
        aussat_b1 = TLE("1 22087U 92054A   17084.21270512 -.00000243 +00000-0 +00000-0 0  9999",
                        "2 22087 008.5687 046.5717 0005960 022.3650 173.1619 00.99207999101265")
        propagator = TLEPropagator.selectExtrapolator(aussat_b1)
        teme = FramesFactory.getTEME()

        t1 = AbsoluteDate("2017-03-25T23:48:31.282", TimeScalesFactory.getUTC())
        p1 = propagator.propagate(t1).getPosition(teme)
        t2 = t1.shiftedBy(40000)
        p2 = propagator.propagate(t2).getPosition(teme)
        t3 = t1.shiftedBy(115200.0)
        p3 = propagator.propagate(t3).getPosition(teme)

        lambert = IodLambert(Constants.WGS84_EARTH_MU)

        k0 = lambert.estimate(teme, True, 0, p1, t1, p2, t2)
        self.assertAlmostEqual(6.08e-4, k0.getE(), delta=1.0e-6)
        self.assertAlmostEqual(8.55, FastMath.toDegrees(k0.getI()), delta=0.01)
        self.assertAlmostEqual(0.0, Vector3D.distance(p1, k0.getPosition(t1, teme)), delta=2.0e-8)
        self.assertAlmostEqual(0.0, Vector3D.distance(p2, k0.getPosition(t2, teme)), delta=2.0e-7)

        k1 = lambert.estimate(teme, True, 1, p1, t1, p3, t3)
        self.assertAlmostEqual(5.97e-4, k1.getE(), delta=1.0e-6)
        self.assertAlmostEqual(8.55, FastMath.toDegrees(k1.getI()), delta=0.01)
        self.assertAlmostEqual(0.0, Vector3D.distance(p1, k1.getPosition(t1, teme)), delta=1.4e-8)
        self.assertAlmostEqual(0.0, Vector3D.distance(p3, k1.getPosition(t3, teme)), delta=3.0e-7)

    def test_non_chronological_observations(self):
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        mu = context.initialOrbit.getMu()
        frame = context.initialOrbit.getFrame()

        propagator_builder = context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)

        initial_state = propagator.getInitialState()
        ref_orbit = KeplerianOrbit(initial_state.getOrbit())
        position1 = ref_orbit.getPosition()
        date1 = ref_orbit.getDate()

        T = context.initialOrbit.getKeplerianPeriod()
        propagator.resetInitialState(initial_state)
        date2 = date1.shiftedBy(-T/4)
        position2 = propagator.propagate(date2).getPosition()

        iod = IodLambert(mu)
        try:
            iod.estimate(frame, True, 0, position1, date1, position2, date2)
            self.fail("An exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.NON_CHRONOLOGICAL_DATES_FOR_OBSERVATIONS, oe.getSpecifier())


if __name__ == '__main__':
    unittest.main()
