# Python version translated from Java by Claude
# Original: org.orekit.propagation.semianalytical.dsst.forces.DSSTNewtonianAttractionTest

import unittest

import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources/regular-data")

from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import EquinoctialOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.semianalytical.dsst.forces import DSSTNewtonianAttraction  # noqa: E402
from org.orekit.propagation.semianalytical.dsst.utilities import AuxiliaryElements  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402

EPS = 1.0e-19


class DSSTNewtonianAttractionTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_get_mean_element_rate(self):
        earth_frame = FramesFactory.getEME2000()
        date = AbsoluteDate(2007, 4, 16, 0, 46, 42.400, TimeScalesFactory.getUTC())

        mu = 3.986004415e14
        orbit = EquinoctialOrbit(2.655989e7,
                                 2.719455286199036e-4,
                                 0.0041543085910249414,
                                 -0.3412974060023717,
                                 0.3960084733107685,
                                 FastMath.toRadians(44.2377),
                                 PositionAngleType.MEAN,
                                 earth_frame,
                                 date,
                                 mu)

        state = SpacecraftState(orbit)
        aux_elements = AuxiliaryElements(state.getOrbit(), 1)

        newton = DSSTNewtonianAttraction(mu)
        daidt = newton.getMeanElementRate(state, aux_elements, newton.getParameters())

        self.assertAlmostEqual(0.0,                    float(daidt[0]), delta=EPS)
        self.assertAlmostEqual(0.0,                    float(daidt[1]), delta=EPS)
        self.assertAlmostEqual(0.0,                    float(daidt[2]), delta=EPS)
        self.assertAlmostEqual(0.0,                    float(daidt[3]), delta=EPS)
        self.assertAlmostEqual(0.0,                    float(daidt[4]), delta=EPS)
        self.assertAlmostEqual(1.4585773985530907e-4,  float(daidt[5]), delta=EPS)


if __name__ == '__main__':
    unittest.main()
