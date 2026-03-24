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

from org.orekit.time import GLONASSDate, TimeScalesFactory, AbsoluteDate
from org.orekit.time import DateComponents, TimeComponents


class GLONASSDateTest(unittest.TestCase):

    def setUp(self):
        self.glo = TimeScalesFactory.getGLONASS()

    def testFromNaAndN4(self):
        date = GLONASSDate(251, 5, 7200.0)
        ref = AbsoluteDate(DateComponents(2012, 9, 7),
                           TimeComponents(2, 0, 0.0),
                           self.glo)
        self.assertEqual(251, date.getDayNumber())
        self.assertEqual(5, date.getIntervalNumber())
        self.assertAlmostEqual(2456177.5, date.getJD0(), delta=1.0e-16)
        self.assertAlmostEqual(29191.442830, date.getGMST(), delta=3.0e-3)
        self.assertAlmostEqual(0, date.getDate().durationFrom(ref), delta=1.0e-15)

    def testFromAbsoluteDate(self):
        date = GLONASSDate(AbsoluteDate(DateComponents(2012, 9, 7),
                                        TimeComponents(2, 0, 0.0),
                                        self.glo))
        self.assertEqual(251, date.getDayNumber())
        self.assertEqual(5, date.getIntervalNumber())
        self.assertAlmostEqual(2456177.5, date.getJD0(), delta=1.0e-16)
        self.assertAlmostEqual(29191.442830, date.getGMST(), delta=3.0e-3)
        self.assertAlmostEqual(7200.0, date.getSecInDay(), delta=1.0e-15)


if __name__ == '__main__':
    suite = unittest.TestLoader().loadTestsFromTestCase(GLONASSDateTest)
    ret = not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    sys.exit(ret)
