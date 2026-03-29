import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.files.ccsds.definitions import BodyFacade, CenterName, FrameFacade  # noqa: E402
from org.orekit.files.ccsds.ndm.cdm import AltCovarianceType, CdmMetadata, CdmMetadataKey  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.utils import IERSConventions  # noqa: E402


class CdmMetaDataTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_get_frame(self):
        meta = CdmMetadata()

        try:
            meta.getFrame()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_INVALID_FRAME, oe.getSpecifier())
            self.assertEqual("No reference frame", str(oe.getParts()[0]))

        try:
            meta.setOrbitCenter(BodyFacade("dummy center", None))
            meta.getFrame()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.NO_DATA_LOADED_FOR_CELESTIAL_BODY, oe.getSpecifier())
            self.assertEqual("No Orbit center name", str(oe.getParts()[0]))

        meta.setOrbitCenter(BodyFacade.create(CenterName.MARS))
        try:
            meta.setRefFrame(FrameFacade(None, None, None, None, "dummy frame"))
            meta.getFrame()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_INVALID_FRAME, oe.getSpecifier())
            self.assertEqual("dummy frame", str(oe.getParts()[0]))

        meta.setRefFrame(FrameFacade.map(CelestialBodyFactory.getMars().getInertiallyOrientedFrame()))
        self.assertEqual(CelestialBodyFactory.getMars().getInertiallyOrientedFrame(), meta.getFrame())

        icrf = FramesFactory.getICRF()
        meta.setOrbitCenter(BodyFacade.create(CenterName.SOLAR_SYSTEM_BARYCENTER))
        meta.setRefFrame(FrameFacade.map(icrf))
        self.assertEqual(icrf, meta.getFrame())

    def test_set_alt_cov_ref_frame(self):
        meta = CdmMetadata()
        alt_cov_ref_frame = FrameFacade(None, None, None, None, None)

        try:
            meta.setAltCovRefFrame(alt_cov_ref_frame)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmMetadataKey.ALT_COV_TYPE, oe.getParts()[0])

        meta.setAltCovType(AltCovarianceType.CSIG3EIGVEC3)
        try:
            meta.setAltCovRefFrame(alt_cov_ref_frame)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_INVALID_FRAME, oe.getSpecifier())
            self.assertIsNone(oe.getParts()[0])

        icrf_facade = FrameFacade.map(FramesFactory.getICRF())
        try:
            meta.setAltCovRefFrame(icrf_facade)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_INVALID_FRAME, oe.getSpecifier())
            self.assertEqual(icrf_facade.getName(), str(oe.getParts()[0]))

        gcrf_facade = FrameFacade.map(FramesFactory.getGCRF())
        meta.setAltCovRefFrame(gcrf_facade)
        self.assertEqual(gcrf_facade, meta.getAltCovRefFrame())

        eme2000_facade = FrameFacade.map(FramesFactory.getEME2000())
        meta.setAltCovRefFrame(eme2000_facade)
        self.assertEqual(eme2000_facade, meta.getAltCovRefFrame())

        itrf_facade = FrameFacade.map(FramesFactory.getITRF(IERSConventions.IERS_2010, True))
        meta.setAltCovRefFrame(itrf_facade)
        self.assertEqual(itrf_facade, meta.getAltCovRefFrame())


if __name__ == '__main__':
    unittest.main()
