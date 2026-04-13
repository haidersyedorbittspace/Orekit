"""Python translation of org.orekit.bodies.FieldTimeStampedGeodeticPointTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.bodies import (  # noqa: E402
    FieldGeodeticPoint,
    FieldTimeStampedGeodeticPoint,
    GeodeticPoint,
    TimeStampedGeodeticPoint,
)
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate  # noqa: E402


class FieldTimeStampedGeodeticPointTest(unittest.TestCase):

    def test_constructor_from_non_field(self):
        point = GeodeticPoint(1, 2, 3)
        field = Binary64Field.getInstance()
        date = AbsoluteDate.ARBITRARY_EPOCH

        field_point = FieldTimeStampedGeodeticPoint(field, TimeStampedGeodeticPoint(date, point))

        self.assertEqual(date, field_point.getDate().toAbsoluteDate())
        self.assertEqual(point, field_point.toGeodeticPoint())

    def test_equals(self):
        point = GeodeticPoint(1, 2, 3)
        field = Binary64Field.getInstance()
        date = AbsoluteDate.ARBITRARY_EPOCH

        field_point = FieldTimeStampedGeodeticPoint(FieldAbsoluteDate(field, date), FieldGeodeticPoint(field, point))

        self.assertNotEqual(field_point, point)
        self.assertEqual(
            field_point,
            FieldTimeStampedGeodeticPoint(
                field_point.getDate(),
                field_point.getLatitude(),
                field_point.getLongitude(),
                field_point.getAltitude(),
            ),
        )


if __name__ == '__main__':
    unittest.main()
