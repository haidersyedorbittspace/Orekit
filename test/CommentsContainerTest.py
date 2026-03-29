import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from java.io import File  # noqa: E402
from java.util import ArrayList  # noqa: E402
from org.orekit.data import DataSource  # noqa: E402
from org.orekit.files.ccsds.ndm import ParsedUnitsBehavior, ParserBuilder  # noqa: E402


class CommentsContainerTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_set_comments(self):
        expected_old_comment  = "GEOCENTRIC, CARTESIAN, EARTH FIXED"
        expected_new_comment1 = "NEW COMMENT 1"
        expected_new_comment2 = "LAST NEW COMMENT!"

        source1 = DataSource(File("resources/ccsds/odm/opm/OPMExample1.txt"))
        original = (ParserBuilder()
                    .withParsedUnitsBehavior(ParsedUnitsBehavior.STRICT_COMPLIANCE)
                    .buildOpmParser()
                    .parseMessage(source1))

        self.assertEqual(1, original.getMetadata().getComments().size())
        self.assertEqual(expected_old_comment, original.getMetadata().getComments().get(0))

        new_comments = ArrayList()
        new_comments.add(expected_new_comment1)
        new_comments.add(expected_new_comment2)
        original.getMetadata().setComments(new_comments)

        self.assertEqual(2, original.getMetadata().getComments().size())
        self.assertEqual(expected_new_comment1, original.getMetadata().getComments().get(0))
        self.assertEqual(expected_new_comment2, original.getMetadata().getComments().get(1))


if __name__ == '__main__':
    unittest.main()
