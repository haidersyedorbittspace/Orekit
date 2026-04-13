"""Python translation of org.orekit.utils.AbsolutePVCoordinatesTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from java.lang import System  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import DerivativeStructure, UnivariateDerivative1, UnivariateDerivative2  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.errors import OrekitIllegalArgumentException  # noqa: E402
from org.orekit.frames import Frame, FramesFactory, Transform  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import AbsolutePVCoordinates, PVCoordinates  # noqa: E402


def _velocity_of(pv):
    return pv.getClass().getMethod("getVelocity").invoke(pv)


def _acceleration_of(pv):
    return pv.getClass().getMethod("getAcceleration").invoke(pv)


class AbsolutePVCoordinatesTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_pv_only_constructor(self):
        date = AbsoluteDate.J2000_EPOCH
        frame = FramesFactory.getEME2000()
        position = Vector3D(1, 2, 3)
        velocity = Vector3D(4, 5, 6)

        actual = AbsolutePVCoordinates(frame, date, position, velocity)
        actual_pv = actual.getPVCoordinates()

        self.assertEqual(date, actual.getDate())
        self.assertEqual(1, actual.getPosition().getX())
        self.assertEqual(2, actual.getPosition().getY())
        self.assertEqual(3, actual.getPosition().getZ())
        self.assertEqual(4, _velocity_of(actual_pv).getX())
        self.assertEqual(5, _velocity_of(actual_pv).getY())
        self.assertEqual(6, _velocity_of(actual_pv).getZ())
        self.assertEqual(Vector3D.ZERO, _acceleration_of(actual_pv))

    def test_pv_coordinates_copy_constructor(self):
        date = AbsoluteDate.J2000_EPOCH
        frame = FramesFactory.getEME2000()
        pv = PVCoordinates(Vector3D(1, 2, 3), Vector3D(4, 5, 6))

        actual = AbsolutePVCoordinates(frame, date, pv)
        actual_pv = actual.getPVCoordinates()

        self.assertEqual(date, actual.getDate())
        self.assertEqual(1, actual.getPosition().getX())
        self.assertEqual(2, actual.getPosition().getY())
        self.assertEqual(3, actual.getPosition().getZ())
        self.assertEqual(4, _velocity_of(actual_pv).getX())
        self.assertEqual(5, _velocity_of(actual_pv).getY())
        self.assertEqual(6, _velocity_of(actual_pv).getZ())
        self.assertEqual(Vector3D.ZERO, _acceleration_of(actual_pv))

    def test_linear_constructors(self):
        frame = FramesFactory.getEME2000()
        pv1 = AbsolutePVCoordinates(frame, AbsoluteDate.CCSDS_EPOCH, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100))
        pv2 = AbsolutePVCoordinates(frame, AbsoluteDate.FIFTIES_EPOCH, Vector3D(2, 0.2, 20), Vector3D(-2, -0.2, -20), Vector3D(20, -2.0, -200))
        pv3 = AbsolutePVCoordinates(frame, AbsoluteDate.GALILEO_EPOCH, Vector3D(3, 0.3, 30), Vector3D(-3, -0.3, -30), Vector3D(30, -3.0, -300))
        pv4 = AbsolutePVCoordinates(frame, AbsoluteDate.JULIAN_EPOCH, Vector3D(4, 0.4, 40), Vector3D(-4, -0.4, -40), Vector3D(40, -4.0, -400))
        self.assert_pv(pv4, AbsolutePVCoordinates(AbsoluteDate.JULIAN_EPOCH, 4, pv1), 1.0e-15)
        self.assert_pv(pv2, AbsolutePVCoordinates(AbsoluteDate.FIFTIES_EPOCH, pv1, pv3), 1.0e-15)
        self.assert_pv(pv3, AbsolutePVCoordinates(AbsoluteDate.GALILEO_EPOCH, 1, pv1, 1, pv2), 1.0e-15)
        self.assert_pv(
            AbsolutePVCoordinates(AbsoluteDate.J2000_EPOCH, 2, pv4),
            AbsolutePVCoordinates(AbsoluteDate.J2000_EPOCH, 3, pv1, 1, pv2, 1, pv3),
            1.0e-15,
        )
        self.assert_pv(
            AbsolutePVCoordinates(AbsoluteDate.J2000_EPOCH, 3, pv3),
            AbsolutePVCoordinates(AbsoluteDate.J2000_EPOCH, 3, pv1, 1, pv2, 1, pv4),
            1.0e-15,
        )
        self.assert_pv(
            AbsolutePVCoordinates(AbsoluteDate.J2000_EPOCH, 5, pv4),
            AbsolutePVCoordinates(AbsoluteDate.J2000_EPOCH, 4, pv1, 3, pv2, 2, pv3, 1, pv4),
            1.0e-15,
        )

    def test_different_frames(self):
        apv1 = AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.ARBITRARY_EPOCH, Vector3D.ZERO, Vector3D.ZERO, Vector3D.ZERO)
        apv2 = AbsolutePVCoordinates(FramesFactory.getGCRF(), AbsoluteDate.ARBITRARY_EPOCH, Vector3D.ZERO, Vector3D.ZERO, Vector3D.ZERO)
        with self.assertRaises(OrekitIllegalArgumentException):
            AbsolutePVCoordinates(AbsoluteDate.ARBITRARY_EPOCH, apv1, apv2)

    def test_to_derivative_structure_vector1(self):
        fv = AbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            AbsoluteDate.GALILEO_EPOCH,
            Vector3D(1, 0.1, 10),
            Vector3D(-1, -0.1, -10),
            Vector3D(10, -1.0, -100),
        ).toDerivativeStructureVector(1)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(1, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getPartialDerivative(1), delta=1.0e-15)
        self.assert_pv(
            AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.GALILEO_EPOCH, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D.ZERO),
            AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.GALILEO_EPOCH, fv),
            1.0e-15,
        )

        dt = 0.0
        while dt < 10:
            position = PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10)).shiftedBy(dt).getPosition()
            self.assertAlmostEqual(position.getX(), fv.getX().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(position.getY(), fv.getY().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(position.getZ(), fv.getZ().taylor(dt), delta=1.0e-14)
            dt += 0.125

    def test_to_derivative_structure_vector2(self):
        fv = AbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            AbsoluteDate.GALILEO_EPOCH,
            Vector3D(1, 0.1, 10),
            Vector3D(-1, -0.1, -10),
            Vector3D(10, -1.0, -100),
        ).toDerivativeStructureVector(2)
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(2, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(10.0, fv.getX().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-1.0, fv.getY().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-100.0, fv.getZ().getPartialDerivative(2), delta=1.0e-15)
        self.assert_pv(
            AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.GALILEO_EPOCH, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100)),
            AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.GALILEO_EPOCH, fv),
            1.0e-15,
        )

    def test_to_univariate_derivative1_vector(self):
        fv = AbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            AbsoluteDate.GALILEO_EPOCH,
            Vector3D(1, 0.1, 10),
            Vector3D(-1, -0.1, -10),
            Vector3D(10, -1.0, -100),
        ).toUnivariateDerivative1Vector()
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(1, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getPartialDerivative(1), delta=1.0e-15)

    def test_to_univariate_derivative2_vector(self):
        fv = AbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            AbsoluteDate.GALILEO_EPOCH,
            Vector3D(1, 0.1, 10),
            Vector3D(-1, -0.1, -10),
            Vector3D(10, -1.0, -100),
        ).toUnivariateDerivative2Vector()
        self.assertEqual(1, fv.getX().getFreeParameters())
        self.assertEqual(2, fv.getX().getOrder())
        self.assertAlmostEqual(1.0, fv.getX().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, fv.getY().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, fv.getZ().getReal(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, fv.getX().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, fv.getY().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, fv.getZ().getPartialDerivative(1), delta=1.0e-15)
        self.assertAlmostEqual(10.0, fv.getX().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-1.0, fv.getY().getPartialDerivative(2), delta=1.0e-15)
        self.assertAlmostEqual(-100.0, fv.getZ().getPartialDerivative(2), delta=1.0e-15)

    def test_shift(self):
        p1 = Vector3D(1, 0.1, 10)
        v1 = Vector3D(-1, -0.1, -10)
        a1 = Vector3D(10, 1.0, 100)
        p2 = Vector3D(7, 0.7, 70)
        v2 = Vector3D(-11, -1.1, -110)
        a2 = Vector3D(10, 1.0, 100)
        self.assert_pv(
            AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.J2000_EPOCH, p2, v2, a2),
            AbsolutePVCoordinates(FramesFactory.getEME2000(), AbsoluteDate.J2000_EPOCH.shiftedBy(1.0), p1, v1, a1).shiftedBy(-1.0),
            1.0e-15,
        )
        self.assertAlmostEqual(
            0.0,
            AbsolutePVCoordinates.estimateVelocity(p1, p2, -1.0).subtract(Vector3D(-6, -0.6, -60)).getNorm(),
            delta=1.0e-15,
        )

    def test_to_string(self):
        pv = AbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            AbsoluteDate.J2000_EPOCH,
            Vector3D(1, 0.1, 10),
            Vector3D(-1, -0.1, -10),
            Vector3D(10, 1.0, 100),
        )
        self.assertEqual("{2000-01-01T11:58:55.816, P(1.0, 0.1, 10.0), V(-1.0, -0.1, -10.0), A(10.0, 1.0, 100.0)}", pv.toString())

    def test_same_pv(self):
        date = AbsoluteDate.J2000_EPOCH
        frame = FramesFactory.getEME2000()
        position = Vector3D(1, 2, 3)
        velocity = Vector3D(4, 5, 6)
        other_eme2000 = Frame(frame, Transform.IDENTITY, "other-EME2000")

        actual = AbsolutePVCoordinates(frame, date, position, velocity)

        self.assertEqual(System.identityHashCode(actual.getPosition()), System.identityHashCode(actual.getPosition(frame)))
        self.assertNotEqual(System.identityHashCode(actual.getPosition()), System.identityHashCode(actual.getPosition(other_eme2000)))
        self.assertAlmostEqual(0.0, Vector3D.distance(actual.getPosition(frame), actual.getPosition(other_eme2000)), delta=1.0e-15)
        pv_frame = actual.getPVCoordinates(frame)
        pv_date_frame = actual.getPVCoordinates(date, frame)
        pv_date_other = actual.getPVCoordinates(date, other_eme2000)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_frame.getPosition(), pv_date_frame.getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(_velocity_of(pv_frame), _velocity_of(pv_date_frame)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(_acceleration_of(pv_frame), _acceleration_of(pv_date_frame)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(pv_frame.getPosition(), pv_date_other.getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(_velocity_of(pv_frame), _velocity_of(pv_date_other)), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(_acceleration_of(pv_frame), _acceleration_of(pv_date_other)), delta=1.0e-15)

    def test_issue1557(self):
        abs_pv = AbsolutePVCoordinates(FramesFactory.getGCRF(), AbsoluteDate(), PVCoordinates(Vector3D(1, 2, 3), Vector3D(4, 5, 6)))
        velocity = abs_pv.getVelocity(abs_pv.getDate(), abs_pv.getFrame())
        ref_pv = abs_pv.getPVCoordinates()
        self.assertEqual(_velocity_of(ref_pv), velocity)

    def test_taylor_provider(self):
        date = AbsoluteDate.J2000_EPOCH
        frame = FramesFactory.getEME2000()
        position = Vector3D(1, 2, 3)
        velocity = Vector3D(4, 5, 6)
        actual = AbsolutePVCoordinates(frame, date, position, velocity)
        pv = actual.toTaylorProvider()
        self.assertAlmostEqual(0.0, Vector3D.distance(actual.getPosition(date, frame), pv.getPosition(date, frame)), delta=1.0e-15)
        self.assertEqual(actual.getPVCoordinates(date, frame).toString(), pv.getPVCoordinates(date, frame).toString())

    def assert_pv(self, expected, actual, epsilon):
        expected_pv = expected.getPVCoordinates()
        actual_pv = actual.getPVCoordinates()
        self.assertTrue(expected.getDate().isCloseTo(actual.getDate(), epsilon))
        self.assertAlmostEqual(expected.getPosition().getX(), actual.getPosition().getX(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getY(), actual.getPosition().getY(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getZ(), actual.getPosition().getZ(), delta=epsilon)
        self.assertAlmostEqual(_velocity_of(expected_pv).getX(), _velocity_of(actual_pv).getX(), delta=epsilon)
        self.assertAlmostEqual(_velocity_of(expected_pv).getY(), _velocity_of(actual_pv).getY(), delta=epsilon)
        self.assertAlmostEqual(_velocity_of(expected_pv).getZ(), _velocity_of(actual_pv).getZ(), delta=epsilon)
        self.assertAlmostEqual(_acceleration_of(expected_pv).getX(), _acceleration_of(actual_pv).getX(), delta=epsilon)
        self.assertAlmostEqual(_acceleration_of(expected_pv).getY(), _acceleration_of(actual_pv).getY(), delta=epsilon)
        self.assertAlmostEqual(_acceleration_of(expected_pv).getZ(), _acceleration_of(actual_pv).getZ(), delta=epsilon)


if __name__ == '__main__':
    unittest.main()
