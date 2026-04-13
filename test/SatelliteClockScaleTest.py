"""Python translation of org.orekit.time.SatelliteClockScaleTest by Codex."""

import unittest

from jpype.types import JLong
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.random import Well19937a  # noqa: E402
from org.hipparchus.util import Binary64  # noqa: E402
from org.orekit.time import (  # noqa: E402
    AbsoluteDate,
    DateTimeComponents,
    FieldAbsoluteDate,
    SatelliteClockScale,
    TimeComponents,
    TimeScalesFactory,
)


class SatelliteClockScaleTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.utc = TimeScalesFactory.getUTC()
        self.dtc = DateTimeComponents(1990, 6, 23, 11, 30, 45.756)
        self.epoch = AbsoluteDate(self.dtc, self.utc)

    def test_zero_at_epoch(self):
        offset = 0.0
        drift = 0.001
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, offset, drift)
        self.assertEqual("SCLK", sclk.toString())
        self.assertAlmostEqual(-25.0, sclk.offsetFromTAI(self.epoch).toDouble(), delta=1.0e-12)
        self.assertAlmostEqual(-24.0, sclk.offsetFromTAI(self.epoch.shiftedBy(1000)).toDouble(), delta=1.0e-12)

    def test_non_zero_at_epoch(self):
        offset = 325.0
        drift = 0.002
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, offset, drift)
        self.assertEqual("SCLK", sclk.toString())
        self.assertAlmostEqual(300.0, sclk.offsetFromTAI(self.epoch).toDouble(), delta=1.0e-12)
        self.assertAlmostEqual(302.0, sclk.offsetFromTAI(self.epoch.shiftedBy(1000)).toDouble(), delta=1.0e-12)

    def test_field(self):
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, 0.0, 0.001)
        date = FieldAbsoluteDate(self.epoch, Binary64(1000.0))
        self.assertAlmostEqual(-24.0, sclk.offsetFromTAI(date).getReal(), delta=1.0e-12)

    def test_parse_epoch(self):
        offset = 325.0
        drift = 10.002
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, offset, drift)
        date = AbsoluteDate(
            self.dtc.getDate(),
            TimeComponents(self.dtc.getTime().getSecondsInUTCDay() + offset),
            sclk,
        )
        self.assertAlmostEqual(0.0, date.durationFrom(self.epoch), delta=2.0e-12)

    def test_parse(self):
        offset = 325.0
        drift = 10.002
        shift = 2343.426
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, offset, drift)
        date = AbsoluteDate(
            self.dtc.getDate(),
            TimeComponents(self.dtc.getTime().getSecondsInUTCDay() + offset + shift),
            sclk,
        )
        self.assertAlmostEqual(shift / (1 + drift), date.durationFrom(self.epoch), delta=2.0e-12)

    def test_symmetry_drift(self):
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, 325.0, 10.002)
        dt = -1000.0
        while dt < 1000:
            ref = self.epoch.shiftedBy(dt)
            rebuilt = AbsoluteDate(ref.getComponents(sclk), sclk)
            self.assertAlmostEqual(0.0, rebuilt.durationFrom(ref), delta=6.0e-12)
            dt += 0.01

    def test_count_symmetry(self):
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, 325.0, 10.002)
        count = -1000.0
        while count < 1000:
            rebuilt = sclk.countAtDate(sclk.dateAtCount(count))
            self.assertAlmostEqual(count, rebuilt, delta=2.0e-13)
            count += 0.01

    def test_count(self):
        offset = 325.0
        drift = 10.002
        sclk = SatelliteClockScale("SCLK", self.epoch, self.utc, offset, drift)
        self.assertAlmostEqual(0.0, sclk.dateAtCount(offset).durationFrom(self.epoch), delta=1.0e-15)
        self.assertAlmostEqual(offset, sclk.countAtDate(self.epoch), delta=1.0e-15)
        seed = 0xc7607abceb6835bd
        if seed >= 1 << 63:
            seed -= 1 << 64
        random = Well19937a(JLong(seed))
        previous = self.epoch
        for _ in range(100):
            current = self.epoch.shiftedBy((random.nextDouble() * 10000) - 5000)
            delta_t = current.durationFrom(previous)
            delta_count = sclk.countAtDate(current) - sclk.countAtDate(previous)
            self.assertAlmostEqual(drift, delta_count / delta_t - 1.0, delta=2.0e-12)
            previous = current


if __name__ == '__main__':
    unittest.main()
