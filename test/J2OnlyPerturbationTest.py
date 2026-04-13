# Python translation of org.orekit.forces.gravity.J2OnlyPerturbationTest
# testGetJ2 omitted — requires implementing the TimeScalarFunction interface
# with a generic value(FieldAbsoluteDate<T>) method, left for a future pass.

import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_data  # noqa: E402

from org.hipparchus.complex import ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import MathArrays  # noqa: E402
from org.orekit.forces.gravity import HolmesFeatherstoneAttractionModel, J2OnlyPerturbation  # noqa: E402
from org.orekit.forces.gravity.potential import GravityFieldFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit  # noqa: E402
from org.orekit.propagation import FieldSpacecraftState, SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402
from jpype import JArray, JDouble  # noqa: E402


class J2OnlyPerturbationTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_data(filenames=["resources/regular-data", "resources/potential"],
                          from_pip_library=False)

    def _build_state(self):
        pv = PVCoordinates(Vector3D(1e7, 1e3, 1e2), Vector3D(0., 4e3, 1e1))
        orbit = CartesianOrbit(pv, FramesFactory.getGCRF(),
                               AbsoluteDate.ARBITRARY_EPOCH, Constants.EGM96_EARTH_MU)
        return SpacecraftState(orbit)

    def test_acceleration(self):
        unnormalized = GravityFieldFactory.getUnnormalizedProvider(2, 0)
        frame = FramesFactory.getGTOD(False)
        j2 = J2OnlyPerturbation(unnormalized, frame)
        state = self._build_state()

        actual = j2.acceleration(state, JArray(JDouble)(0))

        holmes = HolmesFeatherstoneAttractionModel(
            frame, GravityFieldFactory.getNormalizedProvider(unnormalized))
        expected = holmes.acceleration(state, JArray(JDouble)([unnormalized.getMu()]))

        tol = 1e-12
        self.assertAlmostEqual(expected.getX(), actual.getX(), delta=tol)
        self.assertAlmostEqual(expected.getY(), actual.getY(), delta=tol)
        self.assertAlmostEqual(expected.getZ(), actual.getZ(), delta=tol)

    def test_acceleration_field(self):
        frame = FramesFactory.getGTOD(False)
        j2 = J2OnlyPerturbation(Constants.EGM96_EARTH_MU,
                                 Constants.EGM96_EARTH_EQUATORIAL_RADIUS,
                                 -Constants.EGM96_EARTH_C20, frame)
        state = self._build_state()
        field = ComplexField.getInstance()
        field_state = FieldSpacecraftState(field, state)

        field_accel = j2.acceleration(field_state, None)
        actual = field_accel.toVector3D()
        expected = j2.acceleration(state, JArray(JDouble)(0))

        tol = 1e-12
        self.assertAlmostEqual(expected.getX(), actual.getX(), delta=tol)
        self.assertAlmostEqual(expected.getY(), actual.getY(), delta=tol)
        self.assertAlmostEqual(expected.getZ(), actual.getZ(), delta=tol)

    def test_acceleration_field_against_geopotential(self):
        unnormalized = GravityFieldFactory.getUnnormalizedProvider(2, 0)
        frame = FramesFactory.getTOD(False)
        j2 = J2OnlyPerturbation(unnormalized, frame)
        state = self._build_state()
        field = ComplexField.getInstance()
        field_state = FieldSpacecraftState(field, state)

        actual = j2.acceleration(field_state, None)

        rotating_frame = FramesFactory.getGTOD(False)
        holmes = HolmesFeatherstoneAttractionModel(
            rotating_frame, GravityFieldFactory.getNormalizedProvider(unnormalized))
        mu_arr = MathArrays.buildArray(field, 1)
        mu_arr[0] = field.getOne().newInstance(unnormalized.getMu())
        expected = holmes.acceleration(field_state, mu_arr)

        tol = 1e-12
        self.assertAlmostEqual(expected.getX().getReal(), actual.getX().getReal(), delta=tol)
        self.assertAlmostEqual(expected.getY().getReal(), actual.getY().getReal(), delta=tol)
        self.assertAlmostEqual(expected.getZ().getReal(), actual.getZ().getReal(), delta=tol)
        self.assertAlmostEqual(expected.getX().getImaginary(), actual.getX().getImaginary(), delta=tol)
        self.assertAlmostEqual(expected.getY().getImaginary(), actual.getY().getImaginary(), delta=tol)
        self.assertAlmostEqual(expected.getZ().getImaginary(), actual.getZ().getImaginary(), delta=tol)

    def test_getters(self):
        expected_frame = FramesFactory.getGTOD(False)
        j2 = J2OnlyPerturbation(Constants.EGM96_EARTH_MU,
                                 Constants.EGM96_EARTH_EQUATORIAL_RADIUS,
                                 -Constants.EGM96_EARTH_C20, expected_frame)
        self.assertEqual(expected_frame, j2.getFrame())
        self.assertAlmostEqual(Constants.EGM96_EARTH_MU, j2.getMu(), delta=0.0)
        self.assertAlmostEqual(Constants.EGM96_EARTH_EQUATORIAL_RADIUS, j2.getrEq(), delta=0.0)
        self.assertTrue(j2.getParametersDrivers().isEmpty())
        self.assertTrue(j2.dependsOnPositionOnly())


if __name__ == '__main__':
    unittest.main()
