# Python version translated from Java by Claude
# Original: org.orekit.utils.AccurateFormatterTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.utils import AccurateFormatter  # noqa: E402


class AccurateFormatterTest(unittest.TestCase):

    def test_number_static(self):
        self.assertEqual("4.940656E-318",          AccurateFormatter.format(4.940656E-318))
        self.assertEqual("1.18575755E-316",        AccurateFormatter.format(1.18575755E-316))
        self.assertEqual("2.989102097996E-312",    AccurateFormatter.format(2.989102097996E-312))
        self.assertEqual("9.0608011534336E15",     AccurateFormatter.format(9.0608011534336E15))
        self.assertEqual("4.708356024711512E18",   AccurateFormatter.format(4.708356024711512E18))
        self.assertEqual("9.409340012568248E18",   AccurateFormatter.format(9.409340012568248E18))
        self.assertEqual("1.8531501765868567E21",  AccurateFormatter.format(1.8531501765868567E21))
        self.assertEqual("-3.347727380279489E33",  AccurateFormatter.format(-3.347727380279489E33))
        self.assertEqual("-6.9741824662760956E19", AccurateFormatter.format(-6.9741824662760956E19))
        self.assertEqual("4.3816050601147837E18",  AccurateFormatter.format(4.3816050601147837E18))

    def test_date_non_truncated_static(self):
        self.assertEqual("2021-03-26T09:45:32.4576",
                         AccurateFormatter.format(2021, 3, 26, 9, 45, 32.4576))
        self.assertEqual("2021-03-26T09:45:00.00000000000001",
                         AccurateFormatter.format(2021, 3, 26, 9, 45, 1.0e-14))

    def test_date_truncated_static(self):
        self.assertEqual("2021-03-26T09:45:00.0",
                         AccurateFormatter.format(2021, 3, 26, 9, 45, 1.0e-16))

    def test_number(self):
        formatter = AccurateFormatter()
        self.assertEqual("4.940656E-318",          formatter.toString(4.940656E-318))
        self.assertEqual("1.18575755E-316",        formatter.toString(1.18575755E-316))
        self.assertEqual("2.989102097996E-312",    formatter.toString(2.989102097996E-312))
        self.assertEqual("9.0608011534336E15",     formatter.toString(9.0608011534336E15))
        self.assertEqual("4.708356024711512E18",   formatter.toString(4.708356024711512E18))
        self.assertEqual("9.409340012568248E18",   formatter.toString(9.409340012568248E18))
        self.assertEqual("1.8531501765868567E21",  formatter.toString(1.8531501765868567E21))
        self.assertEqual("-3.347727380279489E33",  formatter.toString(-3.347727380279489E33))
        self.assertEqual("-6.9741824662760956E19", formatter.toString(-6.9741824662760956E19))
        self.assertEqual("4.3816050601147837E18",  formatter.toString(4.3816050601147837E18))

    def test_date_non_truncated(self):
        formatter = AccurateFormatter()
        self.assertEqual("2021-03-26T09:45:32.4576",
                         formatter.toString(2021, 3, 26, 9, 45, 32.4576))
        self.assertEqual("2021-03-26T09:45:00.00000000000001",
                         formatter.toString(2021, 3, 26, 9, 45, 1.0e-14))

    def test_date_truncated(self):
        formatter = AccurateFormatter()
        self.assertEqual("2021-03-26T09:45:00.0",
                         formatter.toString(2021, 3, 26, 9, 45, 1.0e-16))

    def test_invalid_edge_cases(self):
        formatter = AccurateFormatter()
        self.assertEqual("2021-03-26T09:45:59.99999999999999",
                         formatter.toString(2021, 3, 26, 9, 45, math.nextafter(60.0, float('-inf'))))
        self.assertEqual("20210-300-260T900:450:600.0",
                         formatter.toString(20210, 300, 260, 900, 450, 600.0))
        self.assertEqual("-2021--3--26T-9:-45:00.0",
                         formatter.toString(-2021, -3, -26, -9, -45, -1.0))


if __name__ == '__main__':
    unittest.main()
