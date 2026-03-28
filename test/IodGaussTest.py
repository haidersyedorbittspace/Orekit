# Python version translated from Java by Claude
# Original: org.orekit.estimation.iod.IodGaussTest

import math
import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import TopocentricFrame  # noqa: E402
from org.orekit.estimation.iod import IodGauss, IodGibbs, IodLaplace, IodLambert  # noqa: E402
from org.orekit.estimation.measurements import AngularRaDec, AngularAzEl, ObservableSatellite, GroundStation  # noqa: E402
from org.orekit.frames import FramesFactory, TopocentricFrame  # noqa: E402
from org.orekit.orbits import CartesianOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import AbsolutePVCoordinates, Constants, IERSConventions, PVCoordinates, TimeStampedPVCoordinates  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from PVMeasurementCreator import PVMeasurementCreator  # noqa: E402
from AngularAzElMeasurementCreator import AngularAzElMeasurementCreator  # noqa: E402
from AngularRaDecMeasurementCreator import AngularRaDecMeasurementCreator  # noqa: E402


def _setup_iod_observer():
    """Set up the standard IOD observer at Austin, Texas."""
    itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, False)
    body = OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                            Constants.WGS84_EARTH_FLATTENING, itrf)
    observer = GroundStation(TopocentricFrame(body,
                                              GeodeticPoint(math.radians(40), math.radians(-110), 2000.0), ""))
    observer.getPrimeMeridianOffsetDriver().setReferenceDate(AbsoluteDate.J2000_EPOCH)
    observer.getPolarOffsetXDriver().setReferenceDate(AbsoluteDate.J2000_EPOCH)
    observer.getPolarOffsetYDriver().setReferenceDate(AbsoluteDate.J2000_EPOCH)
    return observer


def _get_los_angles(observer, prop, date):
    gcrf = FramesFactory.getGCRF()
    ra_dec = AngularRaDec(observer, gcrf, date, [0.0, 0.0], [1.0, 1.0], [1.0, 1.0], ObservableSatellite(0))
    sat_pv = prop.getPVCoordinates(date, gcrf)
    sat_pv_in_gcrf = AbsolutePVCoordinates(gcrf, sat_pv)
    angular = ra_dec.estimateWithoutDerivatives([SpacecraftState(sat_pv_in_gcrf)]).getEstimatedValue()
    return ra_dec.getReferenceFrame().getStaticTransformTo(gcrf, date).transformVector(
        Vector3D(angular[0], angular[1]))


def _get_az_el(observer, prop, date):
    satellite = ObservableSatellite(0)
    az_el = AngularAzEl(observer, date, [0.0, 0.0], [1.0, 1.0], [1.0, 1.0], satellite)
    state = prop.propagate(date)
    estimated = az_el.estimateWithoutDerivatives([state])
    return AngularAzEl(observer, date, estimated.getEstimatedValue(),
                       az_el.getBaseWeight(), az_el.getTheoreticalStandardDeviation(), satellite)


def _get_gauss_estimation(observer, mu, delta_t1, delta_t3, obs_date2, prop):
    gcrf = FramesFactory.getGCRF()
    obs_date1 = obs_date2.shiftedBy(delta_t1)
    obs_date3 = obs_date2.shiftedBy(delta_t3)

    los1 = _get_los_angles(observer, prop, obs_date1)
    los2 = _get_los_angles(observer, prop, obs_date2)
    los3 = _get_los_angles(observer, prop, obs_date3)

    obs_p1 = observer.getBaseFrame().getPosition(obs_date1, gcrf)
    obs_p2 = observer.getBaseFrame().getPosition(obs_date2, gcrf)
    obs_p3 = observer.getBaseFrame().getPosition(obs_date3, gcrf)

    return IodGauss(mu).estimate(gcrf, obs_p1, obs_date1, los1, obs_p2, obs_date2, los2, obs_p3, obs_date3, los3)


class IodGaussTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_gauss_vallado(self):
        obs_date2 = AbsoluteDate(2012, 8, 20, 11, 48, 28.0, TimeScalesFactory.getUTC())
        obs_date1 = obs_date2.shiftedBy(-480)
        obs_date3 = obs_date2.shiftedBy(240)

        ang1 = [math.radians(0.9399130), math.radians(18.667717)]
        ang2 = [math.radians(45.025748), math.radians(35.664741)]
        ang3 = [math.radians(67.886655), math.radians(36.996583)]

        los1 = Vector3D(ang1[0], ang1[1])
        los2 = Vector3D(ang2[0], ang2[1])
        los3 = Vector3D(ang3[0], ang3[1])

        obs_p1 = Vector3D(4054880.1594, 2748194.4767, 4074236.1653)
        obs_p2 = Vector3D(3956223.5179, 2888232.0864, 4074363.4118)
        obs_p3 = Vector3D(3905072.3452, 2956934.5902, 4074429.3009)

        eme2000 = FramesFactory.getEME2000()
        iod_gauss = IodGauss(Constants.WGS84_EARTH_MU)
        estimated_orbit = iod_gauss.estimate(eme2000,
                                              obs_p1, obs_date1, los1,
                                              obs_p2, obs_date2, los2,
                                              obs_p3, obs_date3, los3)

        pv = estimated_orbit.getPVCoordinates()
        self.assertAlmostEqual(6313395.577554352, pv.getPosition().getX(), delta=1e-6)
        self.assertAlmostEqual(5247523.665414684, pv.getPosition().getY(), delta=1e-6)
        self.assertAlmostEqual(6467724.780943674, pv.getPosition().getZ(), delta=1e-6)
        self.assertAlmostEqual(-4101.302835071493, pv.getVelocity().getX(), delta=1e-9)
        self.assertAlmostEqual(4699.692868088214, pv.getVelocity().getY(), delta=1e-9)
        self.assertAlmostEqual(1692.5478178378698, pv.getVelocity().getZ(), delta=1e-9)

    def test_gauss_leo_sso(self):
        date_comp = DateComponents(DateComponents.FIFTIES_EPOCH, 21915)
        obs_date2 = AbsoluteDate(date_comp, TimeScalesFactory.getUTC())
        gcrf = FramesFactory.getGCRF()
        kep_orbit_ref = KeplerianOrbit(7197934.7, 0.0, math.radians(98.71),
                                       0.0, math.radians(100.41), 0.0,
                                       PositionAngleType.MEAN, gcrf, obs_date2, Constants.WGS84_EARTH_MU)
        prop_ref = KeplerianPropagator(kep_orbit_ref)
        observer = _setup_iod_observer()
        mu = Constants.WGS84_EARTH_MU

        estimated1 = _get_gauss_estimation(observer, mu, -4, 4, obs_date2, prop_ref)
        estimated2 = _get_gauss_estimation(observer, mu, -37, 37, obs_date2, prop_ref)
        estimated3 = _get_gauss_estimation(observer, mu, -90, 90, obs_date2, prop_ref)

        def rel_range_err(est, ref):
            return abs(est.getPVCoordinates().getPosition().getNorm() -
                       ref.getPVCoordinates().getPosition().getNorm()) / \
                   abs(ref.getPVCoordinates().getPosition().getNorm())

        def rel_vel_err(est, ref):
            return abs(est.getVelocity().getNorm() - ref.getVelocity().getNorm()) / \
                   abs(ref.getVelocity().getNorm())

        self.assertAlmostEqual(0, rel_range_err(estimated1, kep_orbit_ref), delta=10e-6)
        self.assertAlmostEqual(0, rel_vel_err(estimated1, kep_orbit_ref), delta=10e-6)
        self.assertAlmostEqual(0, rel_range_err(estimated2, kep_orbit_ref), delta=10e-4)
        self.assertAlmostEqual(0, rel_vel_err(estimated2, kep_orbit_ref), delta=10e-4)
        self.assertAlmostEqual(0, rel_range_err(estimated3, kep_orbit_ref), delta=10e-3)
        self.assertAlmostEqual(0, rel_vel_err(estimated3, kep_orbit_ref), delta=10e-3)

    def test_gauss_meo(self):
        date_comp = DateComponents(DateComponents.FIFTIES_EPOCH, 21915)
        obs_date2 = AbsoluteDate(date_comp, TimeScalesFactory.getUTC())
        gcrf = FramesFactory.getGCRF()
        kep_orbit_ref = KeplerianOrbit(29600136.0, 0.0, math.radians(56.0),
                                       0.0, math.radians(55.41), 0.0,
                                       PositionAngleType.MEAN, gcrf, obs_date2, Constants.WGS84_EARTH_MU)
        prop_ref = KeplerianPropagator(kep_orbit_ref)
        observer = _setup_iod_observer()
        mu = Constants.WGS84_EARTH_MU

        estimated1 = _get_gauss_estimation(observer, mu, -35, 35, obs_date2, prop_ref)
        estimated2 = _get_gauss_estimation(observer, mu, -305, 305, obs_date2, prop_ref)
        estimated3 = _get_gauss_estimation(observer, mu, -760, 760, obs_date2, prop_ref)

        def rel_range_err(est, ref):
            return abs(est.getPVCoordinates().getPosition().getNorm() -
                       ref.getPVCoordinates().getPosition().getNorm()) / \
                   abs(ref.getPVCoordinates().getPosition().getNorm())

        def rel_vel_err(est, ref):
            return abs(est.getVelocity().getNorm() - ref.getVelocity().getNorm()) / \
                   abs(ref.getVelocity().getNorm())

        self.assertAlmostEqual(0, rel_range_err(estimated1, kep_orbit_ref), delta=10e-6)
        self.assertAlmostEqual(0, rel_vel_err(estimated1, kep_orbit_ref), delta=10e-6)
        self.assertAlmostEqual(0, rel_range_err(estimated2, kep_orbit_ref), delta=10e-4)
        self.assertAlmostEqual(0, rel_vel_err(estimated2, kep_orbit_ref), delta=10e-4)
        self.assertAlmostEqual(0, rel_range_err(estimated3, kep_orbit_ref), delta=10e-3)
        self.assertAlmostEqual(0, rel_vel_err(estimated3, kep_orbit_ref), delta=10e-3)

    def test_gauss_geo(self):
        date_comp = DateComponents(DateComponents.FIFTIES_EPOCH, 21915)
        obs_date2 = AbsoluteDate(date_comp, TimeScalesFactory.getUTC())
        gcrf = FramesFactory.getGCRF()
        mu = Constants.WGS84_EARTH_MU
        kep_orbit_ref = KeplerianOrbit(42164000.0, 0.0, 0.0, 0.0,
                                       math.radians(107.33), 0.0,
                                       PositionAngleType.MEAN, gcrf, obs_date2, mu)
        prop_ref = KeplerianPropagator(kep_orbit_ref)
        observer = _setup_iod_observer()

        estimated1 = _get_gauss_estimation(observer, mu, -60, 60, obs_date2, prop_ref)
        estimated2 = _get_gauss_estimation(observer, mu, -520, 520, obs_date2, prop_ref)
        estimated3 = _get_gauss_estimation(observer, mu, -1300, 1300, obs_date2, prop_ref)

        def rel_range_err(est, ref):
            return abs(est.getPVCoordinates().getPosition().getNorm() -
                       ref.getPVCoordinates().getPosition().getNorm()) / \
                   abs(ref.getPVCoordinates().getPosition().getNorm())

        def rel_vel_err(est, ref):
            return abs(est.getVelocity().getNorm() - ref.getVelocity().getNorm()) / \
                   abs(ref.getVelocity().getNorm())

        self.assertAlmostEqual(0, rel_range_err(estimated1, kep_orbit_ref), delta=10e-6)
        self.assertAlmostEqual(0, rel_vel_err(estimated1, kep_orbit_ref), delta=10e-6)
        self.assertAlmostEqual(0, rel_range_err(estimated2, kep_orbit_ref), delta=10e-4)
        self.assertAlmostEqual(0, rel_vel_err(estimated2, kep_orbit_ref), delta=10e-4)
        self.assertAlmostEqual(0, rel_range_err(estimated3, kep_orbit_ref), delta=10e-3)
        self.assertAlmostEqual(0, rel_vel_err(estimated3, kep_orbit_ref), delta=10e-3)

    def test_laplace_keplerian_with_az_el(self):
        date = AbsoluteDate(2019, 9, 29, 22, 0, 2.0, TimeScalesFactory.getUTC())
        gcrf = FramesFactory.getGCRF()
        kep = KeplerianOrbit(6798938.970424857, 0.0021115522920270016, 0.9008866630545347,
                             1.8278985811406743, -2.7656136723308524,
                             0.8823034512437679, PositionAngleType.MEAN, gcrf,
                             date, Constants.EGM96_EARTH_MU)
        prop = KeplerianPropagator(kep)
        observer = _setup_iod_observer()

        az_el1 = _get_az_el(observer, prop, date)
        az_el2 = _get_az_el(observer, prop, date.shiftedBy(5.0))
        az_el3 = _get_az_el(observer, prop, date.shiftedBy(10.0))

        est_orbit = IodGauss(Constants.EGM96_EARTH_MU).estimate(gcrf, az_el1, az_el2, az_el3)

        truth = prop.getPVCoordinates(az_el2.getDate(), gcrf)
        self.assertAlmostEqual(0.0, Vector3D.distance(truth.getPosition(), est_orbit.getPosition()), delta=262.0)
        self.assertAlmostEqual(0.0, Vector3D.distance(truth.getVelocity(), est_orbit.getVelocity()), delta=0.3)


if __name__ == '__main__':
    unittest.main()
