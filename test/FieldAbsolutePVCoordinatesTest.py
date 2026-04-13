"""Python translation of org.orekit.utils.FieldAbsolutePVCoordinatesTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from java.lang import System  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import FieldVector3D, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402
from org.orekit.errors import OrekitIllegalArgumentException  # noqa: E402
from org.orekit.frames import Frame, FramesFactory, Transform  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402
from org.orekit.utils import FieldAbsolutePVCoordinates, FieldPVCoordinates, PVCoordinates  # noqa: E402


def _velocity_of(pv):
    return pv.getClass().getMethod("getVelocity").invoke(pv)


def _acceleration_of(pv):
    return pv.getClass().getMethod("getAcceleration").invoke(pv)


class FieldAbsolutePVCoordinatesTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_pv_only_constructor(self):
        self._do_test_pv_only_constructor(Binary64Field.getInstance())

    def test_pv_coordinates_copy_constructor(self):
        self._do_test_pv_coordinates_copy_constructor(Binary64Field.getInstance())

    def test_linear_constructors(self):
        self._do_test_linear_constructors(Binary64Field.getInstance())

    def test_different_frames(self):
        self._do_test_different_frames(Binary64Field.getInstance())

    def test_to_derivative_structure_vector1(self):
        self._do_test_to_derivative_structure_vector1(Binary64Field.getInstance())

    def test_to_derivative_structure_vector2(self):
        self._do_test_to_derivative_structure_vector2(Binary64Field.getInstance())

    def test_to_univariate_derivative1_vector(self):
        self._do_test_to_univariate_derivative1_vector(Binary64Field.getInstance())

    def test_to_univariate_derivative2_vector(self):
        self._do_test_to_univariate_derivative2_vector(Binary64Field.getInstance())

    def test_shift(self):
        self._do_test_shift(Binary64Field.getInstance())

    def test_to_string(self):
        self._do_test_to_string(Binary64Field.getInstance())

    def test_same_pv(self):
        self._do_test_same_pv(Binary64Field.getInstance())

    def test_taylor_provider(self):
        self._do_test_taylor_provider(Binary64Field.getInstance())

    def test_issue1557(self):
        field = Binary64Field.getInstance()
        abs_pv = FieldAbsolutePVCoordinates(
            FramesFactory.getGCRF(),
            FieldAbsoluteDate(field, AbsoluteDate()),
            FieldVector3D(field.getOne(), field.getOne().multiply(2), field.getOne().multiply(3)),
            FieldVector3D(field.getOne().multiply(4), field.getOne().multiply(5), field.getOne().multiply(6)),
        )
        velocity = abs_pv.getVelocity(abs_pv.getDate(), abs_pv.getFrame())
        ref_pv = abs_pv.getPVCoordinates()
        self.assertEqual(_velocity_of(ref_pv), velocity)

    def _do_test_pv_only_constructor(self, field):
        date = FieldAbsoluteDate.getJ2000Epoch(field)
        frame = FramesFactory.getEME2000()
        one = field.getOne()
        position = FieldVector3D(one, one.multiply(2.0), one.multiply(3.0))
        velocity = FieldVector3D(one.multiply(4.0), one.multiply(5.0), one.multiply(6.0))
        actual = FieldAbsolutePVCoordinates(frame, date, position, velocity)
        actual_pv = actual.getPVCoordinates()
        self.assertEqual(date, actual.getDate())
        self.assertEqual(1.0, actual.getPosition().getX().getReal())
        self.assertEqual(2.0, actual.getPosition().getY().getReal())
        self.assertEqual(3.0, actual.getPosition().getZ().getReal())
        self.assertEqual(4.0, _velocity_of(actual_pv).getX().getReal())
        self.assertEqual(5.0, _velocity_of(actual_pv).getY().getReal())
        self.assertEqual(6.0, _velocity_of(actual_pv).getZ().getReal())
        self.assertEqual(FieldVector3D.getZero(field), _acceleration_of(actual_pv))

    def _do_test_pv_coordinates_copy_constructor(self, field):
        date = FieldAbsoluteDate.getJ2000Epoch(field)
        frame = FramesFactory.getEME2000()
        one = field.getOne()
        pv = FieldPVCoordinates(
            FieldVector3D(one, one.multiply(2), one.multiply(3)),
            FieldVector3D(one.multiply(4), one.multiply(5), one.multiply(6)),
        )
        actual = FieldAbsolutePVCoordinates(frame, date, pv)
        actual_pv = actual.getPVCoordinates()
        self.assertEqual(date, actual.getDate())
        self.assertEqual(1.0, actual.getPosition().getX().getReal())
        self.assertEqual(2.0, actual.getPosition().getY().getReal())
        self.assertEqual(3.0, actual.getPosition().getZ().getReal())
        self.assertEqual(4.0, _velocity_of(actual_pv).getX().getReal())
        self.assertEqual(5.0, _velocity_of(actual_pv).getY().getReal())
        self.assertEqual(6.0, _velocity_of(actual_pv).getZ().getReal())
        self.assertEqual(FieldVector3D.getZero(field), _acceleration_of(actual_pv))

    def _do_test_linear_constructors(self, field):
        frame = FramesFactory.getEME2000()
        one = field.getOne()
        pv1 = FieldAbsolutePVCoordinates(frame, FieldAbsoluteDate.getCCSDSEpoch(field), FieldVector3D(one, one.multiply(0.1), one.multiply(10.0)), FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0)), FieldVector3D(one.multiply(10.0), one.multiply(-1.0), one.multiply(-100.0)))
        pv2 = FieldAbsolutePVCoordinates(frame, FieldAbsoluteDate.getFiftiesEpoch(field), FieldVector3D(one.multiply(2.0), one.multiply(0.2), one.multiply(20.0)), FieldVector3D(one.multiply(-2.0), one.multiply(-0.2), one.multiply(-20.0)), FieldVector3D(one.multiply(20.0), one.multiply(-2.0), one.multiply(-200.0)))
        pv3 = FieldAbsolutePVCoordinates(frame, FieldAbsoluteDate.getGalileoEpoch(field), FieldVector3D(one.multiply(3.0), one.multiply(0.3), one.multiply(30.0)), FieldVector3D(one.multiply(-3.0), one.multiply(-0.3), one.multiply(-30.0)), FieldVector3D(one.multiply(30.0), one.multiply(-3.0), one.multiply(-300.0)))
        pv4 = FieldAbsolutePVCoordinates(frame, FieldAbsoluteDate.getJulianEpoch(field), FieldVector3D(one.multiply(4.0), one.multiply(0.4), one.multiply(40.0)), FieldVector3D(one.multiply(-4.0), one.multiply(-0.4), one.multiply(-40.0)), FieldVector3D(one.multiply(40.0), one.multiply(-4.0), one.multiply(-400.0)))
        self._check_pv(pv4, FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJulianEpoch(field), one.multiply(4.0), pv1), 1.0e-15)
        self._check_pv(pv2, FieldAbsolutePVCoordinates(FieldAbsoluteDate.getFiftiesEpoch(field), pv1, pv3), 1.0e-15)
        self._check_pv(pv3, FieldAbsolutePVCoordinates(FieldAbsoluteDate.getGalileoEpoch(field), one, pv1, one, pv2), 1.0e-15)
        self._check_pv(FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJ2000Epoch(field), one.multiply(2.0), pv4), FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJ2000Epoch(field), one.multiply(3.0), pv1, one, pv2, one, pv3), 1.0e-15)
        self._check_pv(FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJ2000Epoch(field), one.multiply(3.0), pv3), FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJ2000Epoch(field), one.multiply(3.0), pv1, one, pv2, one, pv4), 1.0e-15)
        self._check_pv(FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJ2000Epoch(field), one.multiply(5.0), pv4), FieldAbsolutePVCoordinates(FieldAbsoluteDate.getJ2000Epoch(field), one.multiply(4.0), pv1, one.multiply(3.0), pv2, one.multiply(2.0), pv3, one, pv4), 1.0e-15)

    def _do_test_different_frames(self, field):
        zero = FieldVector3D.getZero(field)
        apv1 = FieldAbsolutePVCoordinates(FramesFactory.getEME2000(), FieldAbsoluteDate.getArbitraryEpoch(field), zero, zero, zero)
        apv2 = FieldAbsolutePVCoordinates(FramesFactory.getGCRF(), FieldAbsoluteDate.getArbitraryEpoch(field), zero, zero, zero)
        with self.assertRaises(OrekitIllegalArgumentException):
            FieldAbsolutePVCoordinates(FieldAbsoluteDate.getArbitraryEpoch(field), apv1, apv2)

    def _do_test_to_derivative_structure_vector1(self, field):
        one = field.getOne()
        fv = FieldAbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            FieldAbsoluteDate.getGalileoEpoch(field),
            FieldVector3D(one, one.multiply(0.1), one.multiply(10.0)),
            FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0)),
            FieldVector3D(one.multiply(10.0), one.multiply(-1.0), one.multiply(-100.0)),
        ).toDerivativeStructureVector(1)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(1, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)

    def _do_test_to_derivative_structure_vector2(self, field):
        one = field.getOne()
        fv = FieldAbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            FieldAbsoluteDate.getGalileoEpoch(field),
            FieldVector3D(one, one.multiply(0.1), one.multiply(10.0)),
            FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0)),
            FieldVector3D(one.multiply(10.0), one.multiply(-1.0), one.multiply(-100.0)),
        ).toDerivativeStructureVector(2)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(2, fv.getX().getOrder())
        self.assertAlmostEqual(10.0, fv.getX().getPartialDerivative(2).getReal(), delta=1.0e-15)

    def _do_test_to_univariate_derivative1_vector(self, field):
        one = field.getOne()
        fv = FieldAbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            FieldAbsoluteDate.getGalileoEpoch(field),
            FieldVector3D(one, one.multiply(0.1), one.multiply(10.0)),
            FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0)),
            FieldVector3D(one.multiply(10.0), one.multiply(-1.0), one.multiply(-100.0)),
        ).toUnivariateDerivative1Vector()
        self.assertEqual(1, fv.getX().getOrder())

    def _do_test_to_univariate_derivative2_vector(self, field):
        one = field.getOne()
        fv = FieldAbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            FieldAbsoluteDate.getGalileoEpoch(field),
            FieldVector3D(one, one.multiply(0.1), one.multiply(10.0)),
            FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0)),
            FieldVector3D(one.multiply(10.0), one.multiply(-1.0), one.multiply(-100.0)),
        ).toUnivariateDerivative2Vector()
        self.assertEqual(2, fv.getX().getOrder())

    def _do_test_shift(self, field):
        one = field.getOne()
        p1 = FieldVector3D(one, one.multiply(0.1), one.multiply(10.0))
        v1 = FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0))
        a1 = FieldVector3D(one.multiply(10.0), one, one.multiply(100.0))
        p2 = FieldVector3D(one.multiply(7.0), one.multiply(0.7), one.multiply(70.0))
        v2 = FieldVector3D(one.multiply(-11.0), one.multiply(-1.1), one.multiply(-110.0))
        a2 = FieldVector3D(one.multiply(10.0), one, one.multiply(100.0))
        self._check_pv(FieldAbsolutePVCoordinates(FramesFactory.getEME2000(), FieldAbsoluteDate.getJ2000Epoch(field), p2, v2, a2), FieldAbsolutePVCoordinates(FramesFactory.getEME2000(), FieldAbsoluteDate.getJ2000Epoch(field).shiftedBy(1.0), p1, v1, a1).shiftedBy(one.multiply(-1.0)), 1.0e-15)

    def _do_test_to_string(self, field):
        one = field.getOne()
        pv = FieldAbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            FieldAbsoluteDate.getJ2000Epoch(field),
            FieldVector3D(one.multiply(1.0), one.multiply(0.1), one.multiply(10.0)),
            FieldVector3D(one.multiply(-1.0), one.multiply(-0.1), one.multiply(-10.0)),
            FieldVector3D(one.multiply(10.0), one.multiply(1.0), one.multiply(100.0)),
        )
        self.assertEqual("{2000-01-01T11:58:55.816, P(1.0, 0.1, 10.0), V(-1.0, -0.1, -10.0), A(10.0, 1.0, 100.0)}", pv.toString())

    def _do_test_same_pv(self, field):
        one = field.getOne()
        date = FieldAbsoluteDate.getJ2000Epoch(field)
        frame = FramesFactory.getEME2000()
        other_eme2000 = Frame(frame, Transform.IDENTITY, "other-EME2000")
        position = FieldVector3D(one.multiply(1), one.multiply(2), one.multiply(3))
        velocity = FieldVector3D(one.multiply(4), one.multiply(5), one.multiply(6))
        actual = FieldAbsolutePVCoordinates(frame, date, position, velocity)
        self.assertEqual(System.identityHashCode(actual.getPosition()), System.identityHashCode(actual.getPosition(frame)))
        self.assertAlmostEqual(0.0, FieldVector3D.distance(actual.getPosition(frame), actual.getPosition(other_eme2000)).getReal(), delta=1.0e-15)

    def _do_test_taylor_provider(self, field):
        one = field.getOne()
        date = FieldAbsoluteDate.getJ2000Epoch(field)
        frame = FramesFactory.getEME2000()
        position = FieldVector3D(one.multiply(1), one.multiply(2), one.multiply(3))
        velocity = FieldVector3D(one.multiply(4), one.multiply(5), one.multiply(6))
        actual = FieldAbsolutePVCoordinates(frame, date, position, velocity)
        pv = actual.toTaylorProvider()
        self.assertAlmostEqual(0.0, FieldVector3D.distance(actual.getPosition(date, frame), pv.getPosition(date, frame)).getReal(), delta=1.0e-15)

    def _check_pv(self, expected, actual, epsilon):
        expected_pv = expected.getPVCoordinates()
        actual_pv = actual.getPVCoordinates()
        self.assertEqual(expected.getDate(), actual.getDate())
        self.assertAlmostEqual(expected.getPosition().getX().getReal(), actual.getPosition().getX().getReal(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getY().getReal(), actual.getPosition().getY().getReal(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getZ().getReal(), actual.getPosition().getZ().getReal(), delta=epsilon)
        self.assertAlmostEqual(_velocity_of(expected_pv).getX().getReal(), _velocity_of(actual_pv).getX().getReal(), delta=epsilon)
        self.assertAlmostEqual(_velocity_of(expected_pv).getY().getReal(), _velocity_of(actual_pv).getY().getReal(), delta=epsilon)
        self.assertAlmostEqual(_velocity_of(expected_pv).getZ().getReal(), _velocity_of(actual_pv).getZ().getReal(), delta=epsilon)
        self.assertAlmostEqual(_acceleration_of(expected_pv).getX().getReal(), _acceleration_of(actual_pv).getX().getReal(), delta=epsilon)
        self.assertAlmostEqual(_acceleration_of(expected_pv).getY().getReal(), _acceleration_of(actual_pv).getY().getReal(), delta=epsilon)
        self.assertAlmostEqual(_acceleration_of(expected_pv).getZ().getReal(), _acceleration_of(actual_pv).getZ().getReal(), delta=epsilon)


if __name__ == '__main__':
    unittest.main()
