import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.utils import DataDictionary, DoubleArrayDictionary  # noqa: E402


class DataDictionaryTest(unittest.TestCase):

    def test_empty(self):
        self.assertTrue(DataDictionary().getData().isEmpty())

    def test_put_get(self):
        dictionary = DataDictionary()
        from jpype import JArray, JDouble  # noqa: E402
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        dictionary.put("string", "Lorem Ipsum")
        dictionary.put("int", 9)

        retrieved = dictionary.get("a")
        self.assertAlmostEqual(1.0, float(retrieved[0]), delta=1e-15)
        self.assertAlmostEqual(2.0, float(retrieved[1]), delta=1e-15)
        self.assertAlmostEqual(3.0, float(retrieved[2]), delta=1e-15)
        self.assertEqual("Lorem Ipsum", str(dictionary.get("string")))
        self.assertEqual(9, int(dictionary.get("int")))

    def test_get_not_existing(self):
        dictionary = DataDictionary()
        self.assertIsNone(dictionary.get("not-a-key"))

    def test_from_dictionary(self):
        original = DataDictionary()
        original.put("string", "Lorem Ipsum")
        copy = DataDictionary(original)
        self.assertEqual("Lorem Ipsum", str(copy.get("string")))

    def test_arrays_are_copied(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        original = JArray(JDouble)([1.0, 2.0, 3.0])
        dictionary.put("a", original)
        retrieved = dictionary.get("a")
        self.assertAlmostEqual(1.0, float(retrieved[0]), delta=1e-15)
        self.assertAlmostEqual(2.0, float(retrieved[1]), delta=1e-15)
        self.assertAlmostEqual(3.0, float(retrieved[2]), delta=1e-15)

    def test_increment(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        dictionary.getEntry("a").increment(JArray(JDouble)([2.0, 4.0, 8.0]))
        result = dictionary.get("a")
        self.assertAlmostEqual(3.0, float(result[0]), delta=1e-15)
        self.assertAlmostEqual(6.0, float(result[1]), delta=1e-15)
        self.assertAlmostEqual(11.0, float(result[2]), delta=1e-15)

    def test_scaled_increment(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        other = DoubleArrayDictionary()
        other.put("aDot", JArray(JDouble)([3.0, 2.0, 1.0]))
        dictionary.getEntry("a").scaledIncrement(2.0, other.getEntry("aDot"))
        result = dictionary.get("a")
        self.assertAlmostEqual(7.0, float(result[0]), delta=1e-15)
        self.assertAlmostEqual(6.0, float(result[1]), delta=1e-15)
        self.assertAlmostEqual(5.0, float(result[2]), delta=1e-15)

    def test_zero(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        dictionary.getEntry("a").zero()
        result = dictionary.get("a")
        self.assertAlmostEqual(0.0, float(result[0]), delta=1e-15)
        self.assertAlmostEqual(0.0, float(result[1]), delta=1e-15)
        self.assertAlmostEqual(0.0, float(result[2]), delta=1e-15)

    def test_data_management(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        dictionary.put("b", JArray(JDouble)([4.0]))
        dictionary.put("another", JArray(JDouble)([17.0]))

        self.assertEqual(3, dictionary.size())
        self.assertEqual("{a[3], b[1], another[1]}", str(dictionary.toString()))

        self.assertTrue(dictionary.remove("another"))
        self.assertEqual(2, dictionary.size())
        self.assertFalse(dictionary.remove("not-a-key"))
        self.assertEqual(2, dictionary.size())

        self.assertEqual("a", str(dictionary.getData().get(0).getKey()))
        self.assertEqual("b", str(dictionary.getData().get(1).getKey()))

        dictionary.clear()
        self.assertTrue(dictionary.getData().isEmpty())

    def test_replace(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        dictionary.put("toreplace", "Lorem Ipsum")
        dictionary.put("b", 9)
        self.assertEqual(3, dictionary.size())

        dictionary.put("toreplace", "replaced value")
        self.assertEqual(3, dictionary.size())

        result_a = dictionary.get("a")
        self.assertAlmostEqual(1.0, float(result_a[0]), delta=1e-15)
        self.assertEqual("replaced value", str(dictionary.get("toreplace")))
        self.assertEqual(9, int(dictionary.get("b")))

    def test_to_map(self):
        from jpype import JArray, JDouble  # noqa: E402
        dictionary = DataDictionary()
        dictionary.put("a", JArray(JDouble)([1.0, 2.0, 3.0]))
        dictionary.put("d", "Lorem Ipsum")
        dictionary.put("e", 9)
        self.assertEqual(3, dictionary.size())

        map_obj = dictionary.toMap()
        self.assertEqual(3, map_obj.size())

        self.assertEqual("Lorem Ipsum", str(dictionary.get("d")))
        self.assertEqual(9, int(dictionary.get("e")))

        dictionary.clear()
        self.assertEqual(0, dictionary.size())
        self.assertEqual(3, map_obj.size())


if __name__ == '__main__':
    unittest.main()
