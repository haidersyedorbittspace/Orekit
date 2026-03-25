# Python version translated from Java by Claude
# Original: org.orekit.geometry.fov.DoubleDihedraFieldOfViewTest

import math
import unittest

from jpype import JLong

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.random import UnitSphereRandomVectorGenerator, Well1024a  # noqa: E402
from org.orekit.geometry.fov import (DoubleDihedraFieldOfView,  # noqa: E402
                                      PolygonalFieldOfView)
from org.orekit.geometry.fov.PolygonalFieldOfView import DefiningConeType  # noqa: E402
from org.orekit.propagation.events import VisibilityTrigger  # noqa: E402


class DoubleDihedraFieldOfViewTest(unittest.TestCase):

    def test_dihedral_field_of_view(self):
        max_error = 0.0
        alpha1 = 0.0
        while alpha1 < 0.5 * math.pi:
            alpha2 = 0.0
            while alpha2 < 0.5 * math.pi:
                fov = DoubleDihedraFieldOfView(Vector3D.PLUS_I,
                                              Vector3D.PLUS_K, alpha1,
                                              Vector3D.PLUS_J, alpha2,
                                              0.125)
                eta = math.acos(math.sin(alpha1) * math.sin(alpha2))
                theoretical_area = 2 * math.pi - 4 * eta
                error = theoretical_area - fov.getZone().getSize()
                max_error = max(abs(error), max_error)
                self.assertAlmostEqual(0.125, fov.getMargin(), delta=1.0e-15)
                alpha2 += 0.1
            alpha1 += 0.1
        self.assertAlmostEqual(0.0, max_error, delta=4.0e-15)

    def test_too_wide_dihedral_field_of_view(self):
        too_large = 1.6
        with self.assertRaises(Exception):
            DoubleDihedraFieldOfView(Vector3D.PLUS_I,
                                     Vector3D.PLUS_K, 0.1,
                                     Vector3D.PLUS_J, too_large,
                                     0.125)

    def test_square(self):
        square1 = DoubleDihedraFieldOfView(Vector3D.PLUS_K,
                                           Vector3D.PLUS_I, 0.25,
                                           Vector3D.MINUS_J, 0.25,
                                           0.0)
        square2 = PolygonalFieldOfView(Vector3D.PLUS_K,
                                       DefiningConeType.INSIDE_CONE_TOUCHING_POLYGON_AT_EDGES_MIDDLE,
                                       Vector3D.PLUS_I, 0.25, 4, 0.0)

        self.assertAlmostEqual(square1.getZone().getSize(),
                               square2.getZone().getSize(), delta=1.0e-15)
        self.assertAlmostEqual(square1.getZone().getBoundarySize(),
                               square2.getZone().getBoundarySize(), delta=1.0e-15)

        rng = UnitSphereRandomVectorGenerator(3, Well1024a(JLong(0x17df21c7598b114b)))
        for _ in range(1000):
            v = Vector3D(rng.nextVector()).scalarMultiply(1.0e6)
            self.assertAlmostEqual(
                square1.offsetFromBoundary(v, 0.125, VisibilityTrigger.VISIBLE_ONLY_WHEN_FULLY_IN_FOV),
                square2.offsetFromBoundary(v, 0.125, VisibilityTrigger.VISIBLE_ONLY_WHEN_FULLY_IN_FOV),
                delta=2.6e-15)


if __name__ == '__main__':
    unittest.main()
