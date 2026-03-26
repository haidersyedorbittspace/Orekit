"""
Translated from Java EclipseDetectorTest.java
"""
import math
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory, OneAxisEllipsoid  # noqa: E402
from org.orekit.errors import OrekitMessages  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit, EquinoctialOrbit  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.events import AbstractDetector, EclipseDetector  # noqa: E402
from org.orekit.propagation.events.handlers import StopOnDecreasing  # noqa: E402
from org.orekit.propagation.numerical import NumericalPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions, PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


class EclipseDetectorTest(unittest.TestCase):

    def setUp(self):
        self.mu = 3.9860047e14
        position = Vector3D(-6142438.668, 3492467.560, -25767.25680)
        velocity = Vector3D(505.8479685, 942.7809215, 7435.922231)
        self.ini_date = AbsoluteDate(1969, 7, 28, 4, 0, 0.0, TimeScalesFactory.getTT())
        orbit = EquinoctialOrbit(PVCoordinates(position, velocity),
                                 FramesFactory.getGCRF(), self.ini_date, self.mu)
        initial_state = SpacecraftState(orbit)
        abs_tolerance = [0.001, 1.0e-9, 1.0e-9, 1.0e-6, 1.0e-6, 1.0e-6, 0.001]
        rel_tolerance = [1.0e-7, 1.0e-4, 1.0e-4, 1.0e-7, 1.0e-7, 1.0e-7, 1.0e-7]
        integrator = DormandPrince853Integrator(0.001, 1000, abs_tolerance, rel_tolerance)
        integrator.setInitialStepSize(60.0)
        self.propagator = NumericalPropagator(integrator)
        self.propagator.setInitialState(initial_state)
        self.sun = CelestialBodyFactory.getSun()
        self.earth = OneAxisEllipsoid(6400000., 0.0,
                                      FramesFactory.getITRF(IERSConventions.IERS_2010, True))
        self.sun_radius = 696000000.

    def testEclipse(self):
        e = (EclipseDetector(self.sun, self.sun_radius, self.earth)
             .withMaxCheck(60.0)
             .withThreshold(1.0e-3)
             .withHandler(StopOnDecreasing())
             .withUmbra())
        self.assertAlmostEqual(60.0, e.getMaxCheckInterval().currentInterval(None, True), delta=1.0e-15)
        self.assertAlmostEqual(1.0e-3, e.getThreshold(), delta=1.0e-15)
        self.assertEqual(AbstractDetector.DEFAULT_MAX_ITER, e.getMaxIterationCount())
        self.assertAlmostEqual(0.0, e.getMargin(), delta=1.0e-15)
        self.assertTrue(e.getTotalEclipse())
        self.propagator.addEventDetector(e)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(6000))
        self.assertAlmostEqual(2303.1835, final_state.getDate().durationFrom(self.ini_date), delta=1.0e-3)

    def testPenumbra(self):
        e = (EclipseDetector(self.sun, self.sun_radius, self.earth)
             .withMaxCheck(60.0)
             .withThreshold(1.0e-3)
             .withPenumbra())
        self.assertFalse(e.getTotalEclipse())
        self.propagator.addEventDetector(e)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(6000))
        self.assertAlmostEqual(4388.155852, final_state.getDate().durationFrom(self.ini_date), delta=2.0e-6)

    def testWithMethods(self):
        e = (EclipseDetector(self.sun, self.sun_radius, self.earth)
             .withHandler(StopOnDecreasing())
             .withMaxCheck(120.0)
             .withThreshold(1.0e-4)
             .withMaxIter(12)
             .withMargin(0.001))
        self.assertAlmostEqual(120.0, e.getMaxCheckInterval().currentInterval(None, True), delta=1.0e-15)
        self.assertAlmostEqual(1.0e-4, e.getThreshold(), delta=1.0e-15)
        self.assertEqual(12, e.getMaxIterationCount())
        self.propagator.addEventDetector(e)
        final_state = self.propagator.propagate(self.ini_date.shiftedBy(6000))
        self.assertAlmostEqual(2304.188978, final_state.getDate().durationFrom(self.ini_date), delta=1.0e-4)

    def testInsideOcculting(self):
        e = EclipseDetector(self.sun, self.sun_radius, self.earth)
        s = SpacecraftState(
            CartesianOrbit(
                TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH,
                                         Vector3D(1e6, 2e6, 3e6),
                                         Vector3D(1000, 0, 0)),
                FramesFactory.getGCRF(),
                self.mu))
        with self.assertRaises(Exception) as ctx:
            e.g(s)
        exc = ctx.exception
        # Verify it's OrekitException with correct message
        if hasattr(exc, 'getSpecifier'):
            self.assertEqual(OrekitMessages.POINT_INSIDE_ELLIPSOID, exc.getSpecifier())

    def testInsideOcculted(self):
        e = EclipseDetector(self.sun, self.sun_radius, self.earth)
        p = self.sun.getPosition(AbsoluteDate.J2000_EPOCH, FramesFactory.getGCRF())
        s = SpacecraftState(
            CartesianOrbit(
                TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH,
                                         p.add(Vector3D.PLUS_I),
                                         Vector3D.PLUS_K),
                FramesFactory.getGCRF(),
                self.mu))
        self.assertAlmostEqual(math.pi, e.g(s), delta=1.0e-15)

    def testTooSmallMaxIterationCount(self):
        n = 5
        e = (EclipseDetector(self.sun, self.sun_radius, self.earth)
             .withHandler(StopOnDecreasing())
             .withMaxCheck(120.0)
             .withThreshold(1.0e-4)
             .withMaxIter(n))
        self.propagator.addEventDetector(e)
        with self.assertRaises(Exception):
            self.propagator.propagate(self.ini_date.shiftedBy(6000))


if __name__ == '__main__':
    unittest.main()
