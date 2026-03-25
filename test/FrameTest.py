# Python version translated from Java by Claude
# Original: org.orekit.frames.FrameTest

import math
import random
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Rotation, Vector3D  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.frames import Frame, FramesFactory, TopocentricFrame, Transform  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, IERSConventions, PVCoordinates  # noqa: E402


def _random_transform(rng):
    """Build a random composite Transform using translation and/or rotation steps."""
    t = Transform.IDENTITY
    for _ in range(rng.randint(0, 9)):
        if rng.random() < 0.5:
            u = Vector3D(rng.random() * 1000.0,
                         rng.random() * 1000.0,
                         rng.random() * 1000.0)
            t = Transform(t.getDate(), t, Transform(t.getDate(), u))
        else:
            q0 = rng.random() * 2 - 1
            q1 = rng.random() * 2 - 1
            q2 = rng.random() * 2 - 1
            q3 = rng.random() * 2 - 1
            q = math.sqrt(q0*q0 + q1*q1 + q2*q2 + q3*q3)
            r = Rotation(q0/q, q1/q, q2/q, q3/q, False)
            t = Transform(t.getDate(), t, Transform(t.getDate(), r))
    return t


def _check_no_transform(test_case, transform, rng):
    for _ in range(100):
        a = Vector3D(rng.random(), rng.random(), rng.random())
        b = transform.transformVector(a)
        test_case.assertAlmostEqual(0.0, a.subtract(b).getNorm(), delta=1.0e-10)
        c = transform.transformPosition(a)
        test_case.assertAlmostEqual(0.0, a.subtract(c).getNorm(), delta=1.0e-10)


class FrameTest(unittest.TestCase):

    def test_same_frame_root(self):
        rng = random.Random(0x29448c7d58b95565)
        frame = FramesFactory.getEME2000()
        _check_no_transform(self, frame.getTransformTo(frame, AbsoluteDate()), rng)
        self.assertTrue(frame.getDepth() > 0)
        self.assertEqual(frame.getParent().getDepth() + 1, frame.getDepth())

    def test_same_frame_no_root(self):
        rng = random.Random(0xc6e88d0f53e29116)
        t = _random_transform(rng)
        frame = Frame(FramesFactory.getEME2000(), t, None, True)
        _check_no_transform(self, frame.getTransformTo(frame, AbsoluteDate()), rng)

    def test_similar_frames(self):
        rng = random.Random(0x1b868f67a83666e5)
        t = _random_transform(rng)
        frame1 = Frame(FramesFactory.getEME2000(), t, None, True)
        frame2 = Frame(FramesFactory.getEME2000(), t, None, False)
        _check_no_transform(self, frame1.getTransformTo(frame2, AbsoluteDate()), rng)

    def test_from_parent(self):
        rng = random.Random(0xb92fba1183fe11b8)
        from_eme2000 = _random_transform(rng)
        frame = Frame(FramesFactory.getEME2000(), from_eme2000, None)
        to_eme2000 = frame.getTransformTo(FramesFactory.getEME2000(), AbsoluteDate())
        combined = Transform(from_eme2000.getDate(), from_eme2000, to_eme2000)
        _check_no_transform(self, combined, rng)

    def test_decomposed_transform(self):
        rng = random.Random(0xb7d1a155e726da57)
        t1 = _random_transform(rng)
        t2 = _random_transform(rng)
        t3 = _random_transform(rng)
        frame1 = Frame(FramesFactory.getEME2000(),
                       Transform(t1.getDate(), Transform(t1.getDate(), t1, t2), t3),
                       None)
        frame2 = Frame(Frame(Frame(FramesFactory.getEME2000(), t1, None), t2, None), t3, None)
        _check_no_transform(self, frame1.getTransformTo(frame2, AbsoluteDate()), rng)

    def test_find_common(self):
        rng = random.Random(0xb7d1a155e726da57)
        t1 = _random_transform(rng)
        t2 = _random_transform(rng)
        t3 = _random_transform(rng)
        r1 = Frame(FramesFactory.getEME2000(), t1, "R1")
        r2 = Frame(r1, t2, "R2")
        r3 = Frame(r2, t3, "R3")
        self.assertTrue(r1.getDepth() > 0)
        self.assertEqual(r1.getDepth() + 1, r2.getDepth())
        self.assertEqual(r2.getDepth() + 1, r3.getDepth())

        T = r1.getTransformTo(r3, AbsoluteDate())
        S = Transform(t2.getDate(), t2, t3)
        _check_no_transform(self, Transform(T.getDate(), T, S.getInverse()), rng)

    def test_depth_and_ancestor(self):
        rng = random.Random(0x01f8d3b944123044)
        root = Frame.getRoot()

        f1 = Frame(root, _random_transform(rng), "f1")
        f2 = Frame(f1,   _random_transform(rng), "f2")
        f3 = Frame(f1,   _random_transform(rng), "f3")
        f4 = Frame(f2,   _random_transform(rng), "f4")
        f5 = Frame(f3,   _random_transform(rng), "f5")
        f6 = Frame(f5,   _random_transform(rng), "f6")

        self.assertEqual(0, root.getDepth())
        self.assertEqual(1, f1.getDepth())
        self.assertEqual(2, f2.getDepth())
        self.assertEqual(2, f3.getDepth())
        self.assertEqual(3, f4.getDepth())
        self.assertEqual(3, f5.getDepth())
        self.assertEqual(4, f6.getDepth())

        self.assertEqual(root, f1.getAncestor(1))
        self.assertEqual(root, f6.getAncestor(4))
        self.assertEqual(f1, f6.getAncestor(3))
        self.assertEqual(f3, f6.getAncestor(2))
        self.assertEqual(f5, f6.getAncestor(1))
        self.assertEqual(f6, f6.getAncestor(0))

        with self.assertRaises(Exception):
            f6.getAncestor(5)

    def test_is_child_of(self):
        rng = random.Random(0xb7d1a155e726da78)
        eme2000 = FramesFactory.getEME2000()

        f1 = Frame(eme2000, _random_transform(rng), "f1")
        f2 = Frame(f1,      _random_transform(rng), "f2")
        f4 = Frame(f2,      _random_transform(rng), "f4")
        f5 = Frame(f4,      _random_transform(rng), "f5")
        f6 = Frame(eme2000, _random_transform(rng), "f6")
        f7 = Frame(f6,      _random_transform(rng), "f7")
        Frame(f6,           _random_transform(rng), "f8")  # f8 created but not queried
        f9 = Frame(f7,      _random_transform(rng), "f9")

        self.assertFalse(eme2000.isChildOf(f5))
        self.assertTrue(f5.isChildOf(f1))
        self.assertTrue(f9.isChildOf(eme2000))
        self.assertFalse(f4.isChildOf(f4))
        self.assertFalse(f9.isChildOf(f5))
        self.assertFalse(eme2000.isChildOf(eme2000))

    def test_h0m9(self):
        utc = TimeScalesFactory.getUTC()
        h0 = AbsoluteDate("2010-07-01T10:42:09", utc)
        itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        rotating_pad = TopocentricFrame(
            OneAxisEllipsoid(Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                             Constants.WGS84_EARTH_FLATTENING,
                             itrf),
            GeodeticPoint(math.radians(5.0), math.radians(-100.0), 0.0),
            "launch pad")

        h0m9 = h0.shiftedBy(-9.0)
        eme2000 = FramesFactory.getEME2000()
        frozen_launch = rotating_pad.getFrozenFrame(eme2000, h0m9, "launch frame")

        p_eme2000 = Vector3D(-29536113.0, 30329259.0, -100125.0)
        v_eme2000 = Vector3D(-2194.0, -2141.0, -8.0)
        pv_eme2000 = PVCoordinates(p_eme2000, v_eme2000)
        pv_h0m9 = eme2000.getTransformTo(frozen_launch, h0m9).transformPVCoordinates(pv_eme2000)
        self.assertAlmostEqual(v_eme2000.getNorm(), pv_h0m9.getVelocity().getNorm(), delta=1.0e-6)

        # frozen w.r.t. EME2000 → constant angle a1; rotates w.r.t. pad → varying angle a2
        min_a1 = float('inf')
        max_a1 = float('-inf')
        min_a2 = float('inf')
        max_a2 = float('-inf')
        dt = 0.0
        while dt < 86164:
            date = h0m9.shiftedBy(dt)
            a1 = frozen_launch.getTransformTo(eme2000,       date).getRotation().getAngle()
            a2 = frozen_launch.getTransformTo(rotating_pad,  date).getRotation().getAngle()
            min_a1 = min(min_a1, a1)
            max_a1 = max(max_a1, a1)
            min_a2 = min(min_a2, a2)
            max_a2 = max(max_a2, a2)
            dt += 300.0

        self.assertAlmostEqual(0.0, max_a1 - min_a1, delta=1.0e-12)
        self.assertAlmostEqual(math.pi, max_a2 - min_a2, delta=0.01)

    def test_get_kinematic_transform_to(self):
        old_frame = FramesFactory.getEME2000()
        new_frame = FramesFactory.getGCRF()
        date = AbsoluteDate.ARBITRARY_EPOCH

        kinematic = old_frame.getKinematicTransformTo(new_frame, date)
        transform = old_frame.getTransformTo(new_frame, date)

        self.assertEqual(date, kinematic.getDate())
        self.assertEqual(transform.getCartesian().getPosition(), kinematic.getTranslation())
        self.assertEqual(transform.getCartesian().getVelocity(), kinematic.getVelocity())
        self.assertAlmostEqual(0.0,
                               Rotation.distance(transform.getRotation(), kinematic.getRotation()),
                               delta=0.0)
        self.assertEqual(transform.getRotationRate(), kinematic.getRotationRate())


if __name__ == '__main__':
    unittest.main()
