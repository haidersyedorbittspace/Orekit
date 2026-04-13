"""Python translation of org.orekit.gnss.antenna.SatelliteTypeTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.gnss.antenna import SatelliteType  # noqa: E402
from org.orekit.gnss.attitude import (  # noqa: E402
    BeidouGeo,
    BeidouIGSO,
    BeidouMeo,
    GPSBlockIIA,
    GPSBlockIIF,
    GPSBlockIIR,
    Galileo,
    GenericGNSS,
    Glonass,
)
from org.orekit.time import AbsoluteDate  # noqa: E402


class SatelliteTypeTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_attitude_types(self):
        for sat_type in SatelliteType.values():
            provider = sat_type.buildAttitudeProvider(
                AbsoluteDate.J2000_EPOCH,
                AbsoluteDate.J2000_EPOCH.shiftedBy(3600.0),
                CelestialBodyFactory.getSun(),
                FramesFactory.getEME2000(),
                1,
            )

            if sat_type in (
                SatelliteType.BEIDOU_3I,
                SatelliteType.BEIDOU_3M_SECM,
                SatelliteType.BEIDOU_3SI_SECM,
                SatelliteType.BEIDOU_3SI_CAST,
                SatelliteType.BEIDOU_3G_CAST,
                SatelliteType.BEIDOU_3M_CAST,
                SatelliteType.BEIDOU_3SM_CAST,
                SatelliteType.GALILEO_0A,
                SatelliteType.GALILEO_0B,
                SatelliteType.GALILEO_1,
                SatelliteType.GALILEO_2,
            ):
                self.assertEqual(Galileo.class_, provider.getClass())
            elif sat_type == SatelliteType.BEIDOU_2G:
                self.assertEqual(BeidouGeo.class_, provider.getClass())
            elif sat_type == SatelliteType.BEIDOU_2I:
                self.assertEqual(BeidouIGSO.class_, provider.getClass())
            elif sat_type == SatelliteType.BEIDOU_2M:
                self.assertEqual(BeidouMeo.class_, provider.getClass())
            elif sat_type in (SatelliteType.BLOCK_I, SatelliteType.BLOCK_II, SatelliteType.BLOCK_IIA):
                self.assertEqual(GPSBlockIIA.class_, provider.getClass())
            elif sat_type in (SatelliteType.BLOCK_IIR_A, SatelliteType.BLOCK_IIR_B, SatelliteType.BLOCK_IIR_M):
                self.assertEqual(GPSBlockIIR.class_, provider.getClass())
            elif sat_type in (SatelliteType.BLOCK_IIF, SatelliteType.BLOCK_IIIA):
                self.assertEqual(GPSBlockIIF.class_, provider.getClass())
            elif sat_type in (SatelliteType.GLONASS, SatelliteType.GLONASS_M, SatelliteType.GLONASS_K1, SatelliteType.GLONASS_K2):
                self.assertEqual(Glonass.class_, provider.getClass())
            else:
                self.assertEqual(GenericGNSS.class_, provider.getClass())


if __name__ == '__main__':
    unittest.main()
