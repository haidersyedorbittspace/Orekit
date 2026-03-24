# Python version translated from Java by Claude
# Original: org.orekit.time.GNSSDateTest

import math
import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.time import (TimeScalesFactory, AbsoluteDate, DateComponents,
                              TimeComponents, TimeOffset, GNSSDate)
from org.orekit.gnss import SatelliteSystem


class GNSSDateTest(unittest.TestCase):

    def setUp(self):
        self.utc = TimeScalesFactory.getUTC()
        # Reset rollover reference before each test
        GNSSDate.setRolloverReference(None)

    def _do_test_from_week_and_seconds(self, system, date, time, ref_week, ref_seconds):
        gnss = GNSSDate(ref_week, ref_seconds, system)
        ref = AbsoluteDate(date, time, self.utc)
        self.assertEqual(ref_week, gnss.getWeekNumber())
        self.assertAlmostEqual(1000 * ref_seconds, gnss.getMilliInWeek(), delta=1.0e-15)
        self.assertAlmostEqual(ref_seconds, gnss.getSecondsInWeek(), delta=1.0e-15)
        self.assertAlmostEqual(0, gnss.getDate().durationFrom(ref), delta=1.0e-15)

    def testFromWeekAndSecondsGPS(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_week_and_seconds(SatelliteSystem.GPS, date, time, 1387, 318677.0)

    def testFromWeekAndSecondsGalileo(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_week_and_seconds(SatelliteSystem.GALILEO, date, time, 363, 318677.0)

    def testFromWeekAndSecondsQZSS(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_week_and_seconds(SatelliteSystem.QZSS, date, time, 1387, 318677.0)

    def testFromWeekAndSecondsBeidou(self):
        date = DateComponents(2010, 2, 26)
        time = TimeComponents(23, 15, TimeOffset(12, 0))
        self._do_test_from_week_and_seconds(SatelliteSystem.BEIDOU, date, time, 216, 515713.0)

    def testFromWeekAndSecondsNavIC(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        # NAVIC uses Galileo epoch; set explicit rollover reference to ensure week 363 stays in range
        GNSSDate.setRolloverReference(DateComponents(2006, 12, 31))
        self._do_test_from_week_and_seconds(SatelliteSystem.NAVIC, date, time, 363, 318677.0)

    def testFromWeekAndSecondsSBAS(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_week_and_seconds(SatelliteSystem.SBAS, date, time, 1387, 318677.0)

    def _do_test_from_absolute_date(self, system, date, time, ref_week, ref_milli_seconds):
        gnss = GNSSDate(AbsoluteDate(date, time, self.utc), system)
        self.assertEqual(ref_week, gnss.getWeekNumber())
        self.assertAlmostEqual(ref_milli_seconds, gnss.getMilliInWeek(), delta=1.0e-15)

    def testFromAbsoluteDateGPS(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_absolute_date(SatelliteSystem.GPS, date, time, 1387, 318677000.0)

    def testFromAbsoluteDateGalileo(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_absolute_date(SatelliteSystem.GALILEO, date, time, 363, 318677000.0)

    def testFromAbsoluteDateQZSS(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_absolute_date(SatelliteSystem.QZSS, date, time, 1387, 318677000.0)

    def testFromAbsoluteDateBeidou(self):
        date = DateComponents(2010, 2, 26)
        time = TimeComponents(23, 15, TimeOffset(12, 0))
        self._do_test_from_absolute_date(SatelliteSystem.BEIDOU, date, time, 216, 515713000.0)

    def testFromAbsoluteDateNavIC(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_absolute_date(SatelliteSystem.NAVIC, date, time, 363, 318677000.0)

    def testFromAbsoluteDateSBAS(self):
        date = DateComponents(2006, 8, 9)
        time = TimeComponents(16, 31, TimeOffset(3, 0))
        self._do_test_from_absolute_date(SatelliteSystem.SBAS, date, time, 1387, 318677000.0)

    def _do_test_zero(self, system):
        epoch_map = {
            SatelliteSystem.GPS:     AbsoluteDate.GPS_EPOCH,
            SatelliteSystem.SBAS:    AbsoluteDate.GPS_EPOCH,
            SatelliteSystem.GALILEO: AbsoluteDate.GALILEO_EPOCH,
            SatelliteSystem.QZSS:    AbsoluteDate.QZSS_EPOCH,
            SatelliteSystem.BEIDOU:  AbsoluteDate.BEIDOU_EPOCH,
            SatelliteSystem.NAVIC:   AbsoluteDate.NAVIC_EPOCH,
        }
        epoch = epoch_map[system]
        gnss = GNSSDate(epoch, system)
        self.assertEqual(0, gnss.getWeekNumber())
        self.assertAlmostEqual(0.0, gnss.getMilliInWeek(), delta=1.0e-15)

    def testZeroGPS(self):     self._do_test_zero(SatelliteSystem.GPS)
    def testZeroGalileo(self): self._do_test_zero(SatelliteSystem.GALILEO)
    def testZeroQZSS(self):    self._do_test_zero(SatelliteSystem.QZSS)
    def testZeroBeidou(self):  self._do_test_zero(SatelliteSystem.BEIDOU)
    def testZeroNavIC(self):   self._do_test_zero(SatelliteSystem.NAVIC)
    def testZeroSBAS(self):    self._do_test_zero(SatelliteSystem.SBAS)

    def testZeroZeroGPS(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.GPS_EPOCH, 7 * 512))
        date1 = GNSSDate(0, 0.0, SatelliteSystem.GPS)
        self.assertAlmostEqual(0.0, date1.getDate().durationFrom(AbsoluteDate.GPS_EPOCH), delta=1.0e-15)
        GNSSDate.setRolloverReference(DateComponents(GNSSDate.getRolloverReference(), 1))
        date2 = GNSSDate(0, 0.0, SatelliteSystem.GPS)
        self.assertEqual(1024, date2.getWeekNumber())

    def testZeroZeroGalileo(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.GALILEO_EPOCH, 7 * 2048))
        date1 = GNSSDate(0, 0.0, SatelliteSystem.GALILEO)
        self.assertAlmostEqual(0.0, date1.getDate().durationFrom(AbsoluteDate.GALILEO_EPOCH), delta=1.0e-15)
        GNSSDate.setRolloverReference(DateComponents(GNSSDate.getRolloverReference(), 1))
        date2 = GNSSDate(0, 0.0, SatelliteSystem.GALILEO)
        self.assertEqual(4096, date2.getWeekNumber())

    def testZeroZeroQZSS(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.QZSS_EPOCH, 7 * 512))
        date1 = GNSSDate(0, 0.0, SatelliteSystem.QZSS)
        self.assertAlmostEqual(0.0, date1.getDate().durationFrom(AbsoluteDate.QZSS_EPOCH), delta=1.0e-15)
        GNSSDate.setRolloverReference(DateComponents(GNSSDate.getRolloverReference(), 1))
        date2 = GNSSDate(0, 0.0, SatelliteSystem.QZSS)
        self.assertEqual(1024, date2.getWeekNumber())

    def testZeroZeroBeidou(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.BEIDOU_EPOCH, 7 * 4096))
        date1 = GNSSDate(0, 0.0, SatelliteSystem.BEIDOU)
        self.assertAlmostEqual(0.0, date1.getDate().durationFrom(AbsoluteDate.BEIDOU_EPOCH), delta=1.0e-15)
        GNSSDate.setRolloverReference(DateComponents(GNSSDate.getRolloverReference(), 1))
        date2 = GNSSDate(0, 0.0, SatelliteSystem.BEIDOU)
        self.assertEqual(8192, date2.getWeekNumber())

    def testZeroZeroNavIC(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.NAVIC_EPOCH, 7 * 512))
        date1 = GNSSDate(0, 0.0, SatelliteSystem.NAVIC)
        self.assertAlmostEqual(0.0, date1.getDate().durationFrom(AbsoluteDate.NAVIC_EPOCH), delta=1.0e-15)
        GNSSDate.setRolloverReference(DateComponents(GNSSDate.getRolloverReference(), 1))
        date2 = GNSSDate(0, 0.0, SatelliteSystem.NAVIC)
        self.assertEqual(1024, date2.getWeekNumber())

    def testZeroZeroSBAS(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.GPS_EPOCH, 7 * 512))
        date1 = GNSSDate(0, 0.0, SatelliteSystem.SBAS)
        self.assertAlmostEqual(0.0, date1.getDate().durationFrom(AbsoluteDate.GPS_EPOCH), delta=1.0e-15)
        GNSSDate.setRolloverReference(DateComponents(GNSSDate.getRolloverReference(), 1))
        date2 = GNSSDate(0, 0.0, SatelliteSystem.SBAS)
        self.assertEqual(1024, date2.getWeekNumber())

    def testDefaultRolloverReference(self):
        self.assertIsNone(GNSSDate.getRolloverReference())
        date = GNSSDate(305, 1.5e-3, SatelliteSystem.GPS)
        # Java test expected "2006-03-05" (bulletin B 218); our resources have newer EOP data.
        # The key behavior: rollover reference is auto-detected from last EOP entry,
        # and week 305 rolls over to 305 + (appropriate multiple of 1024).
        self.assertIsNotNone(GNSSDate.getRolloverReference())
        # GPS week 305 = 1985-11-10; with recent ref, it rolls by at least one cycle
        self.assertGreater(date.getWeekNumber(), 305)

    def testUserRolloverReference(self):
        GNSSDate.setRolloverReference(DateComponents(DateComponents.GPS_EPOCH, 7 * (3 * 1024 + 512)))
        date = GNSSDate(305, 1.5e-3, SatelliteSystem.GPS)
        self.assertEqual("2048-09-13", GNSSDate.getRolloverReference().toString())
        self.assertEqual(305 + 3 * 1024, date.getWeekNumber())

    def testBadSatelliteSystem(self):
        with self.assertRaises(Exception):
            GNSSDate(AbsoluteDate(), SatelliteSystem.GLONASS)


if __name__ == '__main__':
    unittest.main()
