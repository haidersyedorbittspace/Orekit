import orekit_jpype as orekit
orekit.initVM()

from orekit_jpype.pyhelpers import setup_orekit_data
setup_orekit_data(from_pip_library=True)

from org.orekit.utils import Constants
assert(Constants.WGS84_EARTH_EQUATORIAL_RADIUS == 6378137.0)
