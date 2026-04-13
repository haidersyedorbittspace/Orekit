"""Python translation of org.orekit.attitudes.TargetProviderTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.complex import Complex, ComplexField  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import FieldVector3D, Vector3D  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import PVCoordinates, TimeStampedFieldPVCoordinates, TimeStampedPVCoordinates  # noqa: E402


class _TestTargetProvider:
    def getTargetDirection(self, sun, earth, pv, frame):
        if isinstance(pv, TimeStampedPVCoordinates):
            return pv.getPosition()
        return FieldVector3D(pv.getDate().getField(), pv.getPosition().toVector3D())


class TargetProviderTest(unittest.TestCase):

    def test_get_target_direction(self):
        provider = _TestTargetProvider()
        pv_coordinates = TimeStampedPVCoordinates(AbsoluteDate.ARBITRARY_EPOCH, PVCoordinates())
        target_vector = provider.getTargetDirection(None, None, pv_coordinates, None)
        expected_vector = pv_coordinates.getPosition()
        self.assertEqual(expected_vector, target_vector)

    def test_field_get_target_direction(self):
        provider = _TestTargetProvider()
        pv_coordinates = TimeStampedPVCoordinates(AbsoluteDate.ARBITRARY_EPOCH, PVCoordinates())
        field_pv_coordinates = TimeStampedFieldPVCoordinates(ComplexField.getInstance(), pv_coordinates)
        target_vector = provider.getTargetDirection(None, None, field_pv_coordinates, None)
        expected_vector = FieldVector3D(ComplexField.getInstance(), pv_coordinates.getPosition())
        self.assertEqual(expected_vector, target_vector)


if __name__ == "__main__":
    unittest.main()
