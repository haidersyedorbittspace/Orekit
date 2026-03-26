"""
Translated from Java LongitudeCrossingDetectorTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.attitudes import NadirPointing  # noqa: E402
from org.orekit.bodies import OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import EquinoctialOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation.analytical import EcksteinHechlerPropagator, KeplerianPropagator  # noqa: E402
from org.orekit.propagation.analytical.tle import TLE, TLEPropagator  # noqa: E402
from org.orekit.propagation.events import (LongitudeCrossingDetector, EventsLogger,  # noqa: E402
                                            AbstractDetector)
from org.orekit.propagation.events.handlers import ContinueOnEvent  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions, PVCoordinates  # noqa: E402


class LongitudeCrossingDetectorTest(unittest.TestCase):

    def testRegularCrossing(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))

        d = (LongitudeCrossingDetector(earth, FastMath.toRadians(10.0))
             .withMaxCheck(60.0)
             .withThreshold(1.e-6)
             .withHandler(ContinueOnEvent()))

        self.assertAlmostEqual(60.0, d.getMaxCheckInterval().currentInterval(None, True), delta=1.0e-15)
        self.assertAlmostEqual(1.0e-6, d.getThreshold(), delta=1.0e-15)
        self.assertAlmostEqual(10.0, FastMath.toDegrees(d.getLongitude()), delta=1.0e-14)
        self.assertEqual(AbstractDetector.DEFAULT_MAX_ITER, d.getMaxIterationCount())
        self.assertEqual(earth, d.getBody())

        utc = TimeScalesFactory.getUTC()
        position = Vector3D(-6142438.668, 3492467.56, -25767.257)
        velocity = Vector3D(505.848, 942.781, 7435.922)
        date = AbsoluteDate(2003, 9, 16, utc)
        orbit = EquinoctialOrbit(PVCoordinates(position, velocity),
                                 FramesFactory.getEME2000(), date,
                                 Constants.EIGEN5C_EARTH_MU)

        propagator = EcksteinHechlerPropagator(
            orbit,
            Constants.EIGEN5C_EARTH_EQUATORIAL_RADIUS,
            Constants.EIGEN5C_EARTH_MU,
            Constants.EIGEN5C_EARTH_C20,
            Constants.EIGEN5C_EARTH_C30,
            Constants.EIGEN5C_EARTH_C40,
            Constants.EIGEN5C_EARTH_C50,
            Constants.EIGEN5C_EARTH_C60)

        logger = EventsLogger()
        propagator.addEventDetector(logger.monitorDetector(d))
        propagator.propagate(date.shiftedBy(Constants.JULIAN_DAY))

        previous = None
        for e in logger.getLoggedEvents():
            state = e.getState()
            longitude = earth.transform(state.getPosition(earth.getBodyFrame()),
                                        earth.getBodyFrame(), None).getLongitude()
            self.assertAlmostEqual(10.0, FastMath.toDegrees(longitude), delta=3.5e-7)
            if previous is not None:
                self.assertAlmostEqual(4954.70, state.getDate().durationFrom(previous), delta=1e10)
            previous = state.getDate()

        self.assertEqual(16, logger.getLoggedEvents().size())

    def testZigZag(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))

        d = (LongitudeCrossingDetector(600.0, 1.e-6, earth, FastMath.toRadians(-100.0))
             .withHandler(ContinueOnEvent()))

        self.assertAlmostEqual(600.0, d.getMaxCheckInterval().currentInterval(None, True), delta=1.0e-15)
        self.assertAlmostEqual(1.0e-6, d.getThreshold(), delta=1.0e-15)
        self.assertAlmostEqual(-100.0, FastMath.toDegrees(d.getLongitude()), delta=1.0e-14)
        self.assertEqual(AbstractDetector.DEFAULT_MAX_ITER, d.getMaxIterationCount())

        orbit = KeplerianOrbit(24464560.0, 0.7311, 0.122138, 3.10686, 1.00681,
                               0.048363, PositionAngleType.MEAN,
                               FramesFactory.getEME2000(),
                               AbsoluteDate.J2000_EPOCH,
                               Constants.EIGEN5C_EARTH_MU)

        propagator = KeplerianPropagator(orbit)
        logger = EventsLogger()
        propagator.addEventDetector(logger.monitorDetector(d))
        propagator.propagate(orbit.getDate().shiftedBy(Constants.JULIAN_DAY))

        expected_latitudes = [-6.5394381901, -0.4918760372, +6.5916016832]
        self.assertEqual(3, logger.getLoggedEvents().size())
        for i in range(3):
            state = logger.getLoggedEvents().get(i).getState()
            gp = earth.transform(state.getPosition(earth.getBodyFrame()),
                                  earth.getBodyFrame(), None)
            self.assertAlmostEqual(expected_latitudes[i], FastMath.toDegrees(gp.getLatitude()),  delta=1.0e-3)
            self.assertAlmostEqual(-100.0,                FastMath.toDegrees(gp.getLongitude()), delta=1.2e-9)

    def testIssue997(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, True))

        orekit_tle = TLE("1 25544U 98067A   22257.49623145  .00008872  00000-0  16209-3 0  9998",
                         "2 25544  51.6424 254.1285 0002269 232.3655 233.3422 15.50204391359035")
        attitude_provider = NadirPointing(FramesFactory.getTEME(), earth)
        sgp4 = TLEPropagator.selectExtrapolator(orekit_tle, attitude_provider, 466615.0)

        start_lon = FastMath.toRadians(0.0)
        lon_entry_detector = (LongitudeCrossingDetector(earth, start_lon)
                              .withHandler(ContinueOnEvent()))
        end_lon = FastMath.toRadians(10.0)
        lon_exit_detector = (LongitudeCrossingDetector(earth, end_lon)
                             .withHandler(ContinueOnEvent()))

        logger = EventsLogger()
        sgp4.addEventDetector(logger.monitorDetector(lon_entry_detector))
        sgp4.addEventDetector(logger.monitorDetector(lon_exit_detector))

        sgp4.propagate(AbsoluteDate("2022-09-14T21:54:34.39728Z", TimeScalesFactory.getUTC()))
        logged_events = logger.getLoggedEvents()
        self.assertEqual(12, logged_events.size())

        for i in range(logged_events.size()):
            s  = logged_events.get(i).getState()
            gp = earth.transform(s.getPosition(), s.getFrame(), s.getDate())
            if i % 2 == 0:
                self.assertEqual(lon_entry_detector, logged_events.get(i).getEventDetector())
                self.assertAlmostEqual(start_lon, gp.getLongitude(), delta=1.0e-9)
            else:
                self.assertEqual(lon_exit_detector, logged_events.get(i).getEventDetector())
                self.assertAlmostEqual(end_lon, gp.getLongitude(), delta=1.0e-9)


if __name__ == '__main__':
    unittest.main()
