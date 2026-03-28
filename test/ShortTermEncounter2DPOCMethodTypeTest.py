# ShortTermEncounter2DPOCMethodTypeTest.py
# Python translation of ShortTermEncounter2DPOCMethodTypeTest.java
# Tests ShortTermEncounter2DPOCMethodType enum: method retrieval and CCSDS type mapping.

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.ssa.collision.shorttermencounter.probability.twod import (  # noqa: E402
    ShortTermEncounter2DPOCMethodType,
    Alfano2005, Laas2015, Alfriend1999, Alfriend1999Max, Chan1997, Patera2005,
)
from org.orekit.files.ccsds.definitions import PocMethodType  # noqa: E402


class ShortTermEncounter2DPOCMethodTypeTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def testReturnAlfanoMethod(self):
        # GIVEN
        method_enum = ShortTermEncounter2DPOCMethodType.ALFANO_2005

        # WHEN
        method = method_enum.getMethod()
        ccsds_equivalent = method_enum.getCCSDSType()

        # THEN
        self.assertEqual("Alfano2005", method.getClass().getSimpleName())
        self.assertEqual(PocMethodType.ALFANO_2005, ccsds_equivalent)

    def testReturnLaasMethod(self):
        # GIVEN
        method_enum = ShortTermEncounter2DPOCMethodType.LAAS_2015

        # WHEN
        method = method_enum.getMethod()
        ccsds_equivalent = method_enum.getCCSDSType()

        # THEN
        self.assertEqual("Laas2015", method.getClass().getSimpleName())
        self.assertIsNone(ccsds_equivalent)

    def testReturnAlfriend1999Method(self):
        # GIVEN
        method_enum = ShortTermEncounter2DPOCMethodType.ALFRIEND_1999

        # WHEN
        method = method_enum.getMethod()
        ccsds_equivalent = method_enum.getCCSDSType()

        # THEN
        self.assertEqual("Alfriend1999", method.getClass().getSimpleName())
        self.assertEqual(PocMethodType.ALFRIEND_1999, ccsds_equivalent)

    def testReturnAlfriendMax1999Method(self):
        # GIVEN
        method_enum = ShortTermEncounter2DPOCMethodType.ALFRIEND_1999_MAX

        # WHEN
        method = method_enum.getMethod()
        ccsds_equivalent = method_enum.getCCSDSType()

        # THEN
        self.assertEqual("Alfriend1999Max", method.getClass().getSimpleName())
        self.assertIsNone(ccsds_equivalent)

    def testReturnChan1997Method(self):
        # GIVEN
        method_enum = ShortTermEncounter2DPOCMethodType.CHAN_1997

        # WHEN
        method = method_enum.getMethod()
        ccsds_equivalent = method_enum.getCCSDSType()

        # THEN
        self.assertEqual("Chan1997", method.getClass().getSimpleName())
        self.assertEqual(PocMethodType.CHAN_1997, ccsds_equivalent)

    def testReturnPatera2005Method(self):
        # GIVEN
        method_enum = ShortTermEncounter2DPOCMethodType.PATERA_2005

        # WHEN
        method = method_enum.getMethod()
        ccsds_equivalent = method_enum.getCCSDSType()

        # THEN
        self.assertEqual("Patera2005", method.getClass().getSimpleName())
        self.assertEqual(PocMethodType.PATERA_2005, ccsds_equivalent)

    def theConversionBetweenMethodAndMethodType(self):
        for method_type in ShortTermEncounter2DPOCMethodType.values():
            # GIVEN
            method = method_type.getMethod()

            # WHEN
            back_to_method_type = method.getType()

            # THEN
            self.assertEqual(method_type, back_to_method_type)


if __name__ == '__main__':
    unittest.main()
