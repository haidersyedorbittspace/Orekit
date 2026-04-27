import unittest
from math import nan, radians

from jpype import JArray, JDouble, JImplements, JOverride

from orekit_jpype import initVM

initVM()

from orekit_jpype.pyhelpers import setup_orekit_data, setup_orekit_curdir

# no org.*, java.* imports above
from org.hipparchus.analysis.differentiation import DSFactory, Gradient, GradientField
from org.hipparchus.geometry.euclidean.threed import FieldVector3D, Vector3D
from org.hipparchus.util import Binary64Field, Precision
from org.orekit.attitudes import FrameAlignedProvider, LofOffset
from org.orekit.bodies import CelestialBodyFactory
from org.orekit.forces.gravity import HolmesFeatherstoneAttractionModel, SolidTides
from org.orekit.forces.gravity.potential import GravityFieldFactory
from org.orekit.frames import FramesFactory, LOFType
from org.orekit.orbits import FieldCartesianOrbit, KeplerianOrbit, OrbitType, PositionAngleType
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState, ToleranceProvider
from org.orekit.propagation.numerical import NumericalPropagator
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate, TimeScalesFactory
from org.orekit.utils import Constants, Differentiation, IERSConventions, StateFunction, TimeStampedFieldPVCoordinates
from org.hipparchus.ode.nonstiff import DormandPrince853Integrator
from java.util.stream import Collectors


@JImplements(StateFunction)
class AccelerationStateFunction:
    def __init__(self, force_model, date):
        self.force_model = force_model
        self.date = date

    @JOverride
    def value(self, state):
        acceleration = self.force_model.acceleration(state, self.force_model.getParameters(self.date))
        return JArray(JDouble)(acceleration.toArray())


class SolidTidesTest(unittest.TestCase):

    DEFAULT_LAW = FrameAlignedProvider.of(FramesFactory.getEME2000())

    @classmethod
    def setUpClass(cls):
        # Java original: @BeforeEach Utils.setDataRoot("regular-data:potential/icgem-format")
        # Must be re-applied at class level; module-level setup gets overwritten
        # by other test modules imported later during pytest collection.
        setup_orekit_data(
            ["resources/regular-data", "resources/potential/icgem-format"],
            from_pip_library=False,
        )

    @classmethod
    def tearDownClass(cls):
        # Restore full resources/ for any tests that run after this class.
        setup_orekit_curdir("resources")

    def _build_orbit(self, year, month, day, hour, minute, second):
        utc = TimeScalesFactory.getUTC()
        date = AbsoluteDate(year, month, day, hour, minute, second, utc)
        return KeplerianOrbit(
            7201009.7124401,
            1.0e-3,
            radians(98.7),
            radians(93.0),
            radians(15.0 * 22.5),
            0.0,
            PositionAngleType.MEAN,
            FramesFactory.getEME2000(),
            date,
            Constants.EIGEN5C_EARTH_MU,
        )

    def _propagate(self, orbit, target, *force_models):
        tolerances = ToleranceProvider.getDefaultToleranceProvider(10.0).getTolerances(
            orbit, OrbitType.KEPLERIAN
        )
        integrator = DormandPrince853Integrator(1.0e-3, 300.0, tolerances[0], tolerances[1])
        propagator = NumericalPropagator(integrator)
        for force_model in force_models:
            propagator.addForceModel(force_model)
        propagator.setInitialState(SpacecraftState(orbit))
        return propagator.propagate(target)

    def _acceleration_derivatives(self, force_model, state):
        attraction_model_field = SolidTides.class_.getDeclaredField("attractionModel")
        attraction_model_field.setAccessible(True)
        attraction_model = attraction_model_field.get(force_model)
        field = state.getDate().getField()
        return attraction_model.acceleration(state, attraction_model.getParameters(field, state.getDate()))

    def _acceleration_derivatives_gradient(self, force_model, state):
        attraction_model_field = SolidTides.class_.getDeclaredField("attractionModel")
        attraction_model_field.setAccessible(True)
        attraction_model = attraction_model_field.get(force_model)
        free_parameters = state.getPVCoordinates().getPosition().getX().getFreeParameters()
        field = GradientField.getField(free_parameters)
        return attraction_model.acceleration(state, attraction_model.getParameters(field, state.getDate()))

    def _to_ds(self, state, attitude_provider):
        p = state.getPosition()
        v = state.getVelocity()
        a = state.getPVCoordinates().getAcceleration()
        factory = DSFactory(6, 1)
        field = factory.getDerivativeField()
        f_date = FieldAbsoluteDate(field, state.getDate())
        f_pva = TimeStampedFieldPVCoordinates(
            f_date,
            FieldVector3D(
                factory.variable(0, p.getX()),
                factory.variable(1, p.getY()),
                factory.variable(2, p.getZ()),
            ),
            FieldVector3D(
                factory.variable(3, v.getX()),
                factory.variable(4, v.getY()),
                factory.variable(5, v.getZ()),
            ),
            FieldVector3D(
                factory.constant(a.getX()),
                factory.constant(a.getY()),
                factory.constant(a.getZ()),
            ),
        )
        orbit = FieldCartesianOrbit(f_pva, state.getFrame(), field.getZero().add(state.getOrbit().getMu()))
        attitude = attitude_provider.getAttitude(orbit, orbit.getDate(), orbit.getFrame())
        return FieldSpacecraftState(orbit, attitude).withMass(field.getZero().newInstance(state.getMass()))

    def _to_gradient(self, state, attitude_provider):
        p = state.getPosition()
        v = state.getVelocity()
        a = state.getPVCoordinates().getAcceleration()
        free_parameters = 6
        field = GradientField.getField(free_parameters)
        f_date = FieldAbsoluteDate(field, state.getDate())
        f_pva = TimeStampedFieldPVCoordinates(
            f_date,
            FieldVector3D(
                Gradient.variable(free_parameters, 0, p.getX()),
                Gradient.variable(free_parameters, 1, p.getY()),
                Gradient.variable(free_parameters, 2, p.getZ()),
            ),
            FieldVector3D(
                Gradient.variable(free_parameters, 3, v.getX()),
                Gradient.variable(free_parameters, 4, v.getY()),
                Gradient.variable(free_parameters, 5, v.getZ()),
            ),
            FieldVector3D(
                Gradient.constant(free_parameters, a.getX()),
                Gradient.constant(free_parameters, a.getY()),
                Gradient.constant(free_parameters, a.getZ()),
            ),
        )
        orbit = FieldCartesianOrbit(f_pva, state.getFrame(), field.getZero().add(state.getOrbit().getMu()))
        attitude = attitude_provider.getAttitude(orbit, orbit.getDate(), orbit.getFrame())
        return FieldSpacecraftState(orbit, attitude).withMass(field.getZero().newInstance(state.getMass()))

    def _check_dfdp(self, reference, result, check_tolerance):
        if reference.getNorm() == 0.0:
            self.assertAlmostEqual(0.0, result.getNorm(), delta=Precision.SAFE_MIN)
        else:
            self.assertAlmostEqual(
                0.0,
                Vector3D.distance(reference, result),
                delta=check_tolerance * reference.getNorm(),
            )

    def _check_state_jacobian_vs_80_implementation(
        self, state, force_model, attitude_provider, check_tolerance
    ):
        f_state = self._to_ds(state, attitude_provider)
        ds_new = force_model.acceleration(
            f_state, force_model.getParameters(f_state.getDate().getField(), f_state.getDate())
        )
        ds_old = self._acceleration_derivatives(force_model, f_state)

        self._check_dfdp(
            Vector3D(
                ds_old.getX().getPartialDerivative(1, 0, 0, 0, 0, 0),
                ds_old.getY().getPartialDerivative(1, 0, 0, 0, 0, 0),
                ds_old.getZ().getPartialDerivative(1, 0, 0, 0, 0, 0),
            ),
            Vector3D(
                ds_new.getX().getPartialDerivative(1, 0, 0, 0, 0, 0),
                ds_new.getY().getPartialDerivative(1, 0, 0, 0, 0, 0),
                ds_new.getZ().getPartialDerivative(1, 0, 0, 0, 0, 0),
            ),
            check_tolerance,
        )
        self._check_dfdp(
            Vector3D(
                ds_old.getX().getPartialDerivative(0, 1, 0, 0, 0, 0),
                ds_old.getY().getPartialDerivative(0, 1, 0, 0, 0, 0),
                ds_old.getZ().getPartialDerivative(0, 1, 0, 0, 0, 0),
            ),
            Vector3D(
                ds_new.getX().getPartialDerivative(0, 1, 0, 0, 0, 0),
                ds_new.getY().getPartialDerivative(0, 1, 0, 0, 0, 0),
                ds_new.getZ().getPartialDerivative(0, 1, 0, 0, 0, 0),
            ),
            check_tolerance,
        )
        self._check_dfdp(
            Vector3D(
                ds_old.getX().getPartialDerivative(0, 0, 1, 0, 0, 0),
                ds_old.getY().getPartialDerivative(0, 0, 1, 0, 0, 0),
                ds_old.getZ().getPartialDerivative(0, 0, 1, 0, 0, 0),
            ),
            Vector3D(
                ds_new.getX().getPartialDerivative(0, 0, 1, 0, 0, 0),
                ds_new.getY().getPartialDerivative(0, 0, 1, 0, 0, 0),
                ds_new.getZ().getPartialDerivative(0, 0, 1, 0, 0, 0),
            ),
            check_tolerance,
        )
        self._check_dfdp(
            Vector3D(
                ds_old.getX().getPartialDerivative(0, 0, 0, 1, 0, 0),
                ds_old.getY().getPartialDerivative(0, 0, 0, 1, 0, 0),
                ds_old.getZ().getPartialDerivative(0, 0, 0, 1, 0, 0),
            ),
            Vector3D(
                ds_new.getX().getPartialDerivative(0, 0, 0, 1, 0, 0),
                ds_new.getY().getPartialDerivative(0, 0, 0, 1, 0, 0),
                ds_new.getZ().getPartialDerivative(0, 0, 0, 1, 0, 0),
            ),
            check_tolerance,
        )
        self._check_dfdp(
            Vector3D(
                ds_old.getX().getPartialDerivative(0, 0, 0, 0, 1, 0),
                ds_old.getY().getPartialDerivative(0, 0, 0, 0, 1, 0),
                ds_old.getZ().getPartialDerivative(0, 0, 0, 0, 1, 0),
            ),
            Vector3D(
                ds_new.getX().getPartialDerivative(0, 0, 0, 0, 1, 0),
                ds_new.getY().getPartialDerivative(0, 0, 0, 0, 1, 0),
                ds_new.getZ().getPartialDerivative(0, 0, 0, 0, 1, 0),
            ),
            check_tolerance,
        )
        self._check_dfdp(
            Vector3D(
                ds_old.getX().getPartialDerivative(0, 0, 0, 0, 0, 1),
                ds_old.getY().getPartialDerivative(0, 0, 0, 0, 0, 1),
                ds_old.getZ().getPartialDerivative(0, 0, 0, 0, 0, 1),
            ),
            Vector3D(
                ds_new.getX().getPartialDerivative(0, 0, 0, 0, 0, 1),
                ds_new.getY().getPartialDerivative(0, 0, 0, 0, 0, 1),
                ds_new.getZ().getPartialDerivative(0, 0, 0, 0, 0, 1),
            ),
            check_tolerance,
        )

    def _check_state_jacobian_vs_80_implementation_gradient(
        self, state, force_model, attitude_provider, check_tolerance
    ):
        f_state = self._to_gradient(state, attitude_provider)
        g_new = force_model.acceleration(
            f_state, force_model.getParameters(f_state.getDate().getField(), f_state.getDate())
        )
        g_old = self._acceleration_derivatives_gradient(force_model, f_state)

        for index in range(6):
            self._check_dfdp(
                Vector3D(
                    g_old.getX().getPartialDerivative(index),
                    g_old.getY().getPartialDerivative(index),
                    g_old.getZ().getPartialDerivative(index),
                ),
                Vector3D(
                    g_new.getX().getPartialDerivative(index),
                    g_new.getY().getPartialDerivative(index),
                    g_new.getZ().getPartialDerivative(index),
                ),
                check_tolerance,
            )

    def _check_state_jacobian_vs_finite_differences(
        self, state, force_model, attitude_provider, d_p, check_tolerance
    ):
        jacobian = Differentiation.differentiate(
            AccelerationStateFunction(force_model, state.getDate()),
            3,
            attitude_provider,
            OrbitType.CARTESIAN,
            PositionAngleType.MEAN,
            d_p,
            5,
        ).value(state)
        ds_jacobian = force_model.acceleration(
            self._to_ds(state, attitude_provider),
            force_model.getParameters(self._to_ds(state, attitude_provider).getDate().getField(), self._to_ds(state, attitude_provider).getDate()),
        )

        for column, orders in enumerate(
            [
                (1, 0, 0, 0, 0, 0),
                (0, 1, 0, 0, 0, 0),
                (0, 0, 1, 0, 0, 0),
                (0, 0, 0, 1, 0, 0),
                (0, 0, 0, 0, 1, 0),
                (0, 0, 0, 0, 0, 1),
            ]
        ):
            self._check_dfdp(
                Vector3D(jacobian[0][column], jacobian[1][column], jacobian[2][column]),
                Vector3D(
                    ds_jacobian.getX().getPartialDerivative(*orders),
                    ds_jacobian.getY().getPartialDerivative(*orders),
                    ds_jacobian.getZ().getPartialDerivative(*orders),
                ),
                check_tolerance,
            )

    def _check_state_jacobian_vs_finite_differences_gradient(
        self, state, force_model, attitude_provider, d_p, check_tolerance
    ):
        jacobian = Differentiation.differentiate(
            AccelerationStateFunction(force_model, state.getDate()),
            3,
            attitude_provider,
            OrbitType.CARTESIAN,
            PositionAngleType.MEAN,
            d_p,
            5,
        ).value(state)
        g_jacobian = force_model.acceleration(
            self._to_gradient(state, attitude_provider),
            force_model.getParameters(
                self._to_gradient(state, attitude_provider).getDate().getField(),
                self._to_gradient(state, attitude_provider).getDate(),
            ),
        )

        for column in range(6):
            self._check_dfdp(
                Vector3D(jacobian[0][column], jacobian[1][column], jacobian[2][column]),
                Vector3D(
                    g_jacobian.getX().getPartialDerivative(column),
                    g_jacobian.getY().getPartialDerivative(column),
                    g_jacobian.getZ().getPartialDerivative(column),
                ),
                check_tolerance,
            )

    def _do_test_tide_effect(self, orbit, conventions, delta1, delta2):
        itrf = FramesFactory.getITRF(conventions, True)
        ut1 = TimeScalesFactory.getUT1(conventions, True)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)

        target = orbit.getDate().shiftedBy(7 * Constants.JULIAN_DAY)
        hf = HolmesFeatherstoneAttractionModel(itrf, gravity_field)
        no_tides = self._propagate(orbit, target, hf)
        solid_tides_no_pole = self._propagate(
            orbit,
            target,
            hf,
            SolidTides(
                itrf,
                gravity_field.getAe(),
                gravity_field.getMu(),
                gravity_field.getTideSystem(),
                False,
                SolidTides.DEFAULT_STEP,
                SolidTides.DEFAULT_POINTS,
                conventions,
                ut1,
                CelestialBodyFactory.getSun(),
                CelestialBodyFactory.getMoon(),
            ),
        )
        solid_tides_pole = self._propagate(
            orbit,
            target,
            hf,
            SolidTides(
                itrf,
                gravity_field.getAe(),
                gravity_field.getMu(),
                gravity_field.getTideSystem(),
                True,
                SolidTides.DEFAULT_STEP,
                SolidTides.DEFAULT_POINTS,
                conventions,
                ut1,
                CelestialBodyFactory.getSun(),
                CelestialBodyFactory.getMoon(),
            ),
        )

        self.assertAlmostEqual(
            delta1,
            Vector3D.distance(no_tides.getPosition(), solid_tides_no_pole.getPosition()),
            delta=0.01,
        )
        self.assertAlmostEqual(
            delta2,
            Vector3D.distance(solid_tides_no_pole.getPosition(), solid_tides_pole.getPosition()),
            delta=0.01,
        )

    def testDefaultInterpolation(self):
        conventions = IERSConventions.IERS_2010
        eme2000 = FramesFactory.getEME2000()
        itrf = FramesFactory.getITRF(conventions, True)
        utc = TimeScalesFactory.getUTC()
        ut1 = TimeScalesFactory.getUT1(conventions, True)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)

        date = AbsoluteDate(1970, 7, 1, 13, 59, 27.816, utc)
        orbit = KeplerianOrbit(
            7201009.7124401,
            1.0e-3,
            radians(98.7),
            radians(93.0),
            radians(15.0 * 22.5),
            0.0,
            PositionAngleType.MEAN,
            eme2000,
            date,
            gravity_field.getMu(),
        )

        target = date.shiftedBy(7 * Constants.JULIAN_DAY)
        hf = HolmesFeatherstoneAttractionModel(itrf, gravity_field)
        raw = self._propagate(
            orbit,
            target,
            hf,
            SolidTides(
                itrf,
                gravity_field.getAe(),
                gravity_field.getMu(),
                gravity_field.getTideSystem(),
                True,
                nan,
                -1,
                conventions,
                ut1,
                CelestialBodyFactory.getSun(),
                CelestialBodyFactory.getMoon(),
            ),
        )
        interpolated = self._propagate(
            orbit,
            target,
            hf,
            SolidTides(
                itrf,
                gravity_field.getAe(),
                gravity_field.getMu(),
                gravity_field.getTideSystem(),
                conventions,
                ut1,
                CelestialBodyFactory.getSun(),
                CelestialBodyFactory.getMoon(),
            ),
        )

        self.assertAlmostEqual(
            0.0,
            Vector3D.distance(raw.getPosition(), interpolated.getPosition()),
            delta=2.1e-5,
        )

    def testTideEffect1996(self):
        self._do_test_tide_effect(
            self._build_orbit(2003, 7, 1, 13, 59, 27.816),
            IERSConventions.IERS_1996,
            44.09481,
            0.0,
        )

    def testTideEffect2003WithinAnnualPoleRange(self):
        self._do_test_tide_effect(
            self._build_orbit(1969, 7, 1, 13, 59, 27.816),
            IERSConventions.IERS_2003,
            73.14011,
            0.87360,
        )

    def testTideEffect2003AfterAnnualPoleRange(self):
        self._do_test_tide_effect(
            self._build_orbit(2003, 7, 1, 13, 59, 27.816),
            IERSConventions.IERS_2003,
            44.24999,
            0.61752,
        )

    def testTideEffect2010BeforePoleModelChange(self):
        self._do_test_tide_effect(
            self._build_orbit(2003, 7, 1, 13, 59, 27.816),
            IERSConventions.IERS_2010,
            44.25001,
            0.70710,
        )

    def testTideEffect2010AfterModelChange(self):
        self._do_test_tide_effect(
            self._build_orbit(2964, 8, 12, 11, 30, 0.0),
            IERSConventions.IERS_2010,
            24.02815,
            30.37047,
        )

    def testStateJacobianVs80ImplementationNoPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            False,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self.assertTrue(force_model.dependsOnPositionOnly())
        self._check_state_jacobian_vs_80_implementation(
            SpacecraftState(orbit),
            force_model,
            LofOffset(orbit.getFrame(), LOFType.LVLH_CCSDS),
            2.0e-15,
        )

    def testStateJacobianVs80ImplementationGradientNoPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            False,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self.assertTrue(force_model.dependsOnPositionOnly())
        self._check_state_jacobian_vs_80_implementation_gradient(
            SpacecraftState(orbit),
            force_model,
            LofOffset(orbit.getFrame(), LOFType.LVLH_CCSDS),
            2.0e-15,
        )

    def testStateJacobianVs80ImplementationPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            True,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self._check_state_jacobian_vs_80_implementation(
            SpacecraftState(orbit),
            force_model,
            LofOffset(orbit.getFrame(), LOFType.LVLH_CCSDS),
            2.0e-15,
        )

    def testStateJacobianVs80ImplementationGradientPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            True,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self._check_state_jacobian_vs_80_implementation_gradient(
            SpacecraftState(orbit),
            force_model,
            LofOffset(orbit.getFrame(), LOFType.LVLH_CCSDS),
            2.0e-15,
        )

    def testStateJacobianVsFiniteDifferencesNoPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            False,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self._check_state_jacobian_vs_finite_differences(
            SpacecraftState(orbit), force_model, self.DEFAULT_LAW, 10.0, 2.0e-10
        )

    def testStateJacobianVsFiniteDifferencesGradientNoPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            False,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self._check_state_jacobian_vs_finite_differences_gradient(
            SpacecraftState(orbit), force_model, self.DEFAULT_LAW, 10.0, 2.0e-10
        )

    def testStateJacobianVsFiniteDifferencesPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            True,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self._check_state_jacobian_vs_finite_differences(
            SpacecraftState(orbit), force_model, self.DEFAULT_LAW, 10.0, 2.0e-10
        )

    def testStateJacobianVsFiniteDifferencesGradientPoleTide(self):
        orbit = self._build_orbit(2964, 8, 12, 11, 30, 0.0)
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        force_model = SolidTides(
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            True,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            IERSConventions.IERS_2010,
            TimeScalesFactory.getUT1(IERSConventions.IERS_2010, True),
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )
        self._check_state_jacobian_vs_finite_differences_gradient(
            SpacecraftState(orbit), force_model, self.DEFAULT_LAW, 10.0, 2.0e-10
        )

    def testGetEventDetectors(self):
        conventions = IERSConventions.IERS_2010
        itrf = FramesFactory.getITRF(conventions, True)
        t0 = AbsoluteDate.ARBITRARY_EPOCH
        gravity_field = GravityFieldFactory.getNormalizedProvider(5, 5)
        ut1 = TimeScalesFactory.getUT1(conventions, True)

        solid_tides_model = SolidTides(
            itrf,
            gravity_field.getAe(),
            gravity_field.getMu(),
            gravity_field.getTideSystem(),
            False,
            SolidTides.DEFAULT_STEP,
            SolidTides.DEFAULT_POINTS,
            conventions,
            ut1,
            CelestialBodyFactory.getSun(),
            CelestialBodyFactory.getMoon(),
        )

        detectors = list(solid_tides_model.getEventDetectors().collect(Collectors.toList()))
        field_detectors = list(
            solid_tides_model.getFieldEventDetectors(Binary64Field.getInstance()).collect(
                Collectors.toList()
            )
        )
        self.assertEqual([], detectors)
        self.assertEqual([], field_detectors)

        for driver in solid_tides_model.getParametersDrivers():
            driver.addSpanAtDate(t0)

        detectors = list(solid_tides_model.getEventDetectors().collect(Collectors.toList()))
        field_detectors = list(
            solid_tides_model.getFieldEventDetectors(Binary64Field.getInstance()).collect(
                Collectors.toList()
            )
        )

        self.assertEqual(1, len(detectors))
        self.assertEqual(1, len(field_detectors))
        self.assertEqual(1, detectors[0].getDates().size())
        self.assertAlmostEqual(0.0, detectors[0].getDates().get(0).durationFrom(t0), delta=0.0)
        self.assertAlmostEqual(
            0.0, field_detectors[0].getDate().durationFrom(t0).getReal(), delta=0.0
        )


if __name__ == "__main__":
    unittest.main()
