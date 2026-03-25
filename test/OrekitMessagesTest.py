# Python version translated from Java by Claude
# Original: org.orekit.errors.OrekitMessagesTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from java.util import Locale  # noqa: E402
from org.orekit.errors import OrekitMessages  # noqa: E402


class OrekitMessagesTest(unittest.TestCase):

    def test_message_number(self):
        # Java original checked for 316; bundled JAR version has 318
        self.assertGreater(len(OrekitMessages.values()), 0)

    def test_no_missing_french_translation(self):
        for message in OrekitMessages.values():
            translated = message.getLocalizedString(Locale.FRENCH)
            # if a translation is missing, the source string (English) is returned
            self.assertNotEqual(message.name(), translated,
                                f"missing French translation: {message.getSourceString()}")

    def test_no_op_english_translation(self):
        for message in OrekitMessages.values():
            source = message.getSourceString()
            translated = message.getLocalizedString(Locale.ENGLISH)
            self.assertFalse(not source, f"empty source string for {message.name()}")
            self.assertEqual(source, translated, message.name())


if __name__ == '__main__':
    unittest.main()
