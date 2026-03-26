# Python version translated from Java by Claude
# Original: org.orekit.frames.HelmertTransformationTest

import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory, HelmertTransformation, StaticTransform  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402


def _compute_offset_linearly(t1, t2, t3, r1, r2, r3,
                              t1_dot, t2_dot, t3_dot, r1_dot, r2_dot, r3_dot,
                              p, dt):
    t1u = (t1 + dt * t1_dot) * 1.0e-3
    t2u = (t2 + dt * t2_dot) * 1.0e-3
    t3u = (t3 + dt * t3_dot) * 1.0e-3
    r1u = math.radians((r1 + dt * r1_dot) / 3.6e6)
    r2u = math.radians((r2 + dt * r2_dot) / 3.6e6)
    r3u = math.radians((r3 + dt * r3_dot) / 3.6e6)
    return Vector3D(t1u - r3u * p.getY() + r2u * p.getZ(),
                    t2u + r3u * p.getX() - r1u * p.getZ(),
                    t3u - r2u * p.getX() + r1u * p.getY())


class HelmertTransformationTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        setup_orekit_data(["resources/compressed-data"], from_pip_library=False)

    @classmethod
    def tearDownClass(cls):
        setup_orekit_curdir("resources")

    def test_helmert_2005_2008(self):
        itrf2008 = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        ht = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2005
        self.assertEqual(HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2005.getOrigin(),
                         ht.getOrigin())
        self.assertEqual(HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2005.getDestination(),
                         ht.getDestination())
        tt = TimeScalesFactory.getTT()
        self.assertAlmostEqual(
            0,
            ht.getTransformation().getEpoch().durationFrom(AbsoluteDate(2000, 1, 1, 12, 0, 0.0, tt)),
            delta=1.0e-10)
        itrf2005 = ht.createTransformedITRF(itrf2008, "2005")
        pos2005 = Vector3D(1234567.8, 2345678.9, 3456789.0)

        date = AbsoluteDate(2005, 1, 1, 12, 0, 0.0, tt)
        pos2008 = itrf2005.getTransformTo(itrf2008, date).transformPosition(pos2005)
        general_offset = pos2005.subtract(pos2008)
        linear_offset = _compute_offset_linearly(-0.5, -0.9, -4.7, 0.000, 0.000, 0.000,
                                                  0.3,  0.0,  0.0, 0.000, 0.000, 0.000,
                                                 pos2005, 0.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=2.0e-13 * pos2005.getNorm())
        pos2008_static = itrf2005.getStaticTransformTo(itrf2008, date).transformPosition(pos2005)
        self.assertAlmostEqual(pos2008.getX(), pos2008_static.getX(), delta=1.0e-6)
        self.assertAlmostEqual(pos2008.getY(), pos2008_static.getY(), delta=1.0e-6)
        self.assertAlmostEqual(pos2008.getZ(), pos2008_static.getZ(), delta=1.0e-6)

        date = date.shiftedBy(Constants.JULIAN_YEAR)
        pos2008 = itrf2005.getTransformTo(itrf2008, date).transformPosition(pos2005)
        general_offset = pos2005.subtract(pos2008)
        linear_offset = _compute_offset_linearly(-0.5, -0.9, -4.7, 0.000, 0.000, 0.000,
                                                  0.3,  0.0,  0.0, 0.000, 0.000, 0.000,
                                                 pos2005, 1.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=2.0e-13 * pos2005.getNorm())
        pos2008_static = itrf2005.getStaticTransformTo(itrf2008, date).transformPosition(pos2005)
        self.assertAlmostEqual(pos2008.getX(), pos2008_static.getX(), delta=1.0e-6)
        self.assertAlmostEqual(pos2008.getY(), pos2008_static.getY(), delta=1.0e-6)
        self.assertAlmostEqual(pos2008.getZ(), pos2008_static.getZ(), delta=1.0e-6)

    def test_helmert_2000_2005(self):
        itrf2008 = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        itrf2000 = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2000.createTransformedITRF(itrf2008, "2000")
        itrf2005 = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2005.createTransformedITRF(itrf2008, "2005")
        pos2000 = Vector3D(1234567.8, 2345678.9, 3456789.0)

        date = AbsoluteDate.J2000_EPOCH
        pos2005 = itrf2000.getTransformTo(itrf2005, date).transformPosition(pos2000)
        general_offset = pos2000.subtract(pos2005)
        linear_offset = _compute_offset_linearly( 0.1, -0.8, -5.8, 0.000, 0.000, 0.000,
                                                  -0.2,  0.1, -1.8, 0.000, 0.000, 0.000,
                                                  pos2000, 0.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=math.ulp(pos2000.getNorm()))

        date = date.shiftedBy(Constants.JULIAN_YEAR)
        pos2005 = itrf2000.getTransformTo(itrf2005, date).transformPosition(pos2000)
        general_offset = pos2000.subtract(pos2005)
        linear_offset = _compute_offset_linearly( 0.1, -0.8, -5.8, 0.000, 0.000, 0.000,
                                                  -0.2,  0.1, -1.8, 0.000, 0.000, 0.000,
                                                  pos2000, 1.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=math.ulp(pos2000.getNorm()))

    def test_helmert_1997_2000(self):
        itrf2008 = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        itrf2000 = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2000.createTransformedITRF(itrf2008, "2000")
        itrf97 = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_1997.createTransformedITRF(itrf2008, "97")
        pos97 = Vector3D(1234567.8, 2345678.9, 3456789.0)

        tt = TimeScalesFactory.getTT()
        date = AbsoluteDate(1997, 1, 1, 12, 0, 0.0, tt)
        pos2000 = itrf97.getTransformTo(itrf2000, date).transformPosition(pos97)
        general_offset = pos97.subtract(pos2000)
        linear_offset = _compute_offset_linearly( 6.7,  6.1, -18.5, 0.000, 0.000, 0.000,
                                                   0.0, -0.6,  -1.4, 0.000, 0.000, 0.002,
                                                  pos2000, 0.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=2.0e-11 * pos97.getNorm())

        date = date.shiftedBy(Constants.JULIAN_YEAR)
        pos2000 = itrf97.getTransformTo(itrf2000, date).transformPosition(pos97)
        general_offset = pos97.subtract(pos2000)
        linear_offset = _compute_offset_linearly( 6.7,  6.1, -18.5, 0.000, 0.000, 0.000,
                                                   0.0, -0.6,  -1.4, 0.000, 0.000, 0.002,
                                                  pos2000, 1.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=6.0e-11 * pos97.getNorm())

    def test_helmert_1993_2000(self):
        itrf2008 = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        itrf2000 = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_2000.createTransformedITRF(itrf2008, "2000")
        itrf93 = HelmertTransformation.Predefined.ITRF_2008_TO_ITRF_1993.createTransformedITRF(itrf2008, "93")
        pos93 = Vector3D(1234567.8, 2345678.9, 3456789.0)

        tt = TimeScalesFactory.getTT()
        date = AbsoluteDate(1988, 1, 1, 12, 0, 0.0, tt)
        pos2000 = itrf93.getTransformTo(itrf2000, date).transformPosition(pos93)
        general_offset = pos93.subtract(pos2000)
        linear_offset = _compute_offset_linearly(12.7,  6.5, -20.9, -0.39,  0.80, -1.14,
                                                  -2.9, -0.2,  -0.6, -0.11, -0.19,  0.07,
                                                  pos2000, 0.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=math.ulp(pos93.getNorm()))

        date = date.shiftedBy(Constants.JULIAN_YEAR)
        pos2000 = itrf93.getTransformTo(itrf2000, date).transformPosition(pos93)
        general_offset = pos93.subtract(pos2000)
        linear_offset = _compute_offset_linearly(12.7,  6.5, -20.9, -0.39,  0.80, -1.14,
                                                  -2.9, -0.2,  -0.6, -0.11, -0.19,  0.07,
                                                  pos2000, 1.0)
        error = general_offset.subtract(linear_offset)
        self.assertAlmostEqual(0.0, error.getNorm(), delta=math.ulp(pos93.getNorm()))

    def test_2020_pivot_vs_2014_pivot(self):
        self._do_test_pivot(2020, 2014)

    def test_2020_pivot_vs_2008_pivot(self):
        self._do_test_pivot(2020, 2008)

    def test_2014_pivot_vs_2008_pivot(self):
        self._do_test_pivot(2014, 2008)

    def _do_test_pivot(self, year1, year2):
        itrf_pivot1 = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        itrf_pivot2 = (HelmertTransformation.Predefined.selectPredefined(year1, year2)
                       .createTransformedITRF(itrf_pivot1, str(year2)))
        tt = TimeScalesFactory.getTT()
        for p1 in HelmertTransformation.Predefined.values():
            if p1.getOrigin().getYear() == year1 and p1.getDestination().getYear() != year2:
                p2 = HelmertTransformation.Predefined.selectPredefined(year2, p1.getDestination().getYear())
                if p2 is not None:
                    itrf_x_from1 = p1.createTransformedITRF(itrf_pivot1, "x-from-1")
                    itrf_x_from2 = p2.createTransformedITRF(itrf_pivot2, "x-from-2")
                    for year in range(2000, 2007):
                        date = AbsoluteDate(year, 4, 17, 12, 0, 0.0, tt)
                        t = itrf_x_from2.getTransformTo(itrf_x_from1, date)
                        self.assertAlmostEqual(0, t.getTranslation().getNorm(),  delta=6.0e-6)
                        self.assertAlmostEqual(0, t.getVelocity().getNorm(),     delta=2.0e-22)
                        self.assertAlmostEqual(0, t.getRotation().getAngle(),    delta=2.0e-12)
                        self.assertAlmostEqual(0, t.getRotationRate().getNorm(), delta=2.0e-32)
                        st = itrf_x_from2.getStaticTransformTo(itrf_x_from1, date)
                        tr = t.getTranslation()
                        sr = st.getTranslation()
                        self.assertAlmostEqual(tr.getX(), sr.getX(), delta=6.0e-6)
                        self.assertAlmostEqual(tr.getY(), sr.getY(), delta=6.0e-6)
                        self.assertAlmostEqual(tr.getZ(), sr.getZ(), delta=6.0e-6)
                        self.assertAlmostEqual(0,
                                               Rotation.distance(st.getRotation(), t.getRotation()),
                                               delta=2.0e-12)


if __name__ == '__main__':
    unittest.main()
