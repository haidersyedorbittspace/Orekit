# Python translation of org.orekit.Utils (Java test helper class)
# Provides utilities used across multiple test files.
#
# clearFactories() and setDataRoot() already exist in orekit_jpype.pyhelpers
# as clear_factories() and setup_orekit_curdir()/setup_orekit_data().
# This module adds the remaining helpers: build_eop_list, set_loaders,
# assert_parameter_drivers_values, and default_law.

import math

from jpype import JImplements, JOverride

from orekit_jpype.pyhelpers import clear_factories

from org.orekit.attitudes import FrameAlignedProvider  # noqa: E402
from org.orekit.data import DataContext  # noqa: E402
from org.orekit.frames import EOPEntry, FramesFactory  # noqa: E402
from org.orekit.time import AbsoluteDate, DateComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

# Standard tolerances matching Java Utils constants
EPSILON_TEST  = 1.0e-12
EPSILON_E     = 1.0e+5  * EPSILON_TEST
EPSILON_E_CIR = 1.0e+8  * EPSILON_TEST
EPSILON_ANGLE = 1.0e+5  * EPSILON_TEST

AE = 6378136.460
MU = 3.986004415e+14


def build_eop_list(conventions, version, data):
    """Build a list of EOPEntry objects from a raw data array.

    Translated from Utils.buildEOPList().

    Parameters
    ----------
    conventions : IERSConventions
        IERS conventions to use for nutation correction conversion.
    version : ITRFVersion
        ITRF version for the entries.
    data : list[list[float]]
        Each row: [mjd, ut1_utc, lod, dpsi_arcsec, deps_arcsec,
                   dx_arcsec_or_nan, dy_arcsec_or_nan,
                   dX_arcsec_or_nan, dY_arcsec_or_nan]
        Where rows 5/6 are equinox-based (dpsi/deps) and rows 7/8 are
        non-rotating-origin based (dX/dY). Pass float('nan') when not
        available; at least one pair must be present.

    Returns
    -------
    list of EOPEntry
    """
    converter = conventions.getNutationCorrectionConverter()
    utc = DataContext.getDefault().getTimeScales().getUTC()
    entries = []
    for row in data:
        mjd = int(row[0])
        date = AbsoluteDate(DateComponents(DateComponents.MODIFIED_JULIAN_EPOCH, mjd),
                            TimeScalesFactory.getUTC())
        dpsi_rad = Constants.ARC_SECONDS_TO_RADIANS * row[3]
        deps_rad = Constants.ARC_SECONDS_TO_RADIANS * row[4]

        if math.isnan(row[7]):
            equinox = [Constants.ARC_SECONDS_TO_RADIANS * row[5],
                       Constants.ARC_SECONDS_TO_RADIANS * row[6]]
            nro = converter.toNonRotating(date, equinox[0], equinox[1])
        elif math.isnan(row[5]):
            nro = [Constants.ARC_SECONDS_TO_RADIANS * row[7],
                   Constants.ARC_SECONDS_TO_RADIANS * row[8]]
            equinox = converter.toEquinox(date, nro[0], nro[1])
        else:
            equinox = [Constants.ARC_SECONDS_TO_RADIANS * row[5],
                       Constants.ARC_SECONDS_TO_RADIANS * row[6]]
            nro     = [Constants.ARC_SECONDS_TO_RADIANS * row[7],
                       Constants.ARC_SECONDS_TO_RADIANS * row[8]]

        ref_date = AbsoluteDate.createMJDDate(mjd, 0.0, utc)
        entries.append(EOPEntry(mjd, row[1], row[2],
                                dpsi_rad, deps_rad,
                                float('nan'), float('nan'),
                                float(equinox[0]), float(equinox[1]),
                                float(nro[0]),     float(nro[1]),
                                version, ref_date))
    return entries


def set_loaders(conventions, eop):
    """Clear all factories and install a custom EOP history loader.

    Translated from Utils.setLoaders().

    Parameters
    ----------
    conventions : IERSConventions
    eop : list of EOPEntry
        Entries to load directly into the EOP history.
    """
    clear_factories()

    eop_java_list = eop  # already a Python list of Java EOPEntry objects

    @JImplements('org.orekit.frames.EopHistoryLoader')
    class DirectEOPLoader:
        @JOverride
        def fillHistory(self, converter, history):
            for entry in eop_java_list:
                history.add(entry)

    FramesFactory.addEOPHistoryLoader(conventions, DirectEOPLoader())


def assert_parameter_drivers_values(test_case, expected, actual):
    """Assert that normalized values of two ParameterDriversList are identical.

    Translated from Utils.assertParametersDriversValues().

    Parameters
    ----------
    test_case : unittest.TestCase
    expected : ParameterDriversList
    actual : ParameterDriversList
    """
    expected_drivers = list(expected.getDrivers())
    actual_drivers   = list(actual.getDrivers())
    for exp_drv, act_drv in zip(expected_drivers, actual_drivers):
        exp_vals = list(exp_drv.getValues())
        act_vals = list(act_drv.getValues())
        test_case.assertEqual(len(exp_vals), len(act_vals))
        for e, a in zip(exp_vals, act_vals):
            test_case.assertAlmostEqual(float(e), float(a), delta=0.0)
        test_case.assertAlmostEqual(float(exp_drv.getValue()),           float(act_drv.getValue()),           delta=0.0)
        test_case.assertAlmostEqual(float(exp_drv.getNormalizedValue()), float(act_drv.getNormalizedValue()), delta=0.0)
        test_case.assertAlmostEqual(float(exp_drv.getMaxValue()),        float(act_drv.getMaxValue()),        delta=0.0)
        test_case.assertAlmostEqual(float(exp_drv.getMinValue()),        float(act_drv.getMinValue()),        delta=0.0)
        test_case.assertEqual(str(exp_drv.getName()),      str(act_drv.getName()))
        test_case.assertEqual(int(exp_drv.getNbOfValues()), int(act_drv.getNbOfValues()))
        test_case.assertAlmostEqual(float(exp_drv.getReferenceValue()), float(act_drv.getReferenceValue()), delta=0.0)


def default_law():
    """Return an attitude law aligned with EME2000 (equivalent to old Propagator.DEFAULT_LAW).

    Translated from Utils.defaultLaw().
    """
    return FrameAlignedProvider.of(FramesFactory.getEME2000())
