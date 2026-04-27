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

from org.orekit.time import AbsoluteDate, TimeStampedDoubleAndDerivative


class TimeStampedDoubleAndDerivativeTest(unittest.TestCase):

    def testConstructor(self):
        date = AbsoluteDate.J2000_EPOCH
        tsd = TimeStampedDoubleAndDerivative(date, 1.68, 3.14)
        self.assertEqual(date, tsd.getDate())
        self.assertEqual(1.68, tsd.getValue())
        self.assertEqual(3.14, tsd.getDerivative())

    def testDeprecatedConstructor(self):
        date = AbsoluteDate.J2000_EPOCH
        tsd = TimeStampedDoubleAndDerivative(1.68, 3.14, date)
        self.assertEqual(date, tsd.getDate())
        self.assertEqual(1.68, tsd.getValue())
        self.assertEqual(3.14, tsd.getDerivative())

    def testToString(self):
        date = AbsoluteDate.J2000_EPOCH
        tsd = TimeStampedDoubleAndDerivative(date, 1.68, 3.14)
        self.assertEqual("{date=2000-01-01T11:58:55.816Z, value=1.68, derivative=3.14}", tsd.toString())


if __name__ == '__main__':
    suite = unittest.TestLoader().loadTestsFromTestCase(TimeStampedDoubleAndDerivativeTest)
    ret = not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    sys.exit(ret)
