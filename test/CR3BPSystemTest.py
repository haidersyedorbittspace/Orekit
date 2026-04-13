"""Python translation of org.orekit.bodies.CR3BPSystemTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_data  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.bodies import CR3BPFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import AbsolutePVCoordinates, LagrangianPoints, PVCoordinates  # noqa: E402


class CR3BPSystemTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_data(["resources/cr3bp", "resources/regular-data"], from_pip_library=False)

    def test_cr3bp_system(self):
        date = AbsoluteDate.J2000_EPOCH
        time_scale = TimeScalesFactory.getUTC()
        syst = CR3BPFactory.getSunEarthCR3BP(date, time_scale)
        self.assertIsNotNone(syst.getDdim())
        self.assertIsNotNone(syst.getVdim())
        self.assertIsNotNone(syst.getTdim())

    def test_get_rotating_frame(self):
        date = AbsoluteDate.J2000_EPOCH
        time_scale = TimeScalesFactory.getUTC()
        self.assertIsNotNone(CR3BPFactory.getSunEarthCR3BP(date, time_scale).getRotatingFrame())

    def test_get_primary(self):
        date = AbsoluteDate.J2000_EPOCH
        time_scale = TimeScalesFactory.getUTC()
        self.assertIsNotNone(CR3BPFactory.getSunEarthCR3BP(date, time_scale).getPrimary())

    def test_get_secondary(self):
        date = AbsoluteDate.J2000_EPOCH
        time_scale = TimeScalesFactory.getUTC()
        self.assertIsNotNone(CR3BPFactory.getSunEarthCR3BP(date, time_scale).getSecondary())

    def test_get_mu(self):
        date = AbsoluteDate.J2000_EPOCH
        time_scale = TimeScalesFactory.getUTC()
        self.assertIsNotNone(CR3BPFactory.getSunJupiterCR3BP(date, time_scale).getMassRatio())

    def test_get_name(self):
        date = AbsoluteDate.J2000_EPOCH
        time_scale = TimeScalesFactory.getUTC()
        self.assertIsNotNone(CR3BPFactory.getSunEarthCR3BP(date, time_scale).getName())

    def test_get_l_pos(self):
        syst = CR3BPFactory.getEarthMoonCR3BP()

        l1 = syst.getLPosition(LagrangianPoints.L1)
        self.assertAlmostEqual(3.23E8, l1.getX() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(0.0, l1.getY() * syst.getDdim(), delta=1E3)
        self.assertAlmostEqual(0.0, l1.getZ() * syst.getDdim(), delta=1E3)

        l2 = syst.getLPosition(LagrangianPoints.L2)
        self.assertAlmostEqual(4.45E8, l2.getX() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(0.0, l2.getY() * syst.getDdim(), delta=1E3)
        self.assertAlmostEqual(0.0, l2.getZ() * syst.getDdim(), delta=1E3)

        l3 = syst.getLPosition(LagrangianPoints.L3)
        self.assertAlmostEqual(-3.86E8, l3.getX() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(0.0, l3.getY() * syst.getDdim(), delta=1E3)
        self.assertAlmostEqual(0.0, l3.getZ() * syst.getDdim(), delta=1E3)

        l4 = syst.getLPosition(LagrangianPoints.L4)
        self.assertAlmostEqual(1.87E8, l4.getX() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(3.32E8, l4.getY() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(0.0, l4.getZ() * syst.getDdim(), delta=1E3)

        l5 = syst.getLPosition(LagrangianPoints.L5)
        self.assertAlmostEqual(1.87E8, l5.getX() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(-3.32E8, l5.getY() * syst.getDdim(), delta=3E6)
        self.assertAlmostEqual(0.0, l5.getZ() * syst.getDdim(), delta=1E3)

    def test_get_gamma(self):
        time_scale = TimeScalesFactory.getUTC()
        date = AbsoluteDate(2020, 7, 5, 12, 0, 0.0, time_scale)
        syst = CR3BPFactory.getSunEarthCR3BP(date, time_scale)

        self.assertAlmostEqual(1.497655E9, syst.getGamma(LagrangianPoints.L1) * syst.getDdim(), delta=1E3)
        self.assertAlmostEqual(1.507691E9, syst.getGamma(LagrangianPoints.L2) * syst.getDdim(), delta=1E3)
        self.assertAlmostEqual(1.495981555E11, syst.getGamma(LagrangianPoints.L3) * syst.getDdim(), delta=9E3)

    def test_get_real_apv(self):
        time_scale = TimeScalesFactory.getUTC()
        initial_date = AbsoluteDate(1996, 6, 26, 0, 0, 0.0, time_scale)

        syst = CR3BPFactory.getSunEarthCR3BP(initial_date, time_scale)
        primary_body = syst.getPrimary()
        secondary_body = syst.getSecondary()

        pv0 = PVCoordinates(Vector3D(0, 0, 1), Vector3D(0, 0, 0))
        output_frame = secondary_body.getInertiallyOrientedFrame()

        primary_inertial_frame = primary_body.getInertiallyOrientedFrame()
        pv21 = secondary_body.getPVCoordinates(initial_date, primary_inertial_frame)

        dist12 = pv21.getPosition().getNorm()
        v_circular = FastMath.sqrt(secondary_body.getGM() / dist12)

        pv_dim = PVCoordinates(
            pv0.getPosition().add(Vector3D(syst.getMassRatio(), 0, 0)).scalarMultiply(dist12),
            pv0.getVelocity().scalarMultiply(v_circular),
        )

        c = Rotation(Vector3D.PLUS_I, Vector3D.PLUS_K, pv21.getPosition(), pv21.getMomentum()).getMatrix()
        theta = pv21.getMomentum().getNorm() / (dist12 * dist12)

        x = pv_dim.getPosition().getX()
        y = pv_dim.getPosition().getY()
        z = pv_dim.getPosition().getZ()
        vx = pv_dim.getVelocity().getX()
        vy = pv_dim.getVelocity().getY()
        vz = pv_dim.getVelocity().getZ()

        new_pos = Vector3D(
            c[0][0] * x + c[0][1] * y + c[0][2] * z,
            c[1][0] * x + c[1][1] * y + c[1][2] * z,
            c[2][0] * x + c[2][1] * y + c[2][2] * z,
        )
        vel0 = Vector3D(
            c[0][0] * vx + c[0][1] * vy + c[0][2] * vz,
            c[1][0] * vx + c[1][1] * vy + c[1][2] * vz,
            c[2][0] * vx + c[2][1] * vy + c[2][2] * vz,
        )
        add_vel = Vector3D(
            c[0][1] * x - c[0][0] * y,
            c[1][1] * x - c[1][0] * y,
            c[2][1] * x - c[2][0] * y,
        )
        new_vel = vel0.add(add_vel.scalarMultiply(theta))

        pv2 = PVCoordinates(new_pos, new_vel)
        primary_inertial_to_output = primary_inertial_frame.getTransformTo(output_frame, initial_date)
        pv_mat = primary_inertial_to_output.transformPVCoordinates(pv2)
        apv0 = AbsolutePVCoordinates(output_frame, initial_date, pv0)
        apv_trans = syst.getRealAPV(apv0, initial_date, output_frame)
        apv_trans_position = apv_trans.getPosition(initial_date, output_frame)
        apv_trans_velocity = apv_trans.getVelocity(initial_date, output_frame)

        self.assertAlmostEqual(pv_mat.getPosition().getX(), apv_trans_position.getX(), delta=1E-5)
        self.assertAlmostEqual(pv_mat.getPosition().getY(), apv_trans_position.getY(), delta=1E-15)
        self.assertAlmostEqual(pv_mat.getPosition().getZ(), apv_trans_position.getZ(), delta=1E-4)

        self.assertAlmostEqual(pv_mat.getVelocity().getX(), apv_trans_velocity.getX(), delta=1E-2)
        self.assertAlmostEqual(pv_mat.getVelocity().getY(), apv_trans_velocity.getY(), delta=4E-2)
        self.assertAlmostEqual(pv_mat.getVelocity().getZ(), apv_trans_velocity.getZ(), delta=2E-2)

        self.assertAlmostEqual(
            initial_date.durationFrom(AbsoluteDate.J2000_EPOCH),
            apv_trans.getDate().durationFrom(AbsoluteDate.J2000_EPOCH),
            delta=1E-10,
        )


if __name__ == '__main__':
    unittest.main()
