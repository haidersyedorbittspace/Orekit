"""Python translation of org.orekit.utils.FrameAdapterTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import FieldVector3D, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64Field  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, FieldAbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, FrameAdapter  # noqa: E402


class FrameAdapterTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_double(self):
        eme2000 = FramesFactory.getEME2000()
        moon = CelestialBodyFactory.getMoon()
        moon_frame = moon.getBodyOrientedFrame()
        moon_pv_provider = FrameAdapter(moon_frame)

        t0 = AbsoluteDate("2000-01-22T13:30:00", TimeScalesFactory.getUTC())
        max_p = 0.0
        max_v = 0.0
        max_a = 0.0
        dt = 0.0
        while dt < Constants.JULIAN_DAY:
            t = t0.shiftedBy(dt)
            pv_ref = moon.getPVCoordinates(t, eme2000)
            pv_adapted = moon_pv_provider.getPVCoordinates(t, eme2000)
            max_p = max(max_p, Vector3D.distance(pv_ref.getPosition(), pv_adapted.getPosition()))
            max_v = max(max_v, Vector3D.distance(pv_ref.getVelocity(), pv_adapted.getVelocity()))
            max_a = max(max_a, Vector3D.distance(pv_ref.getAcceleration(), pv_adapted.getAcceleration()))
            dt += 60.0
        self.assertAlmostEqual(0.0, max_p, delta=8.2e-7)
        self.assertAlmostEqual(0.0, max_v, delta=2.9e-12)
        self.assertAlmostEqual(0.0, max_a, delta=1.1e-17)

    def test_field(self):
        field = Binary64Field.getInstance()
        eme2000 = FramesFactory.getEME2000()
        moon = CelestialBodyFactory.getMoon()
        moon_frame = moon.getBodyOrientedFrame()
        moon_pv_provider = FrameAdapter(moon_frame)

        t0 = FieldAbsoluteDate(field, AbsoluteDate("2000-01-22T13:30:00", TimeScalesFactory.getUTC()))
        max_p = field.getZero()
        max_v = field.getZero()
        max_a = field.getZero()
        dt = 0.0
        while dt < Constants.JULIAN_DAY:
            t = t0.shiftedBy(dt)
            pv_ref = moon.getPVCoordinates(t, eme2000)
            pv_adapted = moon_pv_provider.getPVCoordinates(t, eme2000)
            max_p = max(max_p, FieldVector3D.distance(pv_ref.getPosition(), pv_adapted.getPosition()), key=lambda x: x.getReal())
            max_v = max(max_v, FieldVector3D.distance(pv_ref.getVelocity(), pv_adapted.getVelocity()), key=lambda x: x.getReal())
            max_a = max(max_a, FieldVector3D.distance(pv_ref.getAcceleration(), pv_adapted.getAcceleration()), key=lambda x: x.getReal())
            dt += 60.0
        self.assertAlmostEqual(0.0, max_p.getReal(), delta=8.2e-7)
        self.assertAlmostEqual(0.0, max_v.getReal(), delta=2.9e-12)
        self.assertAlmostEqual(0.0, max_a.getReal(), delta=1.1e-17)

    def test_get_position_field(self):
        eme2000 = FramesFactory.getEME2000()
        moon_frame = CelestialBodyFactory.getMoon().getBodyOrientedFrame()
        moon_pv_provider = FrameAdapter(moon_frame)
        date = AbsoluteDate.ARBITRARY_EPOCH
        field_date = FieldAbsoluteDate(Binary64Field.getInstance(), date)
        field_position = moon_pv_provider.getPosition(field_date, eme2000)
        self.assertEqual(moon_pv_provider.getPosition(date, eme2000), field_position.toVector3D())


if __name__ == "__main__":
    unittest.main()
