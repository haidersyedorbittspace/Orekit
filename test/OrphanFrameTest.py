# Python version translated from Java by Claude
# Original: org.orekit.frames.OrphanFrameTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.errors import OrekitMessages  # noqa: E402
from org.orekit.frames import FramesFactory, OrphanFrame, Transform  # noqa: E402


class OrphanFrameTest(unittest.TestCase):

    def test_not_attached(self):
        level0  = OrphanFrame("l0")
        level1a = OrphanFrame("l1A")
        level1b = OrphanFrame("l1B")
        level2  = OrphanFrame("l2")

        level0.addChild(level1a, Transform.IDENTITY, False)
        level0.addChild(level1b, Transform.IDENTITY, False)
        level1b.addChild(level2, Transform.IDENTITY, False)

        self.assertEqual(2, level0.getChildren().size())
        self.assertEqual(0, level1a.getChildren().size())
        self.assertEqual(1, level1b.getChildren().size())
        self.assertEqual(0, level2.getChildren().size())

        for of in [level0, level1a, level1b, level2]:
            try:
                of.getFrame()
                self.fail("an exception should have been thrown")
            except Exception as e:
                self.assertEqual(OrekitMessages.FRAME_NOT_ATTACHED, e.getSpecifier())

    def test_already_attached_sub_tree(self):
        level0 = OrphanFrame("l0")
        level1 = OrphanFrame("l1")
        level0.addChild(level1, Transform.IDENTITY, False)
        try:
            level0.addChild(level1, Transform.IDENTITY, False)
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.FRAME_ALREADY_ATTACHED, e.getSpecifier())

    def test_already_attached_main_tree(self):
        level0 = OrphanFrame("l0")
        level0.attachTo(FramesFactory.getGCRF(), Transform.IDENTITY, False)
        try:
            level0.attachTo(FramesFactory.getEME2000(), Transform.IDENTITY, False)
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.FRAME_ALREADY_ATTACHED, e.getSpecifier())

    def test_simple_use(self):
        level0  = OrphanFrame("l0")
        level1a = OrphanFrame("l1A")
        level1b = OrphanFrame("l1B")
        level2  = OrphanFrame("l2")
        level0.addChild(level1a, Transform.IDENTITY, False)
        level0.addChild(level1b, Transform.IDENTITY, False)
        level1b.addChild(level2, Transform.IDENTITY, False)
        level0.attachTo(FramesFactory.getGCRF(), Transform.IDENTITY, False)

        self.assertEqual(1, level0.getFrame().getDepth())
        self.assertEqual(str(level0.toString()), level0.getFrame().getName())
        self.assertEqual(2, level1a.getFrame().getDepth())
        self.assertEqual(str(level1a.toString()), level1a.getFrame().getName())
        self.assertEqual(2, level1b.getFrame().getDepth())
        self.assertEqual(str(level1b.toString()), level1b.getFrame().getName())
        self.assertEqual(3, level2.getFrame().getDepth())
        self.assertEqual(str(level2.toString()), level2.getFrame().getName())

    def test_late_addition(self):
        level0  = OrphanFrame("l0")
        level1a = OrphanFrame("l1A")
        level1b = OrphanFrame("l1B")
        level2  = OrphanFrame("l2")
        level0.addChild(level1a, Transform.IDENTITY, False)
        level0.addChild(level1b, Transform.IDENTITY, False)
        level0.attachTo(FramesFactory.getGCRF(), Transform.IDENTITY, False)

        self.assertEqual(1, level0.getFrame().getDepth())
        self.assertEqual(2, level1a.getFrame().getDepth())
        self.assertEqual(2, level1b.getFrame().getDepth())

        try:
            level2.getFrame()
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.FRAME_NOT_ATTACHED, e.getSpecifier())

        level1b.addChild(level2, Transform.IDENTITY, False)
        self.assertEqual(3, level2.getFrame().getDepth())
        self.assertEqual(str(level2.toString()), level2.getFrame().getName())


if __name__ == '__main__':
    unittest.main()
