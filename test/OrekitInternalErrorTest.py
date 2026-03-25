# Python version translated from Java by Claude
# Original: org.orekit.errors.OrekitInternalErrorTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from java.util import Locale  # noqa: E402
from org.orekit.errors import OrekitInternalError, OrekitMessages  # noqa: E402


class OrekitInternalErrorTest(unittest.TestCase):

    def test_message(self):
        e = OrekitInternalError(None)
        self.assertEqual(OrekitMessages.INTERNAL_ERROR, e.getSpecifier())
        self.assertEqual(1, len(e.getParts()))
        self.assertEqual("https://forum.orekit.org", e.getParts()[0])
        self.assertIn("https://forum.orekit.org", e.getMessage())
        self.assertEqual(e.getMessage(Locale.getDefault()), e.getLocalizedMessage())
        self.assertEqual(
            "erreur interne, merci de signaler le problème en ouvrant une nouvelle discussion sur https://forum.orekit.org",
            e.getMessage(Locale.FRENCH)
        )


if __name__ == '__main__':
    unittest.main()
