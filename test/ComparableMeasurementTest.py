"""
Translated from Java ComparableMeasurementTest.java
Tests the compareTo default method of interface ComparableMeasurement (issue #538).
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from jpype import JArray, JDouble, JImplements, JOverride  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.estimation.measurements import (  # noqa: E402
    AngularAzEl, ComparableMeasurement, GroundStation, ObservableSatellite, PV, Range
)
from org.orekit.frames import FramesFactory, TopocentricFrame  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402


@JImplements('org.orekit.estimation.measurements.ComparableMeasurement')
class BadHashCode:
    """ComparableMeasurement with a deliberately bad (constant) hash code."""
    @JOverride
    def getObservedValue(self):
        return JArray(JDouble)(0)

    @JOverride
    def setObservedValue(self, newObserved):
        pass

    @JOverride
    def getDate(self):
        return AbsoluteDate.ARBITRARY_EPOCH

    @JOverride
    def hashCode(self):
        return 1


class ComparableMeasurementTest(unittest.TestCase):

    def setUp(self):
        # Java original uses Utils.setDataRoot("regular-data")
        setup_orekit_curdir("resources/regular-data")

    def testDefaultCompareToIssue538(self):
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING,
                                 FramesFactory.getITRF(IERSConventions.IERS_2010, False))
        station_frame = TopocentricFrame(
            earth,
            GeodeticPoint(FastMath.toRadians(45.0), FastMath.toRadians(0.0), 0.0),
            "station")
        station = GroundStation(station_frame)
        date = AbsoluteDate.J2000_EPOCH
        satellite = ObservableSatellite(0)

        range_meas = Range(station, False, date, 400.0e3, 1.0, 1.0, satellite)
        obs = JArray(JDouble)([1.0, 0.5])
        sigma = JArray(JDouble)([1.0e-2, 1.0e-2])
        weights = JArray(JDouble)([1.0, 1.0])
        azel = AngularAzEl(station, date, obs, sigma, weights, satellite)
        pv = PV(date.shiftedBy(-1.0), Vector3D(7.0e3, 7.0e3, 7.0e3),
                Vector3D(7.0, 7.0, 7.0), 1.0, 1.0e-3, 1.0, satellite)
        pv2 = PV(date.shiftedBy(-1.0), Vector3D(7.0e3, 7.0e3, 7.0e3),
                 Vector3D(7.0, 7.0, 7.0), 1.0, 1.0e-3, 1.0, satellite)
        pv3 = PV(date.shiftedBy(-1.0), Vector3D(7.0e3, 7.0e3, 7.0e3),
                 Vector3D(7.0, 8.0, 7.0), 1.0, 1.0e-3, 1.0, satellite)

        # Same object: only case when compareTo returns 0
        self.assertEqual(0, azel.compareTo(azel))

        # Sorted by date
        self.assertEqual(-1, pv.compareTo(azel))
        self.assertEqual(+1, azel.compareTo(pv))
        self.assertEqual(+1, range_meas.compareTo(pv2))
        self.assertEqual(-1, pv2.compareTo(range_meas))

        # Same date but different measurement size
        self.assertEqual(-1, range_meas.compareTo(azel))
        self.assertEqual(+1, azel.compareTo(range_meas))

        # Same date, same size, different values
        self.assertEqual(-1, pv.compareTo(pv3))
        self.assertEqual(+1, pv3.compareTo(pv))

        # Same date, same size, same values: antisymmetry must hold
        self.assertEqual(pv.compareTo(pv2), -pv2.compareTo(pv))

    @unittest.skip("JPype cannot invoke default interface methods (compareTo) on @JImplements proxies via invokespecial")
    def testComparePoorlyImplementedHashCode(self):
        a = BadHashCode()
        b = BadHashCode()

        self.assertEqual(a.compareTo(b), -b.compareTo(a))
        self.assertEqual(0, a.compareTo(a))
        self.assertEqual(0, b.compareTo(b))


if __name__ == '__main__':
    unittest.main()
