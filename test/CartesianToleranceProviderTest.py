import unittest
import jpype
from jpype import JImplements, JOverride
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import CartesianOrbit  # noqa: E402
from org.orekit.propagation import CartesianToleranceProvider  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import AbsolutePVCoordinates, PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


@JImplements('org.orekit.propagation.CartesianToleranceProvider')
class TestProvider:
    def __init__(self, absolute_tolerances, relative_tolerances):
        self._abs = absolute_tolerances
        self._rel = relative_tolerances

    @JOverride
    def getTolerances(self, position, velocity):
        from jpype import JArray, JDouble  # noqa: E402
        abs_arr = JArray(JDouble)(self._abs)
        rel_arr = JArray(JDouble)(self._rel)
        return JArray(JArray(JDouble))([abs_arr, rel_arr])


class CartesianToleranceProviderTest(unittest.TestCase):

    def test_of_dp(self):
        dP = 1.0
        tolerance_provider = CartesianToleranceProvider.of(dP)
        tolerances = tolerance_provider.getTolerances(Vector3D.ZERO, Vector3D.ZERO)
        self.assertAlmostEqual(dP, tolerances[0][0])
        self.assertAlmostEqual(dP, tolerances[0][1])
        self.assertAlmostEqual(dP, tolerances[0][2])
        self.assertAlmostEqual(CartesianToleranceProvider.DEFAULT_ABSOLUTE_MASS_TOLERANCE,
                               tolerances[0][6])
        for i in range(len(tolerances[0])):
            self.assertGreater(float(tolerances[1][i]), 0.0)

    def test_of_dp_dv_dm(self):
        dP = 1.0
        dV = 2.0
        dM = 3.0
        tolerance_provider = CartesianToleranceProvider.of(dP, dV, dM)
        unit_vector = Vector3D.MINUS_I
        tolerances = tolerance_provider.getTolerances(unit_vector, unit_vector)
        self.assertAlmostEqual(dP, tolerances[0][0])
        self.assertAlmostEqual(dP, tolerances[0][1])
        self.assertAlmostEqual(dP, tolerances[0][2])
        self.assertAlmostEqual(dV, tolerances[0][3])
        self.assertAlmostEqual(dV, tolerances[0][4])
        self.assertAlmostEqual(dV, tolerances[0][5])
        self.assertAlmostEqual(dM, tolerances[0][6])
        for i in range(6):
            self.assertAlmostEqual(float(tolerances[1][i]), float(tolerances[0][i]))
        self.assertGreater(float(tolerances[1][6]), 0.0)

    def test_get_tolerances_cartesian_orbit(self):
        abs_tols = [1.0] * 7
        rel_tols = [2.0] * 7
        provider = TestProvider(abs_tols, rel_tols)

        position = Vector3D(-29536113.0, 30329259.0, -100125.0)
        velocity = Vector3D(-2194.0, -2141.0, -8.0)
        pv = PVCoordinates(position, velocity)
        orbit = CartesianOrbit(pv, FramesFactory.getEME2000(), AbsoluteDate.J2000_EPOCH, 3.9860047e14)

        actual_tolerances = CartesianToleranceProvider.getTolerances(provider, orbit)
        for i in range(7):
            self.assertAlmostEqual(abs_tols[i], float(actual_tolerances[0][i]))
            self.assertAlmostEqual(rel_tols[i], float(actual_tolerances[1][i]))

    def test_get_tolerances_absolute_pv(self):
        abs_tols = [1.0] * 7
        rel_tols = [2.0] * 7
        provider = TestProvider(abs_tols, rel_tols)

        abs_pv = AbsolutePVCoordinates(
            FramesFactory.getEME2000(),
            TimeStampedPVCoordinates(AbsoluteDate.ARBITRARY_EPOCH, PVCoordinates()))

        actual_tolerances = CartesianToleranceProvider.getTolerances(provider, abs_pv)
        for i in range(7):
            self.assertAlmostEqual(abs_tols[i], float(actual_tolerances[0][i]))
            self.assertAlmostEqual(rel_tols[i], float(actual_tolerances[1][i]))


if __name__ == '__main__':
    unittest.main()
