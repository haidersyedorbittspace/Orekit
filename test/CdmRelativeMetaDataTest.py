import math
import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.files.ccsds.ndm.cdm import (  # noqa: E402
    CdmRelativeMetadata, CdmRelativeMetadataKey, ScreenType, ScreenVolumeFrame, ScreenVolumeShape)
from org.orekit.time import AbsoluteDate  # noqa: E402


class CdmRelativeMetaDataTest(unittest.TestCase):

    def test_check_screen_volume_conditions(self):
        meta = CdmRelativeMetadata()
        meta.setScreenType(ScreenType.SHAPE)

        try:
            meta.checkScreenVolumeConditions()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmRelativeMetadataKey.SCREEN_ENTRY_TIME, oe.getParts()[0])
        meta.setScreenEntryTime(AbsoluteDate.ARBITRARY_EPOCH)

        try:
            meta.checkScreenVolumeConditions()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmRelativeMetadataKey.SCREEN_EXIT_TIME, oe.getParts()[0])
        meta.setScreenExitTime(AbsoluteDate.ARBITRARY_EPOCH)

        try:
            meta.checkScreenVolumeConditions()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmRelativeMetadataKey.SCREEN_VOLUME_SHAPE, oe.getParts()[0])

        meta.setScreenVolumeShape(ScreenVolumeShape.SPHERE)
        try:
            meta.checkScreenVolumeConditions()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmRelativeMetadataKey.SCREEN_VOLUME_RADIUS, oe.getParts()[0])

        meta.setScreenVolumeShape(ScreenVolumeShape.SPHERE)
        meta.setScreenVolumeRadius(1.0)
        meta.checkScreenVolumeConditions()
        self.assertAlmostEqual(1.0, meta.getScreenVolumeRadius(), delta=0.0)

        for shape in [ScreenVolumeShape.BOX, ScreenVolumeShape.ELLIPSOID]:
            meta.setScreenVolumeShape(shape)
            meta.setScreenVolumeFrame(None)
            meta.setScreenVolumeX(float('nan'))
            meta.setScreenVolumeY(float('nan'))
            meta.setScreenVolumeZ(float('nan'))

            try:
                meta.checkScreenVolumeConditions()
                self.fail("an exception should have been thrown")
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
                self.assertEqual(CdmRelativeMetadataKey.SCREEN_VOLUME_FRAME, oe.getParts()[0])
            meta.setScreenVolumeFrame(ScreenVolumeFrame.RTN)

            try:
                meta.checkScreenVolumeConditions()
                self.fail("an exception should have been thrown")
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
                self.assertEqual(CdmRelativeMetadataKey.SCREEN_VOLUME_X, oe.getParts()[0])
            meta.setScreenVolumeX(1.0)

            try:
                meta.checkScreenVolumeConditions()
                self.fail("an exception should have been thrown")
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
                self.assertEqual(CdmRelativeMetadataKey.SCREEN_VOLUME_Y, oe.getParts()[0])
            meta.setScreenVolumeY(1.0)

            try:
                meta.checkScreenVolumeConditions()
                self.fail("an exception should have been thrown")
            except OrekitException as oe:
                self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
                self.assertEqual(CdmRelativeMetadataKey.SCREEN_VOLUME_Z, oe.getParts()[0])
            meta.setScreenVolumeZ(1.0)

        meta.setScreenType(ScreenType.PC)
        try:
            meta.checkScreenVolumeConditions()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmRelativeMetadataKey.SCREEN_PC_THRESHOLD, oe.getParts()[0])

        meta.setScreenType(ScreenType.PC_MAX)
        try:
            meta.checkScreenVolumeConditions()
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_MISSING_KEYWORD, oe.getSpecifier())
            self.assertEqual(CdmRelativeMetadataKey.SCREEN_PC_THRESHOLD, oe.getParts()[0])

        meta.setScreenPcThreshold(1.0)
        meta.checkScreenVolumeConditions()
        meta.setScreenType(ScreenType.PC)
        meta.checkScreenVolumeConditions()

        meta.setCollisionPercentile(None)
        self.assertIsNone(meta.getCollisionPercentile())


if __name__ == '__main__':
    unittest.main()
