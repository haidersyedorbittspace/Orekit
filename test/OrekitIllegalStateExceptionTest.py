# Python version translated from Java by Claude
# Original: org.orekit.errors.OrekitIllegalStateExceptionTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from java.util import Locale  # noqa: E402
from org.orekit.errors import OrekitIllegalStateException, OrekitMessages  # noqa: E402


class OrekitIllegalStateExceptionTest(unittest.TestCase):

    def test_null_specifier(self):
        e = OrekitIllegalStateException(None, 1, 2, 3)
        self.assertIsNone(e.getSpecifier())
        self.assertEqual(3, e.getParts().length)
        self.assertEqual("", e.getMessage())
        self.assertEqual("", e.getLocalizedMessage())
        self.assertEqual("", e.getMessage(Locale.FRENCH))

    def test_null_parts(self):
        e = OrekitIllegalStateException(OrekitMessages.SATELLITE_COLLIDED_WITH_TARGET, None)
        self.assertEqual(OrekitMessages.SATELLITE_COLLIDED_WITH_TARGET, e.getSpecifier())
        self.assertEqual(0, e.getParts().length)
        self.assertEqual(str(e.getMessage(Locale.getDefault())), str(e.getLocalizedMessage()))
        self.assertEqual("le satellite s'est écrasé sur sa cible", e.getMessage(Locale.FRENCH))

    def test_message(self):
        e = OrekitIllegalStateException(OrekitMessages.NON_EXISTENT_HMS_TIME, 97, 98, 99)
        self.assertEqual(OrekitMessages.NON_EXISTENT_HMS_TIME, e.getSpecifier())
        self.assertEqual(3, e.getParts().length)
        self.assertEqual(97, int(e.getParts()[0]))
        self.assertEqual(98, int(e.getParts()[1]))
        self.assertEqual(99, int(e.getParts()[2]))
        self.assertIn("98", e.getMessage())
        self.assertEqual(str(e.getMessage(Locale.getDefault())), str(e.getLocalizedMessage()))
        self.assertEqual("heure inexistante 97:98:99", e.getMessage(Locale.FRENCH))


if __name__ == '__main__':
    unittest.main()
