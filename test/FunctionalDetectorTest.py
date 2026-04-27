"""
Translated from Java FunctionalDetectorTest.java
"""
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D
from org.hipparchus.ode.events import Action
from org.orekit.frames import FramesFactory
from org.orekit.orbits import CartesianOrbit
from org.orekit.propagation import SpacecraftState
from org.orekit.propagation.events import FunctionalDetector
from org.orekit.propagation.events.handlers import StopOnEvent
from org.orekit.time import AbsoluteDate
from org.orekit.utils import PVCoordinates


class FunctionalDetectorTest(unittest.TestCase):

    def testFunctionalDetector(self):
        # Python lambda as ToDoubleFunction<SpacecraftState>
        g = lambda state: float(state.getMass())  # noqa: E731
        handler = StopOnEvent()

        detector = (FunctionalDetector()
                    .withMaxIter(1)
                    .withThreshold(2)
                    .withMaxCheck(3.0)
                    .withHandler(handler)
                    .withFunction(g))

        self.assertEqual(1, detector.getMaxIterationCount())
        self.assertAlmostEqual(2.0, detector.getThreshold(), delta=0.0)
        self.assertAlmostEqual(3.0, detector.getMaxCheckInterval().currentInterval(None, True), delta=0.0)

        state = SpacecraftState(
            CartesianOrbit(
                PVCoordinates(Vector3D(1, 2, 3), Vector3D(4, 5, 6)),
                FramesFactory.getGCRF(),
                AbsoluteDate.CCSDS_EPOCH,
                4.0)).withMass(5.0)
        self.assertAlmostEqual(5.0, detector.g(state), delta=0.0)
        self.assertEqual(Action.STOP, detector.getHandler().eventOccurred(None, detector, False))


if __name__ == '__main__':
    unittest.main()
