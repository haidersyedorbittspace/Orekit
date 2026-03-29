import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.files.ccsds.definitions import OrbitRelativeFrame  # noqa: E402
from org.orekit.frames import LOFType  # noqa: E402


class OrbitRelativeFrameTest(unittest.TestCase):

    def test_orbit_relative_frame_definitions_and_lof_type_equivalent(self):
        eqw_inertial  = OrbitRelativeFrame.EQW_INERTIAL
        lvlh_rotating = OrbitRelativeFrame.LVLH_ROTATING
        lvlh_inertial = OrbitRelativeFrame.LVLH_INERTIAL
        lvlh          = OrbitRelativeFrame.LVLH
        nsw_rotating  = OrbitRelativeFrame.NSW_ROTATING
        nsw_inertial  = OrbitRelativeFrame.NSW_INERTIAL
        ntw_rotating  = OrbitRelativeFrame.NTW_ROTATING
        ntw_inertial  = OrbitRelativeFrame.NTW_INERTIAL
        pqw_inertial  = OrbitRelativeFrame.PQW_INERTIAL
        rsw_rotating  = OrbitRelativeFrame.RSW_ROTATING
        rsw_inertial  = OrbitRelativeFrame.RSW_INERTIAL
        rsw           = OrbitRelativeFrame.RSW
        ric           = OrbitRelativeFrame.RIC
        rtn           = OrbitRelativeFrame.RTN
        qsw           = OrbitRelativeFrame.QSW
        tnw_rotating  = OrbitRelativeFrame.TNW_ROTATING
        tnw_inertial  = OrbitRelativeFrame.TNW_INERTIAL
        tnw           = OrbitRelativeFrame.TNW
        sez_rotating  = OrbitRelativeFrame.SEZ_ROTATING
        sez_inertial  = OrbitRelativeFrame.SEZ_INERTIAL
        vnc_rotating  = OrbitRelativeFrame.VNC_ROTATING
        vnc_inertial  = OrbitRelativeFrame.VNC_INERTIAL

        eqw_inertial_lof  = eqw_inertial.getLofType()
        lvlh_rotating_lof = lvlh_rotating.getLofType()
        lvlh_inertial_lof = lvlh_inertial.getLofType()
        lvlh_lof          = lvlh.getLofType()
        nsw_rotating_lof  = nsw_rotating.getLofType()
        nsw_inertial_lof  = nsw_inertial.getLofType()
        ntw_rotating_lof  = ntw_rotating.getLofType()
        ntw_inertial_lof  = ntw_inertial.getLofType()
        pqw_inertial_lof  = pqw_inertial.getLofType()
        rsw_rotating_lof  = rsw_rotating.getLofType()
        rsw_inertial_lof  = rsw_inertial.getLofType()
        rsw_lof           = rsw.getLofType()
        ric_lof           = ric.getLofType()
        rtn_lof           = rtn.getLofType()
        qsw_lof           = qsw.getLofType()
        tnw_rotating_lof  = tnw_rotating.getLofType()
        tnw_inertial_lof  = tnw_inertial.getLofType()
        tnw_lof           = tnw.getLofType()
        sez_rotating_lof  = sez_rotating.getLofType()
        sez_inertial_lof  = sez_inertial.getLofType()
        vnc_rotating_lof  = vnc_rotating.getLofType()
        vnc_inertial_lof  = vnc_inertial.getLofType()

        self.assertEqual(eqw_inertial_lof.isQuasiInertial(),  eqw_inertial_lof.isQuasiInertial())
        self.assertEqual(lvlh_inertial.isQuasiInertial(),     lvlh_inertial_lof.isQuasiInertial())
        self.assertEqual(lvlh_inertial.isQuasiInertial(),     LOFType.VVLH_INERTIAL.isQuasiInertial())
        self.assertEqual(lvlh_rotating.isQuasiInertial(),     lvlh_rotating_lof.isQuasiInertial())
        self.assertEqual(lvlh_rotating.isQuasiInertial(),     LOFType.VVLH.isQuasiInertial())
        self.assertEqual(lvlh_rotating,                       LOFType.VVLH.toOrbitRelativeFrame())
        self.assertEqual(lvlh.isQuasiInertial(),              lvlh_lof.isQuasiInertial())
        self.assertIsNone(nsw_rotating_lof)
        self.assertIsNone(nsw_inertial_lof)
        self.assertEqual(ntw_rotating.isQuasiInertial(),      ntw_rotating_lof.isQuasiInertial())
        self.assertEqual(ntw_inertial_lof.isQuasiInertial(),  ntw_inertial_lof.isQuasiInertial())
        self.assertIsNone(pqw_inertial_lof)
        self.assertEqual(rsw_rotating.isQuasiInertial(),      rsw_rotating_lof.isQuasiInertial())
        self.assertEqual(rsw_inertial.isQuasiInertial(),      rsw_inertial_lof.isQuasiInertial())
        self.assertEqual(rsw.isQuasiInertial(),               rsw_lof.isQuasiInertial())
        self.assertEqual(ric.isQuasiInertial(),               ric_lof.isQuasiInertial())
        self.assertEqual(rtn.isQuasiInertial(),               rtn_lof.isQuasiInertial())
        self.assertEqual(qsw.isQuasiInertial(),               qsw_lof.isQuasiInertial())
        self.assertEqual(tnw_rotating.isQuasiInertial(),      tnw_rotating_lof.isQuasiInertial())
        self.assertEqual(tnw_inertial.isQuasiInertial(),      tnw_inertial_lof.isQuasiInertial())
        self.assertEqual(tnw.isQuasiInertial(),               tnw_lof.isQuasiInertial())
        self.assertIsNone(sez_rotating_lof)
        self.assertIsNone(sez_inertial_lof)
        self.assertEqual(vnc_rotating.isQuasiInertial(),      vnc_rotating_lof.isQuasiInertial())
        self.assertEqual(vnc_inertial.isQuasiInertial(),      vnc_inertial_lof.isQuasiInertial())

    def _assert_same_orbit_relative_frame(self, initial, converted):
        name = str(initial.name())
        if name in ('RSW', 'QSW', 'RTN', 'RIC'):
            self.assertEqual(OrbitRelativeFrame.RSW_INERTIAL, converted)
        elif name == 'LVLH':
            self.assertEqual(OrbitRelativeFrame.LVLH_INERTIAL, converted)
        elif name == 'TNW':
            self.assertEqual(OrbitRelativeFrame.TNW_INERTIAL, converted)
        else:
            self.assertEqual(initial, converted)

    def test_conversion_from_to_orbit_relative_frame_to_from_lof_type(self):
        for ccsds_frame in OrbitRelativeFrame.values():
            orekit_lof = ccsds_frame.getLofType()
            if orekit_lof is not None:
                converted = orekit_lof.toOrbitRelativeFrame()
                self._assert_same_orbit_relative_frame(ccsds_frame, converted)

    def test_error_thrown_when_converting_lvlh_lof_type(self):
        expected_msg = ("this LVLH local orbital frame uses a different definition, "
                        "please use LVLH_CCSDS instead")
        try:
            LOFType.LVLH.toOrbitRelativeFrame()
            self.fail("an exception should have been thrown")
        except OrekitException as e:
            self.assertEqual(expected_msg, e.getMessage())

        try:
            LOFType.LVLH_INERTIAL.toOrbitRelativeFrame()
            self.fail("an exception should have been thrown")
        except OrekitException as e:
            self.assertEqual(expected_msg, e.getMessage())


if __name__ == '__main__':
    unittest.main()
