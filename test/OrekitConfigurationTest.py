# Python version translated from Java by Claude
# Original: org.orekit.utils.OrekitConfigurationTest

import re
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.util import MathUtils  # noqa: E402
from org.orekit.utils import OrekitConfiguration  # noqa: E402


class OrekitConfigurationTest(unittest.TestCase):

    def test_get_set_cache_slots_number(self):
        default_slots = OrekitConfiguration.getCacheSlotsNumber()
        self.assertNotEqual(0, default_slots)

        set_slots = 105
        OrekitConfiguration.setCacheSlotsNumber(set_slots)
        self.assertEqual(set_slots, OrekitConfiguration.getCacheSlotsNumber())

    def test_versions(self):
        pattern = re.compile(r'unknown|[0-9.]*(?:-SNAPSHOT)?')
        self.assertTrue(pattern.fullmatch(str(MathUtils.getHipparchusVersion())))
        self.assertTrue(pattern.fullmatch(str(OrekitConfiguration.getOrekitVersion())))


if __name__ == '__main__':
    unittest.main()
