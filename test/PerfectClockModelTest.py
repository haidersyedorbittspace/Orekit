"""
/* Copyright 2022-2025 Thales Alenia Space
 * Licensed to CS GROUP (CS) under one or more
 * contributor license agreements.  See the NOTICE file distributed with
 * this work for additional information regarding copyright ownership.
 * CS licenses this file to You under the Apache License, Version 2.0
 * (the "License"); you may not use this file except in compliance with
 * the License.  You may obtain a copy of the License at
 *
 *   http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

Python version translated from Java by Claude
"""
import unittest
import sys

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir('resources')

from org.hipparchus.util import Binary64Field
from org.orekit.time import AbsoluteDate, TimeScalesFactory, PerfectClockModel, FieldAbsoluteDate


class PerfectClockModelTest(unittest.TestCase):

    def testZero(self):
        t0 = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        clockModel = PerfectClockModel()
        dt = 0.02
        while dt < 0.98:
            co = clockModel.getOffset(t0.shiftedBy(dt))
            self.assertAlmostEqual(dt, co.getDate().durationFrom(t0), delta=1.0e-15)
            self.assertAlmostEqual(0,  co.getOffset(),                delta=1.0e-15)
            self.assertAlmostEqual(0,  co.getRate(),                  delta=1.0e-15)
            self.assertAlmostEqual(0,  co.getAcceleration(),          delta=1.0e-15)
            dt += 0.02

    def testZeroField(self):
        field = Binary64Field.getInstance()
        t0  = AbsoluteDate(2020, 4, 1, TimeScalesFactory.getUTC())
        t0F = FieldAbsoluteDate(field, t0)
        clockModel = PerfectClockModel()
        dt = 0.02
        while dt < 0.98:
            dtF = field.getZero().newInstance(dt)
            co = clockModel.getOffset(t0F.shiftedBy(dtF))
            self.assertAlmostEqual(dt, co.getDate().durationFrom(t0).getReal(), delta=1.0e-15)
            self.assertAlmostEqual(0,  co.getOffset().getReal(),                delta=1.0e-15)
            self.assertAlmostEqual(0,  co.getRate().getReal(),                  delta=1.0e-15)
            self.assertAlmostEqual(0,  co.getAcceleration().getReal(),          delta=1.0e-15)
            dt += 0.02


if __name__ == '__main__':
    suite = unittest.TestLoader().loadTestsFromTestCase(PerfectClockModelTest)
    ret = not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    sys.exit(ret)
