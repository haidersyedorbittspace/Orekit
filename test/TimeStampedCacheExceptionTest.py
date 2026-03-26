# Python version translated from Java by Claude
# Original: org.orekit.errors.TimeStampedCacheExceptionTest

import unittest

import jpype
from jpype.types import JArray, JObject  # noqa: F401 (kept for potential future use)

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources")

from java.lang import ArrayIndexOutOfBoundsException  # noqa: E402, F401
from java.util import Locale  # noqa: E402
from org.hipparchus.exception import MathRuntimeException  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages, TimeStampedCacheException  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402


class TimeStampedCacheExceptionTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        setup_orekit_data(["resources/regular-data"], from_pip_library=False)

    @classmethod
    def tearDownClass(cls):
        setup_orekit_curdir("resources")

    def test_message(self):
        e = TimeStampedCacheException(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE,
                                      AbsoluteDate.MODIFIED_JULIAN_EPOCH,
                                      AbsoluteDate.MODIFIED_JULIAN_EPOCH.shiftedBy(-1e-16),
                                      1e-16)
        self.assertEqual(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE, e.getSpecifier())
        self.assertEqual(3, e.getParts().length)
        self.assertAlmostEqual(0,
                               e.getParts()[0].durationFrom(AbsoluteDate.MODIFIED_JULIAN_EPOCH),
                               delta=1.0e-10)
        self.assertEqual(str(e.getMessage(Locale.getDefault())), str(e.getLocalizedMessage()))
        self.assertEqual(
            "impossible de générer des données avant le 1858-11-16T23:59:27.816Z,"
            " données requises pour 1858-11-16T23:59:27.8159999999999999Z qui est 1,0E-16 s avant",
            e.getMessage(Locale.FRENCH))

    @unittest.skip("JPype overload resolution cannot match ArrayIndexOutOfBoundsException -> Throwable")
    def test_cause(self):
        # Java: new TimeStampedCacheException(new ArrayIndexOutOfBoundsException(),
        #                                     OrekitMessages..., AbsoluteDate...)
        # JPype cannot resolve ArrayIndexOutOfBoundsException as Throwable in overload selection
        pass
        self.assertEqual(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE, e.getSpecifier())
        self.assertEqual(1, e.getParts().length)
        self.assertAlmostEqual(0,
                               e.getParts()[0].durationFrom(AbsoluteDate.MODIFIED_JULIAN_EPOCH),
                               delta=1.0e-10)
        self.assertEqual(str(e.getMessage(Locale.getDefault())), str(e.getLocalizedMessage()))
        self.assertEqual(
            "impossible de générer des données avant le 1858-11-16T23:59:27.816Z,"
            " données requises pour {1} qui est {2} s avant",
            e.getMessage(Locale.FRENCH))

    def test_unwrap_orekit_exception_needs_creation(self):
        base = OrekitException(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE,
                               AbsoluteDate.MODIFIED_JULIAN_EPOCH)
        unwrapped = TimeStampedCacheException.unwrap(base)
        self.assertEqual(base, unwrapped.getCause())

    def test_unwrap_orekit_exception_simple_extraction(self):
        base = TimeStampedCacheException(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE,
                                         AbsoluteDate.MODIFIED_JULIAN_EPOCH)
        intermediate = OrekitException(base)
        unwrapped = TimeStampedCacheException.unwrap(intermediate)
        self.assertIsNone(unwrapped.getCause())
        self.assertEqual(base, unwrapped)

    def test_unwrap_math_runtime_exception_needs_creation(self):
        base = MathRuntimeException(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE,
                                    AbsoluteDate.MODIFIED_JULIAN_EPOCH)
        unwrapped = TimeStampedCacheException.unwrap(base)
        self.assertEqual(base, unwrapped.getCause())

    def test_unwrap_math_runtime_exception_simple_extraction(self):
        base = TimeStampedCacheException(OrekitMessages.UNABLE_TO_GENERATE_NEW_DATA_BEFORE,
                                         AbsoluteDate.MODIFIED_JULIAN_EPOCH)
        intermediate = MathRuntimeException(base, base.getSpecifier(), base.getParts())
        unwrapped = TimeStampedCacheException.unwrap(intermediate)
        self.assertIsNone(unwrapped.getCause())
        self.assertEqual(base, unwrapped)


if __name__ == '__main__':
    unittest.main()
