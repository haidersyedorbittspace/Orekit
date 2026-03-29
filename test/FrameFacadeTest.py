import math
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from java.util import Arrays  # noqa: E402
from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.orekit.data import DataContext  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.files.ccsds.definitions import (  # noqa: E402
    CelestialBodyFrame, FrameFacade, OrbitRelativeFrame, SpacecraftBodyFrame)
from org.orekit.frames import FramesFactory, Transform  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions  # noqa: E402


class FrameFacadeTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_map_celestial(self):
        for cbf in CelestialBodyFrame.values():
            ff = FrameFacade.parse(cbf.name(),
                                   IERSConventions.IERS_2010, True, DataContext.getDefault(),
                                   True, True, True)
            self.assertEqual(cbf, ff.asCelestialBodyFrame())
            self.assertIsNone(ff.asOrbitRelativeFrame())
            self.assertIsNone(ff.asSpacecraftBodyFrame())

    def test_map_lof(self):
        for orf in OrbitRelativeFrame.values():
            ff = FrameFacade.parse(orf.name(),
                                   IERSConventions.IERS_2010, True, DataContext.getDefault(),
                                   True, True, True)
            self.assertIsNone(ff.asCelestialBodyFrame())
            self.assertEqual(orf, ff.asOrbitRelativeFrame())
            self.assertIsNone(ff.asSpacecraftBodyFrame())

    def test_map_spacecraft(self):
        for be in SpacecraftBodyFrame.BaseEquipment.values():
            for label in ["1", "2", "A", "B"]:
                sbf = SpacecraftBodyFrame(be, label)
                ff = FrameFacade.parse(sbf.toString(),
                                       IERSConventions.IERS_2010, True, DataContext.getDefault(),
                                       True, True, True)
                self.assertIsNone(ff.asCelestialBodyFrame())
                self.assertIsNone(ff.asOrbitRelativeFrame())
                self.assertEqual(be, ff.asSpacecraftBodyFrame().getBaseEquipment())
                self.assertEqual(label, ff.asSpacecraftBodyFrame().getLabel())

    def test_unknown_frame(self):
        name = "unknown"
        ff = FrameFacade.parse(name, IERSConventions.IERS_2010, True, DataContext.getDefault(),
                               True, True, True)
        self.assertIsNone(ff.asFrame())
        self.assertIsNone(ff.asCelestialBodyFrame())
        self.assertIsNone(ff.asOrbitRelativeFrame())
        self.assertIsNone(ff.asSpacecraftBodyFrame())
        self.assertEqual(name, ff.getName())

    def test_get_transform_lof_to_lof_at_periapsis(self):
        pivot = FramesFactory.getGCRF()
        orbit = KeplerianOrbit(7.0e6, 0.001, math.radians(45.0), 0.0, 0.0, 0.0,
                               PositionAngleType.TRUE, FramesFactory.getEME2000(),
                               AbsoluteDate(2000, 1, 1, TimeScalesFactory.getUTC()),
                               Constants.GRIM5C1_EARTH_MU)

        rtn = FrameFacade(None, None, OrbitRelativeFrame.QSW, None, "RTN")
        tnw = FrameFacade(None, None, OrbitRelativeFrame.TNW, None, "TNW")

        transform = FrameFacade.getTransform(rtn, tnw, pivot, orbit.getDate(), orbit)

        expected = [[0, 1, 0], [-1, 0, 0], [0, 0, 1]]
        actual = transform.getRotation().getMatrix()
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(expected[i][j], actual[i][j], delta=1.0e-15)

    def test_exception_non_inertial_pivot(self):
        ff_in  = FrameFacade(FramesFactory.getGCRF(),   None, None, None, "in")
        ff_out = FrameFacade(FramesFactory.getEME2000(), None, None, None, "out")
        non_inertial = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        with self.assertRaises(OrekitException):
            FrameFacade.getTransform(ff_in, ff_out, non_inertial, AbsoluteDate.ARBITRARY_EPOCH, None)

    def test_exception_unsupported_frame_facade(self):
        pivot  = FramesFactory.getGCRF()
        date   = AbsoluteDate.ARBITRARY_EPOCH
        output = FrameFacade(FramesFactory.getEME2000(), None, None, None, "Earth inertial frame")

        input_celestial = FrameFacade(None, CelestialBodyFrame.MCI, None, None, "Celestial body frame")
        with self.assertRaises(OrekitException):
            FrameFacade.getTransform(input_celestial, output, pivot, date, None)

        sbf = SpacecraftBodyFrame(SpacecraftBodyFrame.BaseEquipment.SC_BODY, "1")
        input_spacecraft = FrameFacade(None, None, None, sbf, "spacecraft frame")
        with self.assertRaises(OrekitException):
            FrameFacade.getTransform(input_spacecraft, output, pivot, date, None)

    def test_exception_null_lof_type(self):
        pivot  = FramesFactory.getGCRF()
        date   = AbsoluteDate.ARBITRARY_EPOCH
        input_null_lof = FrameFacade(None, None, OrbitRelativeFrame.PQW_INERTIAL, None, "null LOF")
        output         = FrameFacade(FramesFactory.getEME2000(), None, None, None, "out")
        with self.assertRaises(OrekitException):
            FrameFacade.getTransform(input_null_lof, output, pivot, date, None)

    def test_identity_after_multiple_transforms(self):
        date  = AbsoluteDate()
        pivot = FramesFactory.getGCRF()
        orbit = KeplerianOrbit(7.0e6, 0.001, math.radians(45.0), 0.0, 0.0, 0.0,
                               PositionAngleType.MEAN, FramesFactory.getEME2000(),
                               date, Constants.IERS2010_EARTH_MU)

        ff_gcrf       = FrameFacade(FramesFactory.getGCRF(),                                   None, None,                    None, "GCRF")
        ff_qsw        = FrameFacade(None,                                                       None, OrbitRelativeFrame.QSW, None, "QSW")
        ff_qsw2       = FrameFacade(None,                                                       None, OrbitRelativeFrame.QSW, None, "TNW")
        ff_itrf       = FrameFacade(FramesFactory.getITRF(IERSConventions.IERS_2010, True),     None, None,                    None, "ITRF")

        t1 = FrameFacade.getTransform(ff_gcrf,  ff_qsw,  pivot, date, orbit)
        t2 = FrameFacade.getTransform(ff_qsw,   ff_qsw2, pivot, date, orbit)
        t3 = FrameFacade.getTransform(ff_qsw2,  ff_itrf, pivot, date, orbit)
        t4 = FrameFacade.getTransform(ff_itrf,  ff_gcrf, pivot, date, orbit)

        composed = Transform(date, Transform(date, Transform(date, t1, t2), t3), t4)

        translation = composed.getTranslation()
        rotation    = composed.getRotation().getMatrix()
        identity    = MatrixUtils.createRealIdentityMatrix(3).getData()

        self.assertAlmostEqual(0.0, translation.getX(), delta=2e-9)
        self.assertAlmostEqual(0.0, translation.getY(), delta=2e-9)
        self.assertAlmostEqual(0.0, translation.getZ(), delta=2e-9)
        for i in range(3):
            for j in range(3):
                self.assertAlmostEqual(identity[i][j], rotation[i][j], delta=2e-15)


if __name__ == '__main__':
    unittest.main()
