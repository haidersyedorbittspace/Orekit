# Python version translated from Java by Claude
# Original: org.orekit.bodies.LoxodromeTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid, Loxodrome, LoxodromeArc  # noqa: E402
from org.orekit.frames import FramesFactory, TopocentricFrame  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import IERSConventions  # noqa: E402


class LoxodromeTest(unittest.TestCase):

    def setUp(self):
        self.new_york      = GeodeticPoint(math.radians(40.714268),  math.radians(-74.005974), 0.0)
        self.london        = GeodeticPoint(math.radians(51.5),        math.radians(-0.16667),   0.0)
        self.berlin        = GeodeticPoint(math.radians(52.523403),   math.radians(13.4114),    0.0)
        self.perth         = GeodeticPoint(math.radians(-31.952712),  math.radians(115.8604796), 0.0)
        self.philadelphia  = GeodeticPoint(math.radians(39.952330),   math.radians(-75.16379),  0.0)

        ecef = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        self.earth = OneAxisEllipsoid(6378137.0, 1.0 / 298.257223563, ecef)

    def _high_fidelity_point_at_distance(self, start, azimuth, distance, step_size=1.0):
        """Numerical integration: step `step_size` metres at a time along the azimuth."""
        point = start
        d = distance
        sin_az = math.sin(azimuth)
        cos_az = math.cos(azimuth)
        step = Vector3D(sin_az * step_size, cos_az * step_size, 0.0)
        while d > 0:
            topo = TopocentricFrame(self.earth, point, "frame")
            static_t = topo.getStaticTransformTo(self.earth.getBodyFrame(),
                                                  AbsoluteDate.ARBITRARY_EPOCH)
            point = self.earth.transform(
                static_t.transformPosition(step),
                self.earth.getBodyFrame(),
                AbsoluteDate.ARBITRARY_EPOCH)
            d -= step_size
        return point

    def _execute_test(self, header, start, stop, expected_azimuth,
                      numerical_error, point_error, step_size=1.0, relative_tol=1e-5):
        az = self.earth.azimuthBetweenPoints(start, stop)
        self.assertAlmostEqual(expected_azimuth, az, delta=1e-4)

        lox = Loxodrome(start, az, self.earth)
        arc = LoxodromeArc(start, stop, self.earth)

        expected = self._high_fidelity_point_at_distance(start, az, arc.getDistance(),
                                                         step_size=step_size)
        actual   = lox.pointAtDistance(arc.getDistance())

        error1 = self.earth.transform(actual).distance(self.earth.transform(expected))
        error2 = self.earth.transform(actual).distance(self.earth.transform(stop))

        self.assertTrue(error1 < numerical_error,
                        f"{header} analytic answer not within {numerical_error}m of numerical answer [error={error1}m]")
        self.assertTrue(error2 < point_error,
                        f"{header} computed destination not within {point_error}m of actual answer [error={error2}m]")
        self.assertAlmostEqual(0.0, error1 / arc.getDistance(), delta=relative_tol,
                               msg=f"{header} accuracy beyond allowable tolerance")

    def test_verify_short_distance(self):
        # Short route: 1 m steps feasible (~130,000 iterations)
        self._execute_test("new york - philadelphia",
                           self.new_york, self.philadelphia,
                           math.radians(229.31), 1., 5.)

    def test_verify_long_distance(self):
        # Long routes: use 1 km steps to keep runtime reasonable in Python.
        # The `numerical_error` tolerance is scaled accordingly (Java uses 1 m steps).
        self._execute_test("new york - london",
                           self.new_york, self.london,
                           math.radians(78.09), 1000., 6000.,
                           step_size=1000.0, relative_tol=2e-4)
        self._execute_test("berlin - perth",
                           self.berlin, self.perth,
                           math.radians(132.89), 2000., 35000.,
                           step_size=1000.0, relative_tol=2e-4)

    def test_verify_parallel(self):
        self._execute_test("perfect parallel",
                           self.berlin,
                           GeodeticPoint(self.berlin.getLatitude(),
                                         self.berlin.getLongitude() + 0.125,
                                         self.berlin.getAltitude()),
                           math.pi / 2, 0.1, 1.0e-20)

    def test_verify_meridian(self):
        self._execute_test("perfect meridian",
                           self.berlin,
                           GeodeticPoint(self.berlin.getLatitude() + 0.125,
                                         self.berlin.getLongitude(),
                                         self.berlin.getAltitude()),
                           0.0, 8.0, 0.003)


if __name__ == '__main__':
    unittest.main()
