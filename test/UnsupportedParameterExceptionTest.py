# Python version translated from Java by Claude
# Original: org.orekit.errors.UnsupportedParameterExceptionTest

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.orekit.errors import OrekitException, UnsupportedParameterException  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import Constants, ParameterDriver  # noqa: E402

from java.util import ArrayList  # noqa: E402


class UnsupportedParameterExceptionTest(unittest.TestCase):

    def test_no_parameter(self):
        drivers = ArrayList()
        param_name = "dummy-param"
        exception = UnsupportedParameterException(param_name, drivers)
        self.assertEqual(param_name, exception.getParts()[0])
        self.assertEqual(UnsupportedParameterException.NO_PARAMETER, exception.getParts()[1])

    def test_one_parameter(self):
        drivers = ArrayList()
        param1 = ParameterDriver("param-1", 0., 1., -1., 1.)
        drivers.add(param1)
        param_name = "dummy-param"
        exception = UnsupportedParameterException(param_name, drivers)
        self.assertEqual(param_name, exception.getParts()[0])
        self.assertEqual(param1.getName(), exception.getParts()[1])

    def test_multiple_parameters(self):
        drivers = ArrayList()
        param1 = ParameterDriver("param-1", 0., 1., -1., 1.)
        param2 = ParameterDriver("param-2", 0., 1., -1., 1.)
        param3 = ParameterDriver("param-3", 0., 1., -1., 1.)
        param3.addSpans(AbsoluteDate.ARBITRARY_EPOCH,
                        AbsoluteDate.ARBITRARY_EPOCH.shiftedBy(Constants.JULIAN_DAY),
                        3600.)
        drivers.add(param1)
        drivers.add(param2)
        drivers.add(param3)
        param_name = "dummy-param"
        exception = UnsupportedParameterException(param_name, drivers)
        supported = (param1.getName() + UnsupportedParameterException.COMMA_SEP +
                     param2.getName() + UnsupportedParameterException.COMMA_SEP +
                     param3.getName())
        self.assertEqual(param_name, exception.getParts()[0])
        self.assertEqual(supported, exception.getParts()[1])


if __name__ == '__main__':
    unittest.main()
