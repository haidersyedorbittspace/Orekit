import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from java.time import Duration  # noqa: E402
from org.orekit.errors import OrekitIllegalArgumentException  # noqa: E402
from org.orekit.files.iirv.terms import DayOfYearTerm, VectorEpochTerm  # noqa: E402
from org.orekit.time import (  # noqa: E402
    AbsoluteDate, DateComponents, TimeComponents, TimeScalesFactory)


class IIRVTimeTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.utc = TimeScalesFactory.getUTC()
        self.test_time_components = TimeComponents(17, 1, 22.231)

    def test_day_of_year_term(self):
        utc = TimeScalesFactory.getUTC()
        test_day = 344
        year = 2024

        doy_term = DayOfYearTerm(test_day)
        absolute_date = AbsoluteDate(year, 12, 9, utc)

        self.assertEqual(doy_term, DayOfYearTerm(absolute_date, self.utc))
        self.assertEqual(doy_term, DayOfYearTerm("344"))

        day_leap = DayOfYearTerm("366")
        dec31 = day_leap.getDateComponents(2024)
        self.assertEqual(31, dec31.getDay())
        self.assertEqual(12, dec31.getMonth())
        self.assertEqual(366, dec31.getDayOfYear())

        with self.assertRaises(OrekitIllegalArgumentException):
            DayOfYearTerm("366").getDateComponents(2023)

        with self.assertRaises(OrekitIllegalArgumentException):
            DayOfYearTerm("377").getDateComponents(2023)

        with self.assertRaises(OrekitIllegalArgumentException):
            DayOfYearTerm("2.2")

    def test_vector_epoch_term(self):
        vector_epoch = VectorEpochTerm(self.test_time_components)
        vector_epoch_from_str = VectorEpochTerm(vector_epoch.toEncodedString())

        absolute_date = AbsoluteDate(DateComponents.J2000_EPOCH, self.test_time_components,
                                     TimeScalesFactory.getUTC())
        vector_epoch_from_date = VectorEpochTerm(absolute_date, self.utc)

        self.assertEqual(vector_epoch, vector_epoch_from_str)
        self.assertEqual(vector_epoch, vector_epoch_from_date)
        self.assertEqual("170122231", vector_epoch.toEncodedString())
        self.assertEqual("17", vector_epoch.hh())
        self.assertEqual("01", vector_epoch.mm())
        self.assertEqual("22", vector_epoch.ss())
        self.assertEqual(vector_epoch.toEncodedString(), vector_epoch_from_str.toEncodedString())

    def test_time_rounding(self):
        epoch_ms  = VectorEpochTerm(self.test_time_components)
        self._verify_round_up_and_down(epoch_ms,  "170122231", "170122232")

        epoch_sec = VectorEpochTerm("170102999")
        self._verify_round_up_and_down(epoch_sec, "170102999", "170103000")

        epoch_min = VectorEpochTerm("170159999")
        self._verify_round_up_and_down(epoch_min, "170159999", "170200000")

        epoch_hr  = VectorEpochTerm("175959999")
        self._verify_round_up_and_down(epoch_hr,  "175959999", "180000000")

        epoch_day = VectorEpochTerm("235959999")
        self._verify_round_up_and_down(epoch_day, "235959999", "000000000")

    def _verify_round_up_and_down(self, original_epoch, rounded_down, rounded_up):
        absolute_date = AbsoluteDate(DateComponents.J2000_EPOCH, original_epoch.value(),
                                     TimeScalesFactory.getUTC())
        instant = absolute_date.toInstant(TimeScalesFactory.getTimeScales())

        date_round_down = AbsoluteDate(instant.plus(Duration.ofNanos(400000)))
        epoch_round_down = VectorEpochTerm(date_round_down, self.utc)
        self.assertEqual(VectorEpochTerm(rounded_down), epoch_round_down)
        self.assertEqual(VectorEpochTerm(rounded_down), original_epoch)

        date_round_up = AbsoluteDate(instant.plus(Duration.ofNanos(600000)))
        epoch_round_up = VectorEpochTerm(date_round_up, self.utc)
        self.assertEqual(VectorEpochTerm(rounded_up), epoch_round_up)


if __name__ == '__main__':
    unittest.main()
