import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.geometry.euclidean.threed import RotationOrder  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.files.ccsds.ndm.adm.apm import Euler  # noqa: E402


class EulerTest(unittest.TestCase):

    def test_issue1453(self):
        euler = Euler()

        with self.assertRaises(OrekitException):
            euler.validate(1)
        with self.assertRaises(OrekitException):
            euler.validate(2)

        euler.setIndexedRotationAngle(0, 10)
        euler.setIndexedRotationAngle(1, 11)
        euler.setIndexedRotationAngle(2, 12)

        with self.assertRaises(OrekitException):
            euler.validate(1)
        with self.assertRaises(OrekitException):
            euler.validate(2)

        euler.setEulerRotSeq(RotationOrder.XYZ)
        euler.setIndexedRotationRate(0, float('nan'))
        euler.setIndexedRotationRate(1, -2)
        euler.setIndexedRotationRate(2, -3)

        euler.setLabeledRotationRate('A', 1)
        euler.setLabeledRotationRate('X', 4)
        euler.setLabeledRotationRate('X', 5)

        rates = euler.getRotationRates()
        self.assertEqual(4,  rates[0])
        self.assertEqual(-2, rates[1])
        self.assertEqual(-3, rates[2])


if __name__ == '__main__':
    unittest.main()
