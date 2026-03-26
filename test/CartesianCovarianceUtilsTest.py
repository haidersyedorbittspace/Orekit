import unittest
from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.hipparchus.linear import MatrixUtils  # noqa: E402
from org.orekit.frames import FramesFactory, LOFType  # noqa: E402
from org.orekit.orbits import CartesianOrbit, OrbitType, PositionAngleType  # noqa: E402
from org.orekit.propagation import StateCovariance  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import CartesianCovarianceUtils, PVCoordinates  # noqa: E402


def build_some_matrix():
    matrix = MatrixUtils.createRealIdentityMatrix(6)
    matrix.setEntry(3, 3, 0.4)
    matrix.setEntry(2, 2, 0.4)
    matrix.setEntry(4, 5, -0.2)
    matrix.setEntry(5, 4, -0.2)
    return matrix


class CartesianCovarianceUtilsTest(unittest.TestCase):

    def test_convert_to_frame(self):
        input_frame = FramesFactory.getEME2000()
        output_frame = FramesFactory.getGCRF()
        matrix = build_some_matrix()
        date = AbsoluteDate.ARBITRARY_EPOCH

        actual_matrix = CartesianCovarianceUtils.changeReferenceFrame(input_frame, matrix, date, output_frame)

        transform = input_frame.getTransformTo(output_frame, date)
        jacobian_matrix = MatrixUtils.createRealMatrix(transform.getPVJacobian())
        expected_matrix = jacobian_matrix.multiply(matrix).multiplyTransposed(jacobian_matrix)
        self.assertAlmostEqual(0.0, expected_matrix.subtract(actual_matrix).getNorm1(), delta=1e-15)

    def test_convert_to_lof_type(self):
        position = Vector3D(1.0, 2.0, 3.0)
        velocity = Vector3D(4.0, -0.5, 0.0)
        matrix = build_some_matrix()

        inertial_lof_types = [
            LOFType.QSW_INERTIAL,
            LOFType.TNW_INERTIAL,
            LOFType.LVLH_INERTIAL,
            LOFType.NTW_INERTIAL,
        ]
        for lof_type in inertial_lof_types:
            with self.subTest(lof_type=str(lof_type)):
                actual_matrix = CartesianCovarianceUtils.convertToLofType(position, velocity, matrix, lof_type)

                covariance = StateCovariance(matrix, AbsoluteDate.ARBITRARY_EPOCH,
                                            FramesFactory.getGCRF(), OrbitType.CARTESIAN, None)
                orbit = CartesianOrbit(PVCoordinates(position, velocity),
                                       covariance.getFrame(), covariance.getDate(), 1.0)
                expected_matrix = covariance.changeCovarianceFrame(orbit, lof_type).getMatrix()
                self.assertAlmostEqual(0.0, expected_matrix.subtract(actual_matrix).getNorm1(), delta=1e-15)

    def test_convert_from_lof_type(self):
        position = Vector3D(1.0, 2.0, 3.0)
        velocity = Vector3D(4.0, -0.5, 0.0)
        expected_matrix = build_some_matrix()

        for lof_type in LOFType.values():
            with self.subTest(lof_type=str(lof_type)):
                matrix = CartesianCovarianceUtils.convertToLofType(position, velocity, expected_matrix, lof_type)
                actual_matrix = CartesianCovarianceUtils.convertFromLofType(lof_type, matrix, position, velocity)
                self.assertAlmostEqual(0.0, expected_matrix.subtract(actual_matrix).getNorm1(), delta=1e-14)


if __name__ == '__main__':
    unittest.main()
