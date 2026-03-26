import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/compressed-data")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, TimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, PVCoordinates  # noqa: E402


class TEMEProviderTest(unittest.TestCase):

    def test_vallado_teme_of_date(self):
        """Reference test from Vallado's Fundamentals of Astrodynamics and Applications (2007)."""
        t0 = AbsoluteDate(DateComponents(2000, 182),
                          TimeComponents(0.78495062 * Constants.JULIAN_DAY),
                          TimeScalesFactory.getUTC())

        pv_teme = PVCoordinates(
            Vector3D(-9060473.73569, 4658709.52502, 813686.73153),
            Vector3D(-2232.832783, -4110.453490, -3157.345433))

        # Values from Vallado's C++ companion code with 106 nutation terms
        pv_eme2000_ref = PVCoordinates(
            Vector3D(-9059941.5224999374914, 4659697.1225837596648, 813957.72947647583351),
            Vector3D(-2233.3476939179299769, -4110.1362849403413335, -3157.3941963060194738))

        t = FramesFactory.getTEME().getTransformTo(FramesFactory.getEME2000(), t0)
        pv_computed = t.transformPVCoordinates(pv_teme)
        delta = PVCoordinates(pv_computed, pv_eme2000_ref)
        self.assertAlmostEqual(0.0, delta.getPosition().getNorm(), delta=0.025)
        self.assertAlmostEqual(0.0, delta.getVelocity().getNorm(), delta=1.0e-4)


if __name__ == '__main__':
    unittest.main()
