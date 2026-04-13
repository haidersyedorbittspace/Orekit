# Python translation of org.orekit.orbits.LyapunovOrbitTest

import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_data  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator  # noqa: E402
from org.orekit.bodies import CR3BPFactory  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.orbits import (HaloOrbit, LyapunovOrbit, LibrationOrbitFamily,  # noqa: E402
                                RichardsonExpansion, CR3BPDifferentialCorrection,  # noqa: E402
                                LibrationOrbitType)
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.numerical import NumericalPropagator  # noqa: E402
from org.orekit.propagation.numerical.cr3bp import CR3BPForceModel, STMEquations  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import AbsolutePVCoordinates, LagrangianPoints, PVCoordinates  # noqa: E402
from jpype import JArray, JDouble  # noqa: E402


class LyapunovOrbitTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_data(filenames=["resources/cr3bp", "resources/regular-data"],
                          from_pip_library=False)

    def test_lyapunov_orbit(self):
        syst = CR3BPFactory.getEarthMoonCR3BP()
        first_guess = PVCoordinates(Vector3D(0.0, 1.0, 2.0), Vector3D(3.0, 4.0, 5.0))

        h1 = LyapunovOrbit(RichardsonExpansion(syst, LagrangianPoints.L1), 8e6)
        h2 = LyapunovOrbit(syst, first_guess, 2.0)
        h3 = LyapunovOrbit(RichardsonExpansion(syst, LagrangianPoints.L2), 8e6)

        orbital_period1 = h1.getOrbitalPeriod()
        orbital_period2 = h2.getOrbitalPeriod()
        orbital_period3 = h3.getOrbitalPeriod()

        first_guess1 = h1.getInitialPV()
        first_guess2 = h2.getInitialPV()
        first_guess3 = h3.getInitialPV()

        # periods 1 and 3 must be significantly non-zero
        self.assertGreater(abs(orbital_period1), 0.5)
        self.assertGreater(abs(orbital_period3), 0.5)
        self.assertAlmostEqual(2.0, orbital_period2, delta=1e-15)

        # L1 first guess: x non-zero, y = 0, vx = 0, vy non-zero, vz = 0
        self.assertGreater(abs(first_guess1.getPosition().getX()), 0.6)
        self.assertAlmostEqual(0.0, first_guess1.getPosition().getY(), delta=1e-15)
        self.assertAlmostEqual(0.0, first_guess1.getVelocity().getX(), delta=1e-15)
        self.assertGreater(abs(first_guess1.getVelocity().getY()), 0.01)
        self.assertAlmostEqual(0.0, first_guess1.getVelocity().getZ(), delta=1e-15)

        # L2 first guess: x non-zero (farther than L1), y = 0, vy non-zero
        self.assertGreater(abs(first_guess3.getPosition().getX()), 1.0)
        self.assertAlmostEqual(0.0, first_guess3.getPosition().getY(), delta=1e-15)
        self.assertAlmostEqual(0.0, first_guess3.getVelocity().getX(), delta=1e-15)
        self.assertGreater(abs(first_guess3.getVelocity().getY()), 0.01)
        self.assertAlmostEqual(0.0, first_guess3.getVelocity().getZ(), delta=1e-15)

        # h2 was initialised with first_guess, so getInitialPV must match
        self.assertAlmostEqual(first_guess.getPosition().getX(),
                               first_guess2.getPosition().getX(), delta=1e-15)
        self.assertAlmostEqual(first_guess.getPosition().getY(),
                               first_guess2.getPosition().getY(), delta=1e-15)
        self.assertAlmostEqual(first_guess.getPosition().getZ(),
                               first_guess2.getPosition().getZ(), delta=1e-15)
        self.assertAlmostEqual(first_guess.getVelocity().getX(),
                               first_guess2.getVelocity().getX(), delta=1e-15)
        self.assertAlmostEqual(first_guess.getVelocity().getY(),
                               first_guess2.getVelocity().getY(), delta=1e-15)
        self.assertAlmostEqual(first_guess.getVelocity().getZ(),
                               first_guess2.getVelocity().getZ(), delta=1e-15)

    def test_lagrangian_error(self):
        with self.assertRaises(Exception):
            syst = CR3BPFactory.getEarthMoonCR3BP()
            h = HaloOrbit(RichardsonExpansion(syst, LagrangianPoints.L3),
                          8e6, LibrationOrbitFamily.NORTHERN)
            h.getClass()

    def test_manifolds(self):
        initial_date = AbsoluteDate(1996, 6, 25, 0, 0, 0.0,
                                    TimeScalesFactory.getUTC())
        syst = CR3BPFactory.getEarthMoonCR3BP()
        rotating_frame = syst.getRotatingFrame()

        h = LyapunovOrbit(RichardsonExpansion(syst, LagrangianPoints.L1), 8e6)
        h.applyDifferentialCorrection()
        orbital_period = h.getOrbitalPeriod()
        integration_time = orbital_period * 0.1
        initial_conditions = h.getInitialPV()

        initial_abs_pv = AbsolutePVCoordinates(rotating_frame, initial_date, initial_conditions)
        initial_state = SpacecraftState(initial_abs_pv)

        min_step = 1e-10
        max_step = 1e-2
        pos_tol = 0.0001
        vel_tol = 0.0001
        mass_tol = 1.0e-6
        abs_tol = JArray(JDouble)([pos_tol, pos_tol, pos_tol,
                                   vel_tol, vel_tol, vel_tol, mass_tol])
        rel_tol = JArray(JDouble)(len(abs_tol))

        integrator = DormandPrince853Integrator(min_step, max_step, abs_tol, rel_tol)

        stm = STMEquations(syst)
        augmented_state = stm.setInitialPhi(initial_state)

        propagator = NumericalPropagator(integrator)
        propagator.setOrbitType(None)
        propagator.setIgnoreCentralAttraction(True)
        propagator.addForceModel(CR3BPForceModel(syst))
        propagator.addAdditionalDerivativesProvider(stm)
        propagator.setInitialState(augmented_state)

        final_state = propagator.propagate(initial_date.shiftedBy(integration_time))

        initial_unstable = h.getManifolds(final_state, False)
        initial_stable = h.getManifolds(final_state, True)

        # manifold departure directions must differ from the current state
        self.assertNotAlmostEqual(float(final_state.getPosition().getX()),
                                  float(initial_unstable.getPosition().getX()),
                                  delta=1e-7)
        self.assertNotAlmostEqual(float(final_state.getPosition().getY()),
                                  float(initial_unstable.getPosition().getY()),
                                  delta=1e-7)
        self.assertNotAlmostEqual(float(final_state.getPosition().getX()),
                                  float(initial_stable.getPosition().getX()),
                                  delta=1e-7)
        self.assertNotAlmostEqual(float(final_state.getPosition().getY()),
                                  float(initial_stable.getPosition().getY()),
                                  delta=1e-7)

    def test_differential_correction_error(self):
        with self.assertRaises(Exception):
            syst = CR3BPFactory.getEarthMoonCR3BP()
            orbital_period = 1.0
            first_guess = PVCoordinates(Vector3D(0.0, 1.0, 2.0), Vector3D(3.0, 4.0, 5.0))
            initial_conditions = CR3BPDifferentialCorrection(
                first_guess, syst, orbital_period).compute(LibrationOrbitType.LYAPUNOV)
            initial_conditions.toString()

    def test_stm_error(self):
        with self.assertRaises(Exception):
            initial_date = AbsoluteDate(1996, 6, 25, 0, 0, 0.0,
                                        TimeScalesFactory.getUTC())
            syst = CR3BPFactory.getEarthMoonCR3BP()
            rotating_frame = syst.getRotatingFrame()

            h = LyapunovOrbit(RichardsonExpansion(syst, LagrangianPoints.L1), 8e6)
            pv = PVCoordinates(Vector3D(0.0, 1.0, 2.0), Vector3D(3.0, 4.0, 5.0))
            initial_abs_pv = AbsolutePVCoordinates(rotating_frame, initial_date, pv)
            s = SpacecraftState(initial_abs_pv)

            manifold = h.getManifolds(s, True)
            manifold.getMomentum()


if __name__ == '__main__':
    unittest.main()
