"""
/* Copyright 2002-2025 CS GROUP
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

from org.orekit.time import AbsoluteDate, TimeScalesFactory, DateComponents, TimeComponents
from org.orekit.utils import Constants


class QZSSScaleTest(unittest.TestCase):

    def testT0(self):
        scale = TimeScalesFactory.getQZSS()
        self.assertEqual("QZSS", scale.toString())
        t0 = AbsoluteDate(DateComponents(1980, 1, 6), TimeComponents.H00, scale)
        self.assertEqual(AbsoluteDate.GPS_EPOCH, t0)

    def testArbitrary(self):
        tQZSS = AbsoluteDate(DateComponents(1999, 3, 4), TimeComponents.H00,
                             TimeScalesFactory.getQZSS())
        tUTC = AbsoluteDate(DateComponents(1999, 3, 3), TimeComponents(23, 59, 47),
                            TimeScalesFactory.getUTC())
        self.assertEqual(tUTC, tQZSS)

    def testConstant(self):
        scale = TimeScalesFactory.getQZSS()
        reference = scale.offsetFromTAI(AbsoluteDate.J2000_EPOCH).toDouble()
        dt = -10000.0
        while dt < 10000:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            self.assertAlmostEqual(reference, scale.offsetFromTAI(date).toDouble(), delta=1.0e-15)
            dt += 123.456789

    def testSymmetry(self):
        scale = TimeScalesFactory.getQZSS()
        dt = -10000.0
        while dt < 10000:
            date = AbsoluteDate.J2000_EPOCH.shiftedBy(dt * Constants.JULIAN_DAY)
            dt1 = scale.offsetFromTAI(date).toDouble()
            components = date.getComponents(scale)
            dt2 = scale.offsetToTAI(components.getDate(), components.getTime()).toDouble()
            self.assertAlmostEqual(0.0, dt1 + dt2, delta=1.0e-10)
            dt += 123.456789

    def testDuringLeap(self):
        utc   = TimeScalesFactory.getUTC()
        scale = TimeScalesFactory.getQZSS()
        before = AbsoluteDate(DateComponents(1983, 6, 30), TimeComponents(23, 59, 59), utc)
        during = before.shiftedBy(1.25)
        self.assertEqual(61, utc.minuteDuration(during))
        self.assertAlmostEqual(1.0, utc.getLeap(during).toDouble(), delta=1.0e-10)
        self.assertEqual(60, scale.minuteDuration(during))
        self.assertAlmostEqual(0.0, scale.getLeap(during).toDouble(), delta=1.0e-10)


if __name__ == '__main__':
    suite = unittest.TestLoader().loadTestsFromTestCase(QZSSScaleTest)
    ret = not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    sys.exit(ret)
