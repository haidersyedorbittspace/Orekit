# Python version translated from Java by Claude
# Original: org.orekit.utils.DoubleArrayDictionaryTest

import unittest

from orekit_jpype import initVM, JArray, JDouble
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.utils import DoubleArrayDictionary  # noqa: E402


def to_list(java_double_array):
    return [float(x) for x in java_double_array]


class DoubleArrayDictionaryTest(unittest.TestCase):

    def _assert_array_equals(self, expected, actual, delta=1e-15):
        actual_list = to_list(actual)
        self.assertEqual(len(expected), len(actual_list))
        for e, a in zip(expected, actual_list):
            self.assertAlmostEqual(e, a, delta=delta)

    def test_empty(self):
        self.assertTrue(DoubleArrayDictionary().getData().isEmpty())

    def test_put_get(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a",       [1.0, 2.0, 3.0])
        dictionary.put("b",       [4.0])
        dictionary.put("another", [17.0])

        self._assert_array_equals([1.0, 2.0, 3.0], dictionary.get("a"))
        self._assert_array_equals([17.0],          dictionary.get("another"))
        self._assert_array_equals([4.0],           dictionary.get("b"))
        self.assertIsNone(dictionary.get("not-a-key"))

    def test_from_dictionary(self):
        original = DoubleArrayDictionary()
        original.put("a",       [1.0, 2.0, 3.0])
        original.put("b",       [4.0])
        original.put("another", [17.0])

        copy = DoubleArrayDictionary(original)

        self._assert_array_equals([1.0, 2.0, 3.0], copy.get("a"))
        self._assert_array_equals([17.0],          copy.get("another"))
        self._assert_array_equals([4.0],           copy.get("b"))
        self.assertIsNone(copy.get("not-a-key"))

    def test_from_map(self):
        from java.util import HashMap  # noqa: E402
        map_ = HashMap()
        map_.put("a",       JArray(JDouble)([1.0, 2.0, 3.0]))
        map_.put("b",       JArray(JDouble)([4.0]))
        map_.put("another", JArray(JDouble)([17.0]))

        dictionary = DoubleArrayDictionary(map_)

        self._assert_array_equals([1.0, 2.0, 3.0], dictionary.get("a"))
        self._assert_array_equals([17.0],          dictionary.get("another"))
        self._assert_array_equals([4.0],           dictionary.get("b"))
        self.assertIsNone(dictionary.get("not-a-key"))

    def test_arrays_are_copied(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a", [1.0, 2.0, 3.0])
        retrieved = dictionary.get("a")
        self._assert_array_equals([1.0, 2.0, 3.0], retrieved)
        # Verify copy: modify the retrieved array and re-fetch
        retrieved[0] = 99.0
        refetched = dictionary.get("a")
        self._assert_array_equals([1.0, 2.0, 3.0], refetched)

    def test_increment(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a", [1.0, 2.0, 3.0])
        dictionary.getEntry("a").increment([2.0, 4.0, 8.0])
        self._assert_array_equals([3.0, 6.0, 11.0], dictionary.get("a"))

    def test_scaled_increment(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a", [1.0, 2.0, 3.0])
        other = DoubleArrayDictionary()
        other.put("aDot", [3.0, 2.0, 1.0])
        dictionary.getEntry("a").scaledIncrement(2.0, other.getEntry("aDot"))
        self._assert_array_equals([7.0, 6.0, 5.0], dictionary.get("a"))

    def test_zero(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a", [1.0, 2.0, 3.0])
        dictionary.getEntry("a").zero()
        self._assert_array_equals([0.0, 0.0, 0.0], dictionary.get("a"))

    def test_size(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a", [1.0, 2.0, 3.0])
        self.assertEqual(3, dictionary.getEntry("a").size())

    def test_data_management(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a",       [1.0, 2.0, 3.0])
        dictionary.put("b",       [4.0])
        dictionary.put("another", [17.0])

        self.assertEqual(3, dictionary.size())
        self.assertEqual("{a[3], b[1], another[1]}", dictionary.toString())

        self.assertTrue(dictionary.remove("another"))
        self.assertEqual(2, dictionary.size())
        self.assertFalse(dictionary.remove("not-a-key"))
        self.assertEqual(2, dictionary.size())

        self.assertEqual("a", dictionary.getData().get(0).getKey())
        self.assertEqual("b", dictionary.getData().get(1).getKey())

        dictionary.clear()
        self.assertTrue(dictionary.getData().isEmpty())

    def test_replace(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a",       [1.0, 2.0, 3.0])
        dictionary.put("b",       [4.0])
        dictionary.put("another", [17.0])
        self.assertEqual(3, dictionary.size())

        dictionary.put("b", [-1.0, -1.0])
        self.assertEqual(3, dictionary.size())

        self._assert_array_equals([1.0, 2.0, 3.0], dictionary.get("a"))
        self._assert_array_equals([17.0],          dictionary.get("another"))
        self._assert_array_equals([-1.0, -1.0],    dictionary.get("b"))
        self.assertEqual("a",       dictionary.getData().get(0).getKey())
        self.assertEqual("another", dictionary.getData().get(1).getKey())
        self.assertEqual("b",       dictionary.getData().get(2).getKey())

    def test_put_all_map(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a",       [1.0, 2.0, 3.0])
        dictionary.put("b",       [4.0])
        dictionary.put("another", [17.0])
        self.assertEqual(3, dictionary.size())

        from java.util import HashMap  # noqa: E402
        map_ = HashMap()
        map_.put("f", JArray(JDouble)([12.0]))
        map_.put("g", JArray(JDouble)([-12.0]))
        map_.put("b", JArray(JDouble)([19.0]))

        dictionary.putAll(map_)
        self.assertEqual(5, dictionary.size())

        self._assert_array_equals([1.0, 2.0, 3.0], dictionary.get("a"))
        self._assert_array_equals([19.0],          dictionary.get("b"))
        self._assert_array_equals([17.0],          dictionary.get("another"))
        self._assert_array_equals([12.0],          dictionary.get("f"))
        self._assert_array_equals([-12.0],         dictionary.get("g"))

    def test_put_all_dictionary(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a",       [1.0, 2.0, 3.0])
        dictionary.put("b",       [4.0])
        dictionary.put("another", [17.0])
        self.assertEqual(3, dictionary.size())

        other = DoubleArrayDictionary()
        other.put("f", [12.0])
        other.put("g", [-12.0])
        other.put("b", [19.0])

        dictionary.putAll(other)
        self.assertEqual(5, dictionary.size())

        self._assert_array_equals([1.0, 2.0, 3.0], dictionary.get("a"))
        self._assert_array_equals([19.0],          dictionary.get("b"))
        self._assert_array_equals([17.0],          dictionary.get("another"))
        self._assert_array_equals([12.0],          dictionary.get("f"))
        self._assert_array_equals([-12.0],         dictionary.get("g"))

    def test_to_map(self):
        dictionary = DoubleArrayDictionary()
        dictionary.put("a",       [1.0, 2.0, 3.0])
        dictionary.put("b",       [4.0])
        dictionary.put("another", [17.0])
        self.assertEqual(3, dictionary.size())

        map_ = dictionary.toMap()
        self.assertEqual(3, map_.size())

        self._assert_array_equals([1.0, 2.0, 3.0], map_.get("a"))
        self._assert_array_equals([4.0],           map_.get("b"))
        self._assert_array_equals([17.0],          map_.get("another"))

        dictionary.clear()
        self.assertEqual(0, dictionary.size())
        self.assertEqual(3, map_.size())
        map_.put("z", JArray(JDouble)([]))
        self.assertEqual(4, map_.size())
        self.assertEqual(0, dictionary.size())


if __name__ == '__main__':
    unittest.main()
