import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.files.ccsds.ndm.cdm import CdmMetadataKey, SigmaEigenvectorsCovariance  # noqa: E402


class SigmaEigenvectorsCovarianceTest(unittest.TestCase):

    def test_conditions(self):
        cov = SigmaEigenvectorsCovariance(False)

        try:
            cov.validate(1.0)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_DATE_INVALID_PREAMBLE_FIELD, oe.getSpecifier())
            self.assertEqual(CdmMetadataKey.ALT_COV_TYPE, oe.getParts()[0])

        try:
            cov.setCsig3eigvec3(None)
            self.fail("an exception should have been thrown")
        except OrekitException as oe:
            self.assertEqual(OrekitMessages.CCSDS_DATE_INVALID_PREAMBLE_FIELD, oe.getSpecifier())
            self.assertEqual(CdmMetadataKey.ALT_COV_TYPE, oe.getParts()[0])

        cov = SigmaEigenvectorsCovariance(True)
        cov.setCsig3eigvec3(None)
        self.assertIsNone(cov.getCsig3eigvec3())


if __name__ == '__main__':
    unittest.main()
