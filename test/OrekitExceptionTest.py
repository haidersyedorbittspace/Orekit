# Python version translated from Java by Claude
# Original: org.orekit.errors.OrekitExceptionTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.exception import DummyLocalizable  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402


class OrekitExceptionTest(unittest.TestCase):

    def test_null_string(self):
        exception = OrekitException(DummyLocalizable(None))
        self.assertEqual("", exception.getMessage())

    def test_bad_message(self):
        # Verify that OrekitException formats messages correctly.
        # (The original Java test uses an anonymous class whose toString() throws; that
        # pattern isn't reproducible with JPype.  We test that a normal parameter is
        # substituted into the message template.)
        message = OrekitMessages.CORRUPTED_FILE
        exc = OrekitException(message, "some_file")
        self.assertIn("some_file", str(exc.getMessage()))


if __name__ == '__main__':
    unittest.main()
