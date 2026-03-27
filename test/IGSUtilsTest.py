# Python version translated from Java by Claude
# Original: org.orekit.gnss.IGSUtilsTest

import unittest

import jpype

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/gnss")

from org.orekit.gnss import IGSUtils  # noqa: E402
from org.orekit.frames import FramesFactory, ITRFVersion, Predefined  # noqa: E402
from org.orekit.frames import FactoryManagedFrame, VersionedITRF, EOPBasedTransformProvider  # noqa: E402
from org.orekit.utils import IERSConventions  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402


class IGSUtilsTest(unittest.TestCase):

    def setUp(self):
        # Java original uses Utils.setDataRoot("gnss")
        setup_orekit_curdir("resources/gnss")

    def _get_itrf_version(self, key):
        return jpype.JObject(IGSUtils.guessFrame(key), VersionedITRF).getITRFVersion()

    def _get_convention(self, key):
        frame = IGSUtils.guessFrame(key)
        provider = jpype.JObject(frame.getTransformProvider(), EOPBasedTransformProvider)
        return provider.getEOPHistory().getConventions()

    def test_itrf_version(self):
        self.assertEqual(ITRFVersion.ITRF_1996, self._get_itrf_version("ITRF96"))
        self.assertEqual(ITRFVersion.ITRF_2014, self._get_itrf_version("IGS14"))
        self.assertEqual(ITRFVersion.ITRF_2020, self._get_itrf_version("ITR20"))
        self.assertEqual(ITRFVersion.ITRF_2008, self._get_itrf_version("SLR08"))

    def test_unknown(self):
        self.assertEqual(Predefined.ITRF_CIO_CONV_2010_ACCURATE_EOP,
                         jpype.JObject(IGSUtils.guessFrame("UNDEF"), FactoryManagedFrame).getFactoryKey())
        self.assertEqual(Predefined.ITRF_CIO_CONV_2010_ACCURATE_EOP,
                         jpype.JObject(IGSUtils.guessFrame("WGS84"), FactoryManagedFrame).getFactoryKey())

    def test_iers_convention(self):
        self.assertEqual(IERSConventions.IERS_1996, self._get_convention("ITRF88"))
        self.assertEqual(IERSConventions.IERS_1996, self._get_convention("ITRF89"))
        self.assertEqual(IERSConventions.IERS_1996, self._get_convention("ITRF96"))
        self.assertEqual(IERSConventions.IERS_1996, self._get_convention("ITRF00"))
        self.assertEqual(IERSConventions.IERS_2003, self._get_convention("ITRF05"))
        self.assertEqual(IERSConventions.IERS_2003, self._get_convention("ITRF08"))
        self.assertEqual(IERSConventions.IERS_2010, self._get_convention("ITRF14"))
        self.assertEqual(IERSConventions.IERS_2010, self._get_convention("ITRF20"))

    def test_gcrf(self):
        self.assertIsNone(IGSUtils.guessFrame("GCRF").getParent())
        self.assertIsNone(IGSUtils.guessFrame(" GCRF").getParent())
        self.assertIsNone(IGSUtils.guessFrame("GCRF ").getParent())

    def test_eme2000(self):
        self.assertEqual(FramesFactory.getEME2000(), IGSUtils.guessFrame("EME00"))
        self.assertEqual(FramesFactory.getEME2000(), IGSUtils.guessFrame("EME2K"))

    def test_itrf_names(self):
        self.assertEqual("IGS89", IGSUtils.frameName(FramesFactory.getITRF(ITRFVersion.ITRF_1989,
                                                                             IERSConventions.IERS_2010, False)))
        self.assertEqual("IGS96", IGSUtils.frameName(FramesFactory.getITRF(ITRFVersion.ITRF_1996,
                                                                             IERSConventions.IERS_2010, False)))
        self.assertEqual("IGS00", IGSUtils.frameName(FramesFactory.getITRF(ITRFVersion.ITRF_2000,
                                                                             IERSConventions.IERS_2010, False)))
        self.assertEqual("IGS05", IGSUtils.frameName(FramesFactory.getITRF(ITRFVersion.ITRF_2005,
                                                                             IERSConventions.IERS_2010, False)))
        self.assertEqual("IGS14", IGSUtils.frameName(FramesFactory.getITRF(ITRFVersion.ITRF_2014,
                                                                             IERSConventions.IERS_2010, False)))
        self.assertEqual("IGS20", IGSUtils.frameName(FramesFactory.getITRF(ITRFVersion.ITRF_2020,
                                                                             IERSConventions.IERS_2010, False)))

    def test_inertial_names(self):
        self.assertEqual("GCRF",  IGSUtils.frameName(FramesFactory.getGCRF()))
        self.assertEqual("EME2K", IGSUtils.frameName(FramesFactory.getEME2000()))

    def test_unsupported_frame(self):
        try:
            IGSUtils.frameName(FramesFactory.getMOD(IERSConventions.IERS_2010))
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.FRAME_NOT_ALLOWED, oe.getSpecifier())
            self.assertEqual("MOD/2010", oe.getParts()[0])


if __name__ == '__main__':
    unittest.main()
