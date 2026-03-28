# ArmellinUtils.py
# Helper module for loading and processing Armellin collision avoidance data.
# Not a test file — imported by other test files.
# All Java imports are deferred (inside functions) so initVM() must be called before using them.

import csv
import math


def load_armellin_data(csv_path):
    """
    Load Armellin collision data from CSV file.

    Returns a list of dicts with keys:
      id, combined_radius (m), primary_pos (m), primary_vel (m/s),
      primary_cov (6-list: crr,ctt,cnn,crt,crn,ctn in m^2),
      secondary_pos (m), secondary_vel (m/s), secondary_cov (6-list in m^2),
      poc_alfano, poc_approx, poc_max, miss_distance (km),
      relative_velocity (km/s), mahalanobis_distance (sqrt of CSV value)
    """
    rows = []
    with open(csv_path, newline='') as f:
        reader = csv.reader(f)
        header = next(reader)  # skip header
        for line in reader:
            row = {
                'id': int(line[0]),
                'combined_radius': float(line[1]) * 1e3,           # km -> m
                'primary_pos': [float(line[2]) * 1e3,              # km -> m
                                float(line[3]) * 1e3,
                                float(line[4]) * 1e3],
                'primary_vel': [float(line[5]) * 1e3,              # km/s -> m/s
                                float(line[6]) * 1e3,
                                float(line[7]) * 1e3],
                'primary_cov': [float(line[8]) * 1e6,              # km^2 -> m^2
                                float(line[9]) * 1e6,
                                float(line[10]) * 1e6,
                                float(line[11]) * 1e6,
                                float(line[12]) * 1e6,
                                float(line[13]) * 1e6],
                'secondary_pos': [float(line[14]) * 1e3,
                                  float(line[15]) * 1e3,
                                  float(line[16]) * 1e3],
                'secondary_vel': [float(line[17]) * 1e3,
                                  float(line[18]) * 1e3,
                                  float(line[19]) * 1e3],
                'secondary_cov': [float(line[20]) * 1e6,
                                  float(line[21]) * 1e6,
                                  float(line[22]) * 1e6,
                                  float(line[23]) * 1e6,
                                  float(line[24]) * 1e6,
                                  float(line[25]) * 1e6],
                'poc_alfano': float(line[26]),
                'poc_approx': float(line[27]),
                'poc_max': float(line[28]),
                'miss_distance': float(line[29]),       # km
                'relative_velocity': float(line[30]),   # km/s
                'mahalanobis_distance': math.sqrt(float(line[31])),  # sqrt of km^2
            }
            rows.append(row)
    return rows


def get_collision_from_row(row, frame=None):
    """
    Build a ShortTermEncounter2DDefinition from an Armellin data row dict.

    frame defaults to FramesFactory.getEME2000().
    """
    # Deferred Java imports — initVM() must be called before this function
    from org.orekit.frames import FramesFactory, LOFType  # noqa: E402
    from org.orekit.orbits import CartesianOrbit  # noqa: E402
    from org.orekit.propagation import StateCovariance  # noqa: E402
    from org.orekit.ssa.collision.shorttermencounter.probability.twod import ShortTermEncounter2DDefinition  # noqa: E402
    from org.orekit.time import AbsoluteDate  # noqa: E402
    from org.orekit.utils import Constants, PVCoordinates  # noqa: E402
    from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
    from org.hipparchus.linear import BlockRealMatrix  # noqa: E402

    if frame is None:
        frame = FramesFactory.getEME2000()

    tca = AbsoluteDate()
    mu = Constants.IERS2010_EARTH_MU

    combined_radius = row['combined_radius']
    primary_radius = combined_radius / 2.0
    secondary_radius = combined_radius / 2.0

    # Primary orbit
    pp = row['primary_pos']
    pv = row['primary_vel']
    primary_pv = PVCoordinates(Vector3D(pp[0], pp[1], pp[2]),
                               Vector3D(pv[0], pv[1], pv[2]))
    primary_orbit = CartesianOrbit(primary_pv, frame, tca, mu)

    # Primary covariance RTN (crr, ctt, cnn, crt, crn, ctn)
    crr, ctt, cnn, crt, crn, ctn = row['primary_cov']
    primary_matrix_data = [
        [crr, crt, crn, 0, 0, 0],
        [crt, ctt, ctn, 0, 0, 0],
        [crn, ctn, cnn, 0, 0, 0],
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0],
    ]
    primary_cov_matrix = BlockRealMatrix(primary_matrix_data)
    primary_covariance = StateCovariance(primary_cov_matrix, tca, LOFType.QSW_INERTIAL)

    # Secondary orbit
    sp = row['secondary_pos']
    sv = row['secondary_vel']
    secondary_pv = PVCoordinates(Vector3D(sp[0], sp[1], sp[2]),
                                 Vector3D(sv[0], sv[1], sv[2]))
    secondary_orbit = CartesianOrbit(secondary_pv, frame, tca, mu)

    # Secondary covariance RTN
    crr2, ctt2, cnn2, crt2, crn2, ctn2 = row['secondary_cov']
    secondary_matrix_data = [
        [crr2, crt2, crn2, 0, 0, 0],
        [crt2, ctt2, ctn2, 0, 0, 0],
        [crn2, ctn2, cnn2, 0, 0, 0],
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0],
    ]
    secondary_cov_matrix = BlockRealMatrix(secondary_matrix_data)
    secondary_covariance = StateCovariance(secondary_cov_matrix, tca, LOFType.QSW_INERTIAL)

    return ShortTermEncounter2DDefinition(primary_orbit, primary_covariance, primary_radius,
                                          secondary_orbit, secondary_covariance, secondary_radius)


def get_statistics(rows, method, poc_key):
    """
    Compute DescriptiveStatistics of relative differences |result - ref| / ref
    for each row using a given method and reference poc_key.
    """
    from org.hipparchus.stat.descriptive import DescriptiveStatistics  # noqa: E402

    statistics = DescriptiveStatistics()

    for row in rows:
        collision = get_collision_from_row(row)
        result = method.compute(collision)
        ref = row[poc_key]
        relative_diff = abs(float(result.getValue()) - ref) / ref
        statistics.addValue(relative_diff)

    return statistics
