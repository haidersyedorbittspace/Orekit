import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.files.sinex import AntennaKey  # noqa: E402


class AntennaKeyTest(unittest.TestCase):

    def setUp(self):
        self.key1 = AntennaKey("TRM59800.00", "SCIS", "51123")
        self.key2 = AntennaKey("AOAD/M_T", AntennaKey.OTHER_RADOME_CODE, AntennaKey.ANY_SERIAL_NUMBER)

    def test_getters(self):
        self.assertEqual("TRM59800.00",                self.key1.getName())
        self.assertEqual("SCIS",                       self.key1.getRadomeCode())
        self.assertEqual("51123",                      self.key1.getSerialNumber())
        self.assertEqual("AOAD/M_T",                   self.key2.getName())
        self.assertEqual(AntennaKey.OTHER_RADOME_CODE, self.key2.getRadomeCode())
        self.assertEqual(AntennaKey.ANY_SERIAL_NUMBER, self.key2.getSerialNumber())

    def test_equals(self):
        self.assertEqual(self.key1, self.key1)
        self.assertEqual(self.key2, self.key2)
        self.assertNotEqual(self.key1, self.key2)
        self.assertNotEqual(self.key1, self.key1.getName())

    def test_matching_candidates(self):
        self.assertEqual(4, self.key1.matchingCandidates().size())
        self.assertEqual(self.key1, self.key1.matchingCandidates().get(0))
        self.assertNotEqual(self.key1, self.key1.matchingCandidates().get(1))
        self.assertNotEqual(self.key1, self.key1.matchingCandidates().get(2))
        self.assertNotEqual(self.key1, self.key1.matchingCandidates().get(3))
        self.assertEqual(AntennaKey(self.key1.getName(), self.key1.getRadomeCode(), AntennaKey.ANY_SERIAL_NUMBER),
                         self.key1.matchingCandidates().get(1))
        self.assertEqual(AntennaKey(self.key1.getName(), AntennaKey.OTHER_RADOME_CODE, self.key1.getSerialNumber()),
                         self.key1.matchingCandidates().get(2))
        self.assertEqual(AntennaKey(self.key1.getName(), AntennaKey.OTHER_RADOME_CODE, AntennaKey.ANY_SERIAL_NUMBER),
                         self.key1.matchingCandidates().get(3))

        self.assertEqual(4, self.key2.matchingCandidates().size())
        self.assertEqual(self.key2, self.key2.matchingCandidates().get(0))
        self.assertEqual(self.key2, self.key2.matchingCandidates().get(1))
        self.assertEqual(self.key2, self.key2.matchingCandidates().get(2))
        self.assertEqual(self.key2, self.key2.matchingCandidates().get(3))

    def test_hashcode(self):
        self.assertEqual(1567968453, self.key1.hashCode())
        self.assertEqual( 659789169, self.key2.hashCode())


if __name__ == '__main__':
    unittest.main()
