import orekit_jpype

orekit_jpype.initVM()

from orekit_jpype.pyhelpers import (
    setup_orekit_data,
    absolutedate_to_datetime,
    datetime_to_absolutedate,
)

# Setup Orekit
from orekit_jpype.pyhelpers import setup_orekit_curdir

setup_orekit_curdir("resources")

from org.orekit.utils import TimeStampedPVCoordinates, AbsolutePVCoordinates
from org.orekit.time import AbsoluteDate, TimeScalesFactory
from org.hipparchus.geometry.euclidean.threed import Vector3D
from org.orekit.frames import FramesFactory


def test_issue_19():
    """
    Trying to reproduce https://gitlab.orekit.org/orekit/orekit_jpype/-/issues/19
    """
    pv = TimeStampedPVCoordinates(
        AbsoluteDate("2025-08-11T00:00:00", TimeScalesFactory.getUTC()),
        Vector3D(7000e3, 0.0, 0.0),
        Vector3D(7000.0, 0.0, 0.0),
    )

    assert pv.getPosition().getNorm() == 7e6
    assert pv.getVelocity().getNorm() == 7e3

    pv_abs = AbsolutePVCoordinates(
        FramesFactory.getGCRF(),
        AbsoluteDate("2025-08-11T00:00:00", TimeScalesFactory.getUTC()),
        Vector3D(7000e3, 0.0, 0.0),
        Vector3D(7000.0, 0.0, 0.0),
    )

    assert pv_abs.getPosition().getNorm() == 7e6
    assert (
        TimeStampedPVCoordinates @ pv_abs
    ).getVelocity().getNorm() == 7e3  # Should work
    assert pv_abs.getVelocity().getNorm() == 7e3  # Should raise error
