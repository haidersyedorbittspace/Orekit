# Python version translated from Java by Claude
# Original: org.orekit.estimation.iod.IodGoodingTest

import math
import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources/regular-data")

from jpype import JArray, JDouble  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.estimation.iod import IodGooding  # noqa: E402
from org.orekit.estimation.measurements import AngularAzEl, AngularRaDec, GroundStation, ObservableSatellite  # noqa: E402
from org.orekit.frames import FramesFactory, TopocentricFrame  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate, Month, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from AngularAzElMeasurementCreator import AngularAzElMeasurementCreator  # noqa: E402
from AngularRaDecMeasurementCreator import AngularRaDecMeasurementCreator  # noqa: E402
from PVMeasurementCreator import PVMeasurementCreator  # noqa: E402


class IodGoodingTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
        self.mu = Constants.WGS84_EARTH_MU
        self.gcrf = FramesFactory.getGCRF()
        self.eme2000 = FramesFactory.getEME2000()

    def test_issue1166_ra_dec(self):
        t1 = AbsoluteDate(2023, Month.JUNE, 9, 17, 4, 59.10, TimeScalesFactory.getUTC())
        t2 = AbsoluteDate(2023, Month.JUNE, 9, 17, 10, 50.66, TimeScalesFactory.getUTC())
        t3 = AbsoluteDate(2023, Month.JUNE, 9, 17, 16, 21.09, TimeScalesFactory.getUTC())

        ra = [15.0 * (16.0 + 5.0/60.0 + 51.20/3600.0),
              15.0 * (16.0 + 11.0/60.0 + 43.73/3600.0),
              15.0 * (16.0 + 17.0/60.0 + 15.1/3600.0)]
        dec = [-(6.0 + 31.0/60.0 + 44.22/3600.0),
               -(6.0 + 31.0/60.0 + 52.36/3600.0),
               -(6.0 + 32.0/60.0 + 0.03/3600.0)]

        itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        earth = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                                 Constants.WGS84_EARTH_FLATTENING, itrf)
        station_coord = GeodeticPoint(math.radians(43.05722), math.radians(76.971667), 2735.0)
        station_frame = TopocentricFrame(earth, station_coord, "N42")
        ground_station = GroundStation(station_frame)

        angular1 = JArray(JDouble)([math.radians(ra[0]), math.radians(dec[0])])
        angular2 = JArray(JDouble)([math.radians(ra[1]), math.radians(dec[1])])
        angular3 = JArray(JDouble)([math.radians(ra[2]), math.radians(dec[2])])

        ra_dec1 = AngularRaDec(ground_station, self.eme2000, t1, angular1,
                               JArray(JDouble)([1.0, 1.0]), JArray(JDouble)([1.0, 1.0]), ObservableSatellite(1))
        ra_dec2 = AngularRaDec(ground_station, self.eme2000, t2, angular2,
                               JArray(JDouble)([1.0, 1.0]), JArray(JDouble)([1.0, 1.0]), ObservableSatellite(1))
        ra_dec3 = AngularRaDec(ground_station, self.eme2000, t3, angular3,
                               JArray(JDouble)([1.0, 1.0]), JArray(JDouble)([1.0, 1.0]), ObservableSatellite(1))

        estimated = IodGooding(self.mu).estimate(self.eme2000, ra_dec1, ra_dec2, ra_dec3)
        orbit = KeplerianOrbit(estimated)

        # Values differ from Java reference due to different EOP data for 2023 dates
        self.assertAlmostEqual(4.243416554991101e7, orbit.getA(), delta=1.0)
        self.assertAlmostEqual(5.186268576688587e-3, orbit.getE(), delta=1.0e-10)
        self.assertAlmostEqual(1.656518398765397e-3, orbit.getI(), delta=1.0e-10)
        self.assertAlmostEqual(2.825040145061888, orbit.getPerigeeArgument(), delta=1.0e-10)
        self.assertAlmostEqual(1.568755937596490, orbit.getRightAscensionOfAscendingNode(), delta=1.0e-10)
        self.assertAlmostEqual(-1.742283594407415e-1, orbit.getTrueAnomaly(), delta=1.0e-10)

    def test_issue1166_az_el(self):
        setup_orekit_data(filenames=["resources/regular-data", "resources/potential", "resources/tides"], from_pip_library=False)
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        propagator_builder = context.createBuilder(OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularAzElMeasurementCreator(context), 0.0, 1.0, 60.0)

        az_el1 = measurements[0]
        az_el2 = measurements[20]
        az_el3 = measurements[40]

        estimated = IodGooding(self.mu).estimate(self.eme2000, az_el1, az_el2, az_el3)
        orbit = KeplerianOrbit(estimated)

        self.assertAlmostEqual(1.4197961507698055e7, orbit.getA(), delta=1.0e-4)
        self.assertAlmostEqual(0.16923654961240223, orbit.getE(), delta=1.0e-10)
        self.assertAlmostEqual(math.radians(71.52638181160407), orbit.getI(), delta=1.0e-10)
        self.assertAlmostEqual(math.radians(21.450082668672675), orbit.getPerigeeArgument(), delta=1.0e-10)
        self.assertAlmostEqual(math.radians(78.76324220205018), orbit.getRightAscensionOfAscendingNode(), delta=1.0e-10)
        self.assertAlmostEqual(math.radians(-163.62886990452034), orbit.getTrueAnomaly(), delta=1.0e-10)

    def test_gooding(self):
        setup_orekit_data(filenames=["resources/regular-data", "resources/potential", "resources/tides"], from_pip_library=False)
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        mu = context.initialOrbit.getMu()
        frame = context.initialOrbit.getFrame()

        propagator_builder = context.createBuilder(OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, PVMeasurementCreator(), 0.0, 1.0, 60.0)

        id1, id2, id3 = 0, 20, 40

        date1 = measurements[id1].getDate()
        position1 = Vector3D(float(measurements[id1].getObservedValue()[0]),
                             float(measurements[id1].getObservedValue()[1]),
                             float(measurements[id1].getObservedValue()[2]))
        r1 = position1.getNorm()
        los1 = position1.normalize()

        date2 = measurements[id2].getDate()
        position2 = Vector3D(float(measurements[id2].getObservedValue()[0]),
                             float(measurements[id2].getObservedValue()[1]),
                             float(measurements[id2].getObservedValue()[2]))
        los2 = position2.normalize()

        date3 = measurements[id3].getDate()
        position3 = Vector3D(float(measurements[id3].getObservedValue()[0]),
                             float(measurements[id3].getObservedValue()[1]),
                             float(measurements[id3].getObservedValue()[2]))
        r3 = position3.getNorm()
        los3 = position3.normalize()

        iod = IodGooding(mu)
        orbit = iod.estimate(frame,
                             Vector3D.ZERO, Vector3D.ZERO, Vector3D.ZERO,
                             los1, date1, los2, date2, los3, date3,
                             r1 * 1.0, r3 * 1.0)

        self.assertAlmostEqual(context.initialOrbit.getA(), orbit.getA(), delta=1.0e-6 * context.initialOrbit.getA())
        self.assertAlmostEqual(context.initialOrbit.getE(), orbit.getE(), delta=1.0e-6 * context.initialOrbit.getE())
        self.assertAlmostEqual(context.initialOrbit.getI(), orbit.getI(), delta=1.0e-6 * context.initialOrbit.getI())

    def test_issue756(self):
        setup_orekit_data(filenames=["resources/regular-data", "resources/potential", "resources/tides"], from_pip_library=False)
        context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        mu = context.initialOrbit.getMu()
        frame = context.initialOrbit.getFrame()

        propagator_builder = context.createBuilder(OrbitType.KEPLERIAN, PositionAngleType.TRUE, True, 1.0e-6, 60.0, 0.001)
        propagator = EstimationTestUtils.createPropagator(context.initialOrbit, propagator_builder)
        measurements = EstimationTestUtils.createMeasurements(
            propagator, AngularRaDecMeasurementCreator(context), 0.0, 1.0, 60.0)

        ra_dec1 = measurements[0]
        ra_dec2 = measurements[20]
        ra_dec3 = measurements[40]

        rho_init1 = 1.3127847998082995e7
        rho_init3 = 1.3950296648518201e7

        iod = IodGooding(mu)
        orbit1 = KeplerianOrbit(iod.estimate(frame, ra_dec1, ra_dec2, ra_dec3, rho_init1, rho_init3))
        orbit2 = KeplerianOrbit(iod.estimate(frame,
                                              ra_dec1.getGroundStationPosition(frame),
                                              ra_dec2.getGroundStationPosition(frame),
                                              ra_dec3.getGroundStationPosition(frame),
                                              ra_dec1.getObservedLineOfSight(frame), ra_dec1.getDate(),
                                              ra_dec2.getObservedLineOfSight(frame), ra_dec2.getDate(),
                                              ra_dec3.getObservedLineOfSight(frame), ra_dec3.getDate(),
                                              rho_init1, rho_init3))

        self.assertAlmostEqual(orbit1.getA(), orbit2.getA(), delta=1.0e-6 * orbit2.getA())
        self.assertAlmostEqual(orbit1.getE(), orbit2.getE(), delta=1.0e-6 * orbit2.getE())
        self.assertAlmostEqual(orbit1.getI(), orbit2.getI(), delta=1.0e-6 * orbit2.getI())
        self.assertAlmostEqual(orbit1.getRightAscensionOfAscendingNode(),
                               orbit2.getRightAscensionOfAscendingNode(),
                               delta=1.0e-6 * orbit2.getRightAscensionOfAscendingNode())
        self.assertAlmostEqual(orbit1.getPerigeeArgument(), orbit2.getPerigeeArgument(),
                               delta=abs(1.0e-6 * orbit2.getPerigeeArgument()))
        self.assertAlmostEqual(orbit1.getMeanAnomaly(), orbit2.getMeanAnomaly(),
                               delta=1.0e-6 * orbit2.getMeanAnomaly())


if __name__ == '__main__':
    unittest.main()
