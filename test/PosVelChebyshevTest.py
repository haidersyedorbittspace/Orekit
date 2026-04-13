"""Python translation of org.orekit.bodies.PosVelChebyshevTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JClass, JDouble  # noqa: E402
from java.lang import Double  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.analysis.differentiation import Gradient, GradientField, UnivariateDerivative2  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate, TimeScalesFactory  # noqa: E402

PosVelChebyshev = JClass("org.orekit.bodies.PosVelChebyshev")


class PosVelChebyshevTest(unittest.TestCase):

    DURATION = 10.0

    def setUp(self):
        setup_orekit_curdir("resources/regular-data/de405-ephemerides")

    def test_get_position(self):
        chebyshev = self._create_polynomial()
        date = chebyshev.getDate().shiftedBy(self.DURATION / 2.0)
        actual = self._get_position(chebyshev, date).toArray()
        expected = self._get_pva(chebyshev, date).getPosition().toArray()
        for i in range(len(expected)):
            self.assertEqual(expected[i], actual[i])

    def test_field_get_position_with_gradient(self):
        chebyshev = self._create_polynomial()
        date = chebyshev.getDate().shiftedBy(self.DURATION / 2.0)
        field = GradientField.getField(1)
        variable = Gradient.variable(1, 0, 0.0)
        field_date = FieldAbsoluteDate(field, date).shiftedBy(variable)
        actual = self._get_position(chebyshev, field_date).toArray()
        expected = self._get_pva(chebyshev, field_date).getPosition().toArray()
        for i in range(len(expected)):
            self.assertEqual(expected[i], actual[i])

    def test_field_with_gradient_versus_non_field(self):
        chebyshev = self._create_polynomial()
        date = chebyshev.getDate().shiftedBy(self.DURATION / 2.0)
        field = GradientField.getField(1)
        variable = Gradient.variable(1, 0, 0.0)
        field_date = FieldAbsoluteDate(field, date).shiftedBy(variable)
        field_pv = self._get_pva(chebyshev, field_date)
        expected = self._get_pva(chebyshev, field_date.toAbsoluteDate())
        actual = field_pv.toPVCoordinates()
        self.assertEqual(expected.getPosition(), actual.getPosition())
        self.assertEqual(expected.getVelocity(), actual.getVelocity())
        self.assertEqual(expected.getAcceleration(), actual.getAcceleration())

    def test_velocity_and_acceleration_are_derivatives_of_position(self):
        chebyshev = self._create_polynomial()
        date = chebyshev.getDate().shiftedBy(self.DURATION / 2.0)
        variable = UnivariateDerivative2(0.0, 1.0, 0.0)
        field_date = FieldAbsoluteDate(variable.getField(), date).shiftedBy(variable)
        field_pv = self._get_pva(chebyshev, field_date)
        expected = self._get_pva(chebyshev, field_date.toAbsoluteDate())
        field_position = field_pv.getPosition()
        tolerance = 1.0e-15
        self.assertAlmostEqual(expected.getVelocity().getX(), field_position.getX().getDerivative(1), delta=tolerance)
        self.assertAlmostEqual(expected.getVelocity().getY(), field_position.getY().getDerivative(1), delta=tolerance)
        self.assertAlmostEqual(expected.getVelocity().getZ(), field_position.getZ().getDerivative(1), delta=tolerance)
        self.assertAlmostEqual(expected.getAcceleration().getX(), field_position.getX().getDerivative(2), delta=tolerance)
        self.assertAlmostEqual(expected.getAcceleration().getY(), field_position.getY().getDerivative(2), delta=tolerance)
        self.assertAlmostEqual(expected.getAcceleration().getZ(), field_position.getZ().getDerivative(2), delta=tolerance)

    def _create_polynomial(self):
        coeffs = JArray(JDouble)([1.0] * 10)
        constructor = PosVelChebyshev.class_.getDeclaredConstructor(
            AbsoluteDate.class_,
            JClass("org.orekit.time.TimeScale").class_,
            Double.TYPE,
            JArray(JDouble).class_,
            JArray(JDouble).class_,
            JArray(JDouble).class_,
        )
        constructor.setAccessible(True)
        return constructor.newInstance(AbsoluteDate.ARBITRARY_EPOCH, TimeScalesFactory.getTAI(), self.DURATION, coeffs, coeffs, coeffs)

    def _get_position(self, chebyshev, date):
        method = chebyshev.getClass().getDeclaredMethod("getPosition", date.getClass())
        method.setAccessible(True)
        return method.invoke(chebyshev, date)

    def _get_pva(self, chebyshev, date):
        method = chebyshev.getClass().getDeclaredMethod("getPositionVelocityAcceleration", date.getClass())
        method.setAccessible(True)
        return method.invoke(chebyshev, date)


if __name__ == "__main__":
    unittest.main()
