"""Python translation of org.orekit.time.ClockTimeScaleTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.estimation.measurements import QuadraticClockModel  # noqa: E402
from org.orekit.gnss import TimeSystem  # noqa: E402
from org.orekit.time import AbsoluteDate, ClockTimeScale, FieldAbsoluteDate, TimeScalesFactory  # noqa: E402


class ClockTimeScaleTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_galileo(self):
        name = "Galileo+offset"
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -10), math.ldexp(1.0, -11), math.ldexp(1.0, -12))
        positive = ClockTimeScale(name, TimeSystem.GALILEO.getTimeScale(TimeScalesFactory.getTimeScales()), clock)
        self.assertEqual(name, positive.getName())
        self.assertAlmostEqual(1.00 / 1024.0 - 19.0, positive.offsetFromTAI(t0).toDouble(), delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 1024.0 - 19.0, positive.offsetFromTAI(t0.shiftedBy(1.0)).toDouble(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 1024.0 - 19.0, positive.offsetFromTAI(t0.shiftedBy(2.0)).toDouble(), delta=1.0e-15)

        t064 = FieldAbsoluteDate(Binary64Field.getInstance(), t0)
        self.assertAlmostEqual(1.00 / 1024.0 - 19.0, positive.offsetFromTAI(t064).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 1024.0 - 19.0, positive.offsetFromTAI(t064.shiftedBy(1.0)).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 1024.0 - 19.0, positive.offsetFromTAI(t064.shiftedBy(2.0)).getReal(), delta=1.0e-15)

    def test_utc(self):
        name = "UTC+offset"
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        clock = QuadraticClockModel(t0, math.ldexp(1.0, -10), math.ldexp(1.0, -11), math.ldexp(1.0, -12))
        positive = ClockTimeScale(name, TimeScalesFactory.getUTC(), clock)
        self.assertEqual(name, positive.getName())
        self.assertAlmostEqual(1.00 / 1024.0 - 37.0, positive.offsetFromTAI(t0).toDouble(), delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 1024.0 - 37.0, positive.offsetFromTAI(t0.shiftedBy(1.0)).toDouble(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 1024.0 - 37.0, positive.offsetFromTAI(t0.shiftedBy(2.0)).toDouble(), delta=1.0e-15)

        t064 = FieldAbsoluteDate(Binary64Field.getInstance(), t0)
        self.assertAlmostEqual(1.00 / 1024.0 - 37.0, positive.offsetFromTAI(t064).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(1.75 / 1024.0 - 37.0, positive.offsetFromTAI(t064.shiftedBy(1.0)).getReal(), delta=1.0e-15)
        self.assertAlmostEqual(3.00 / 1024.0 - 37.0, positive.offsetFromTAI(t064.shiftedBy(2.0)).getReal(), delta=1.0e-15)


if __name__ == '__main__':
    unittest.main()
