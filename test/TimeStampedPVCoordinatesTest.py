"""Python translation of org.orekit.utils.TimeStampedPVCoordinatesTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import DerivativeStructure, UnivariateDerivative1, UnivariateDerivative2  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


class TimeStampedPVCoordinatesTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_pv_only_constructor(self):
        date = AbsoluteDate.J2000_EPOCH
        position = Vector3D(1, 2, 3)
        velocity = Vector3D(4, 5, 6)

        actual = TimeStampedPVCoordinates(date, position, velocity)

        self.assertEqual(date, actual.getDate())
        self.assertEqual(1, actual.getPosition().getX())
        self.assertEqual(2, actual.getPosition().getY())
        self.assertEqual(3, actual.getPosition().getZ())
        self.assertEqual(4, actual.getVelocity().getX())
        self.assertEqual(5, actual.getVelocity().getY())
        self.assertEqual(6, actual.getVelocity().getZ())
        self.assertEqual(Vector3D.ZERO, actual.getAcceleration())

    def test_pv_coordinates_copy_constructor(self):
        date = AbsoluteDate.J2000_EPOCH
        pv = PVCoordinates(Vector3D(1, 2, 3), Vector3D(4, 5, 6))

        actual = TimeStampedPVCoordinates(date, pv)

        self.assertEqual(date, actual.getDate())
        self.assertEqual(1, actual.getPosition().getX())
        self.assertEqual(2, actual.getPosition().getY())
        self.assertEqual(3, actual.getPosition().getZ())
        self.assertEqual(4, actual.getVelocity().getX())
        self.assertEqual(5, actual.getVelocity().getY())
        self.assertEqual(6, actual.getVelocity().getZ())
        self.assertEqual(Vector3D.ZERO, actual.getAcceleration())

    def test_linear_constructors(self):
        pv1 = TimeStampedPVCoordinates(AbsoluteDate.CCSDS_EPOCH, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100))
        pv2 = TimeStampedPVCoordinates(AbsoluteDate.FIFTIES_EPOCH, Vector3D(2, 0.2, 20), Vector3D(-2, -0.2, -20), Vector3D(20, -2.0, -200))
        pv3 = TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, Vector3D(3, 0.3, 30), Vector3D(-3, -0.3, -30), Vector3D(30, -3.0, -300))
        pv4 = TimeStampedPVCoordinates(AbsoluteDate.JULIAN_EPOCH, Vector3D(4, 0.4, 40), Vector3D(-4, -0.4, -40), Vector3D(40, -4.0, -400))
        self._check_pv(pv4, TimeStampedPVCoordinates(AbsoluteDate.JULIAN_EPOCH, 4, pv1), 1.0e-15)
        self._check_pv(pv2, TimeStampedPVCoordinates(AbsoluteDate.FIFTIES_EPOCH, pv1, pv3), 1.0e-15)
        self._check_pv(pv3, TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, 1, pv1, 1, pv2), 1.0e-15)
        self._check_pv(
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, 2, pv4),
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, 3, pv1, 1, pv2, 1, pv3),
            1.0e-15,
        )
        self._check_pv(
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, 3, pv3),
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, 3, pv1, 1, pv2, 1, pv4),
            1.0e-15,
        )
        self._check_pv(
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, 5, pv4),
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, 4, pv1, 3, pv2, 2, pv3, 1, pv4),
            1.0e-15,
        )

    def test_to_derivative_structure_vector1(self):
        fv = TimeStampedPVCoordinates(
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
        self._check_pv(
            TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D.ZERO),
            TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, fv),
            1.0e-15,
        )

        dt = 0.0
        while dt < 10:
            position = PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10)).shiftedBy(dt).getPosition()
            self.assertAlmostEqual(position.getX(), fv.getX().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(position.getY(), fv.getY().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(position.getZ(), fv.getZ().taylor(dt), delta=1.0e-14)
            dt += 0.125

        pv = TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, fv)
        self.assertAlmostEqual(1.0, pv.getPosition().getX(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, pv.getPosition().getY(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, pv.getPosition().getZ(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, pv.getVelocity().getX(), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, pv.getVelocity().getY(), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, pv.getVelocity().getZ(), delta=1.0e-15)

    def test_to_derivative_structure_vector2(self):
        fv = TimeStampedPVCoordinates(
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
        self._check_pv(
            TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100)),
            TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, fv),
            1.0e-15,
        )

        dt = 0.0
        while dt < 10:
            position = PVCoordinates(Vector3D(1, 0.1, 10), Vector3D(-1, -0.1, -10), Vector3D(10, -1.0, -100)).shiftedBy(dt).getPosition()
            self.assertAlmostEqual(position.getX(), fv.getX().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(position.getY(), fv.getY().taylor(dt), delta=1.0e-14)
            self.assertAlmostEqual(position.getZ(), fv.getZ().taylor(dt), delta=1.0e-14)
            dt += 0.125

        pv = TimeStampedPVCoordinates(AbsoluteDate.GALILEO_EPOCH, fv)
        self.assertAlmostEqual(1.0, pv.getPosition().getX(), delta=1.0e-10)
        self.assertAlmostEqual(0.1, pv.getPosition().getY(), delta=1.0e-10)
        self.assertAlmostEqual(10.0, pv.getPosition().getZ(), delta=1.0e-10)
        self.assertAlmostEqual(-1.0, pv.getVelocity().getX(), delta=1.0e-15)
        self.assertAlmostEqual(-0.1, pv.getVelocity().getY(), delta=1.0e-15)
        self.assertAlmostEqual(-10.0, pv.getVelocity().getZ(), delta=1.0e-15)
        self.assertAlmostEqual(10.0, pv.getAcceleration().getX(), delta=1.0e-15)
        self.assertAlmostEqual(-1.0, pv.getAcceleration().getY(), delta=1.0e-15)
        self.assertAlmostEqual(-100.0, pv.getAcceleration().getZ(), delta=1.0e-15)

    def test_to_univariate_derivative1_vector(self):
        fv = TimeStampedPVCoordinates(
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
        fv = TimeStampedPVCoordinates(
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
        self._check_pv(
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH, p2, v2, a2),
            TimeStampedPVCoordinates(AbsoluteDate.J2000_EPOCH.shiftedBy(1.0), p1, v1, a1).shiftedBy(-1.0),
            1.0e-15,
        )
        self.assertAlmostEqual(
            0.0,
            TimeStampedPVCoordinates.estimateVelocity(p1, p2, -1.0).subtract(Vector3D(-6, -0.6, -60)).getNorm(),
            delta=1.0e-15,
        )

    def test_to_string(self):
        pv = TimeStampedPVCoordinates(
            AbsoluteDate.J2000_EPOCH,
            Vector3D(1, 0.1, 10),
            Vector3D(-1, -0.1, -10),
            Vector3D(10, 1.0, 100),
        )
        self.assertEqual("{2000-01-01T11:58:55.816, P(1.0, 0.1, 10.0), V(-1.0, -0.1, -10.0), A(10.0, 1.0, 100.0)}", pv.toString())

    def _check_pv(self, expected, actual, epsilon):
        self.assertEqual(expected.getDate(), actual.getDate())
        self.assertAlmostEqual(expected.getPosition().getX(), actual.getPosition().getX(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getY(), actual.getPosition().getY(), delta=epsilon)
        self.assertAlmostEqual(expected.getPosition().getZ(), actual.getPosition().getZ(), delta=epsilon)
        self.assertAlmostEqual(expected.getVelocity().getX(), actual.getVelocity().getX(), delta=epsilon)
        self.assertAlmostEqual(expected.getVelocity().getY(), actual.getVelocity().getY(), delta=epsilon)
        self.assertAlmostEqual(expected.getVelocity().getZ(), actual.getVelocity().getZ(), delta=epsilon)
        self.assertAlmostEqual(expected.getAcceleration().getX(), actual.getAcceleration().getX(), delta=epsilon)
        self.assertAlmostEqual(expected.getAcceleration().getY(), actual.getAcceleration().getY(), delta=epsilon)
        self.assertAlmostEqual(expected.getAcceleration().getZ(), actual.getAcceleration().getZ(), delta=epsilon)


if __name__ == '__main__':
    unittest.main()
