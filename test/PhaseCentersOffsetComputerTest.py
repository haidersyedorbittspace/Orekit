import math
import unittest

from orekit_jpype import initVM
initVM()

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from jpype import JLong  # noqa: E402
from org.hipparchus.random import Well1024a  # noqa: E402
from org.orekit.estimation.measurements.modifiers import PhaseCentersOffsetComputer  # noqa: E402
from org.orekit.frames import Transform  # noqa: E402
from org.orekit.gnss.antenna import FrequencyPattern, OneDVariation  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import AngularCoordinates, PVCoordinates  # noqa: E402


class PhaseCentersOffsetComputerTest(unittest.TestCase):

    def setUp(self):
        self.emitter_to_inert = Transform(
            AbsoluteDate.ARBITRARY_EPOCH,
            PVCoordinates(Vector3D(0.0, -2.0, -2.0)),
            AngularCoordinates(Rotation(Vector3D.PLUS_I, Vector3D.PLUS_J,
                                        Vector3D.PLUS_K, Vector3D.MINUS_I)))

        self.assertEqual(0.0, Vector3D.distance(Vector3D(2, 2, 0),
                                                 self.emitter_to_inert.transformPosition(Vector3D.ZERO)),   1.0e-15)
        self.assertEqual(0.0, Vector3D.distance(Vector3D(2, 2, 1),
                                                 self.emitter_to_inert.transformPosition(Vector3D.PLUS_I)), 1.0e-15)
        self.assertEqual(0.0, Vector3D.distance(Vector3D(1, 2, 0),
                                                 self.emitter_to_inert.transformPosition(Vector3D.PLUS_J)), 1.0e-15)
        self.assertEqual(0.0, Vector3D.distance(Vector3D(2, 1, 0),
                                                 self.emitter_to_inert.transformPosition(Vector3D.PLUS_K)), 1.0e-15)

        self.receiver_to_inert = Transform(
            AbsoluteDate.ARBITRARY_EPOCH,
            PVCoordinates(Vector3D(0.0, 1.0, 0.0)),
            AngularCoordinates(Rotation.IDENTITY))
        self.assertEqual(0.0, Vector3D.distance(Vector3D(0, 1, 0),
                                                 self.receiver_to_inert.transformPosition(Vector3D.ZERO)),   1.0e-15)
        self.assertEqual(0.0, Vector3D.distance(Vector3D(1, 1, 0),
                                                 self.receiver_to_inert.transformPosition(Vector3D.PLUS_I)), 1.0e-15)
        self.assertEqual(0.0, Vector3D.distance(Vector3D(0, 2, 0),
                                                 self.receiver_to_inert.transformPosition(Vector3D.PLUS_J)), 1.0e-15)
        self.assertEqual(0.0, Vector3D.distance(Vector3D(0, 1, 1),
                                                 self.receiver_to_inert.transformPosition(Vector3D.PLUS_K)), 1.0e-15)

    def test_all_zero(self):
        computer = PhaseCentersOffsetComputer(FrequencyPattern.ZERO_CORRECTION,
                                              FrequencyPattern.ZERO_CORRECTION)
        random = Well1024a(JLong(0xb84f12fc3ba761d6))
        for _ in range(1000):
            e_transform = Transform(self.emitter_to_inert.getDate(), self.emitter_to_inert,
                                    self._random_transform(random, self.emitter_to_inert.getDate()))
            r_transform = Transform(self.receiver_to_inert.getDate(), self.receiver_to_inert,
                                    self._random_transform(random, self.receiver_to_inert.getDate()))
            self.assertAlmostEqual(0.0, computer.offset(e_transform, r_transform), delta=1.0e-15)

    def test_pcv_without_effect(self):
        computer = PhaseCentersOffsetComputer(
            FrequencyPattern(Vector3D.ZERO,
                             OneDVariation(0.0, math.pi, [0.0, 0.0])),
            FrequencyPattern(Vector3D.ZERO,
                             OneDVariation(0.0, math.pi, [0.0, 0.0])))
        random = Well1024a(JLong(0x787f77a831792a43))
        for _ in range(1000):
            e_transform = Transform(self.emitter_to_inert.getDate(), self.emitter_to_inert,
                                    self._random_transform(random, self.emitter_to_inert.getDate()))
            r_transform = Transform(self.receiver_to_inert.getDate(), self.receiver_to_inert,
                                    self._random_transform(random, self.receiver_to_inert.getDate()))
            self.assertAlmostEqual(0.0, computer.offset(e_transform, r_transform), delta=1.0e-15)

    def test_only_mean_offset(self):
        computer = PhaseCentersOffsetComputer(
            FrequencyPattern(Vector3D(0.0, -1.0, 1.0), None),
            FrequencyPattern(Vector3D(-1.0, 0.0, 0.0), None))
        self.assertAlmostEqual(4.0 - math.sqrt(5.0),
                               computer.offset(self.emitter_to_inert, self.receiver_to_inert),
                               delta=1.0e-15)

    def test_complete(self):
        pcv_e = -1.0
        while pcv_e < 1.0:
            pcv_r = -1.0
            while pcv_r < 1.0:
                computer = PhaseCentersOffsetComputer(
                    FrequencyPattern(Vector3D(0.0, -1.0, 1.0),
                                     OneDVariation(0.0, 0.5 * math.pi, [0.0, pcv_e, 10.0])),
                    FrequencyPattern(Vector3D(-1.0, 0.0, 0.0),
                                     OneDVariation(0.0, 0.5 * math.pi, [0.0, pcv_r, 12.0])))
                self.assertAlmostEqual(4.0 - math.sqrt(5.0) + pcv_e + pcv_r,
                                       computer.offset(self.emitter_to_inert, self.receiver_to_inert),
                                       delta=1.0e-15)
                pcv_r += 0.015625
            pcv_e += 0.015625

    def _random_transform(self, random, date):
        return Transform(date,
                         PVCoordinates(self._random_vector(random)),
                         AngularCoordinates(self._random_rotation(random)))

    def _random_vector(self, random):
        return Vector3D(random.nextDouble(), random.nextDouble(), random.nextDouble())

    def _random_rotation(self, random):
        return Rotation(random.nextDouble(), random.nextDouble(),
                        random.nextDouble(), random.nextDouble(), True)


if __name__ == '__main__':
    unittest.main()
