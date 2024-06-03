import orekit_jpype as orekit
from orekit_jpype.pyhelpers import setup_orekit_data
orekit.initVM()

setup_orekit_data(from_pip_library=True)

from org.orekit.utils import Constants  # noqa: E402
assert Constants.WGS84_EARTH_EQUATORIAL_RADIUS == 6378137.0
