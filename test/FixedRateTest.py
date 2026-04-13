# Python translation of org.orekit.attitudes.FixedRateTest

import math
import unittest

import orekit_jpype
orekit_jpype.initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import FieldRotation, Rotation, Vector3D  # noqa: E402
from org.hipparchus.util import Binary64, Binary64Field  # noqa: E402
from org.orekit.attitudes import Attitude, FixedRate  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import (CartesianOrbit, FieldCartesianOrbit,  # noqa: E402
                                FieldKeplerianOrbit, KeplerianOrbit, PositionAngleType)
from org.orekit.propagation.analytical import FieldKeplerianPropagator, KeplerianPropagator  # noqa: E402
from org.orekit.time import (AbsoluteDate, DateComponents,  # noqa: E402
                              FieldAbsoluteDate, TimeComponents, TimeScalesFactory)
from org.orekit.utils import (AngularCoordinates, FieldAngularCoordinates,  # noqa: E402
                               FieldPVCoordinates, PVCoordinates)


class FixedRateTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_zero_rate(self):
        date = AbsoluteDate(DateComponents(2004, 3, 2),
                            TimeComponents(13, 17, 7.865),
                            TimeScalesFactory.getUTC())
        frame = FramesFactory.getEME2000()
        law = FixedRate(Attitude(date, frame,
                                 Rotation(0.48, 0.64, 0.36, 0.48, False),
                                 Vector3D.ZERO, Vector3D.ZERO))
        pv = PVCoordinates(Vector3D(28812595.32012577, 5948437.4640250085, 0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = KeplerianOrbit(pv, frame, date, 3.986004415e14)

        attitude0 = law.getAttitude(orbit, date, frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude0, law.getReferenceAttitude().getRotation()), delta=1.0e-10)

        attitude1 = law.getAttitude(orbit.shiftedBy(10.0), date.shiftedBy(10.0), frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude1, law.getReferenceAttitude().getRotation()), delta=1.0e-10)

        attitude2 = law.getAttitude(orbit.shiftedBy(20.0), date.shiftedBy(20.0), frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude2, law.getReferenceAttitude().getRotation()), delta=1.0e-10)

    def test_non_zero_rate(self):
        date = AbsoluteDate(DateComponents(2004, 3, 2),
                            TimeComponents(13, 17, 7.865),
                            TimeScalesFactory.getUTC())
        rate = 2 * math.pi / (12 * 60)
        frame = FramesFactory.getEME2000()
        gcrf = FramesFactory.getGCRF()
        law = FixedRate(Attitude(date, frame,
                                 Rotation(0.48, 0.64, 0.36, 0.48, False),
                                 Vector3D(rate, Vector3D.PLUS_K), Vector3D.ZERO))
        ref = law.getReferenceAttitude().getRotation().applyTo(
            gcrf.getTransformTo(frame, date).getRotation())
        pv = PVCoordinates(Vector3D(28812595.32012577, 5948437.4640250085, 0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = KeplerianOrbit(pv, FramesFactory.getEME2000(), date, 3.986004415e14)

        attitude0 = law.getAttitude(orbit, date, gcrf).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude0, ref), delta=1.0e-10)
        attitude1 = law.getAttitude(orbit.shiftedBy(10.0), date.shiftedBy(10.0), gcrf).getRotation()
        self.assertAlmostEqual(10 * rate, Rotation.distance(attitude1, ref), delta=1.0e-10)
        attitude2 = law.getAttitude(orbit.shiftedBy(-20.0), date.shiftedBy(-20.0), gcrf).getRotation()
        self.assertAlmostEqual(20 * rate, Rotation.distance(attitude2, ref), delta=1.0e-10)
        self.assertAlmostEqual(30 * rate, Rotation.distance(attitude2, attitude1), delta=1.0e-10)
        attitude3 = law.getAttitude(orbit.shiftedBy(0.0), date, frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude3, law.getReferenceAttitude().getRotation()), delta=1.0e-10)

    def test_spin(self):
        date = AbsoluteDate(DateComponents(1970, 1, 1),
                            TimeComponents(3, 25, 45.6789),
                            TimeScalesFactory.getUTC())
        rate = 2 * math.pi / (12 * 60)
        law = FixedRate(Attitude(date, FramesFactory.getEME2000(),
                                 Rotation(0.48, 0.64, 0.36, 0.48, False),
                                 Vector3D(rate, Vector3D.PLUS_K),
                                 Vector3D.ZERO))
        orbit = KeplerianOrbit(7178000.0, 1.e-4,
                               math.radians(50.), math.radians(10.),
                               math.radians(20.), math.radians(30.),
                               PositionAngleType.MEAN,
                               FramesFactory.getEME2000(), date, 3.986004415e14)
        propagator = KeplerianPropagator(orbit, law)

        h = 0.01
        s_minus = propagator.propagate(date.shiftedBy(-h))
        s0 = propagator.propagate(date)
        s_plus = propagator.propagate(date.shiftedBy(h))

        error_angle_minus = Rotation.distance(s_minus.shiftedBy(h).getAttitude().getRotation(),
                                              s0.getAttitude().getRotation())
        evolution_angle_minus = Rotation.distance(s_minus.getAttitude().getRotation(),
                                                  s0.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_minus, delta=1.0e-6 * evolution_angle_minus)

        error_angle_plus = Rotation.distance(s0.getAttitude().getRotation(),
                                             s_plus.shiftedBy(-h).getAttitude().getRotation())
        evolution_angle_plus = Rotation.distance(s0.getAttitude().getRotation(),
                                                 s_plus.getAttitude().getRotation())
        self.assertAlmostEqual(0.0, error_angle_plus, delta=1.0e-6 * evolution_angle_plus)

        spin0 = s0.getAttitude().getSpin()
        reference = AngularCoordinates.estimateRate(s_minus.getAttitude().getRotation(),
                                                    s_plus.getAttitude().getRotation(),
                                                    2 * h)
        self.assertAlmostEqual(0.0, spin0.subtract(reference).getNorm(), delta=1.0e-14)

    def test_get_attitude_rotation(self):
        pv = PVCoordinates(Vector3D(28812595.32012577, 5948437.4640250085, 0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = CartesianOrbit(pv, FramesFactory.getGCRF(),
                               AbsoluteDate.ARBITRARY_EPOCH, 3.986004415e14)
        attitude = Attitude(orbit.getDate().shiftedBy(-100.),
                            FramesFactory.getEME2000(),
                            Rotation(0.48, 0.64, 0.36, 0.48, False),
                            Vector3D.ZERO, Vector3D.ZERO)
        fixed_rate = FixedRate(attitude)

        actual = fixed_rate.getAttitudeRotation(orbit, orbit.getDate(), orbit.getFrame())
        expected = fixed_rate.getAttitude(orbit, orbit.getDate(), orbit.getFrame()).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected, actual), delta=2e-7)

    # --- Field tests ---

    def test_zero_rate_field(self):
        field = Binary64Field.getInstance()
        zero = field.getZero()
        date = FieldAbsoluteDate(field, DateComponents(2004, 3, 2),
                                 TimeComponents(13, 17, 7.865),
                                 TimeScalesFactory.getUTC())
        frame = FramesFactory.getEME2000()
        gcrf = FramesFactory.getGCRF()
        law = FixedRate(Attitude(date.toAbsoluteDate(), frame,
                                 Rotation(0.48, 0.64, 0.36, 0.48, False),
                                 Vector3D.ZERO, Vector3D.ZERO))
        ref = law.getReferenceAttitude().getRotation().applyTo(
            gcrf.getTransformTo(frame, date.toAbsoluteDate()).getRotation())
        pv_field = FieldPVCoordinates(field.getOne(),
                                      PVCoordinates(Vector3D(28812595.32012577, 5948437.4640250085, 0),
                                                    Vector3D(0, 0, 3680.853673522056)))
        orbit = FieldKeplerianOrbit(pv_field, frame, date, zero.add(3.986004415e14))

        attitude0 = law.getAttitude(orbit, date, gcrf).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude0.toRotation(), ref), delta=1.0e-10)
        attitude1 = law.getAttitude(orbit.shiftedBy(zero.add(10.0)), date.shiftedBy(10.0), gcrf).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude1.toRotation(), ref), delta=1.0e-10)
        attitude2 = law.getAttitude(orbit.shiftedBy(zero.add(20.0)), date.shiftedBy(20.0), gcrf).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude2.toRotation(), ref), delta=1.0e-10)

    def test_non_zero_rate_field(self):
        field = Binary64Field.getInstance()
        zero = field.getZero()
        date = FieldAbsoluteDate(field, DateComponents(2004, 3, 2),
                                 TimeComponents(13, 17, 7.865),
                                 TimeScalesFactory.getUTC())
        rate = 2 * math.pi / (12 * 60)
        frame = FramesFactory.getEME2000()
        law = FixedRate(Attitude(date.toAbsoluteDate(), frame,
                                 Rotation(0.48, 0.64, 0.36, 0.48, False),
                                 Vector3D(rate, Vector3D.PLUS_K), Vector3D.ZERO))
        pv_field = FieldPVCoordinates(field.getOne(),
                                      PVCoordinates(Vector3D(28812595.32012577, 5948437.4640250085, 0),
                                                    Vector3D(0, 0, 3680.853673522056)))
        orbit = FieldKeplerianOrbit(pv_field, FramesFactory.getEME2000(), date, zero.add(3.986004415e14))

        attitude0 = law.getAttitude(orbit, date, frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude0.toRotation(), law.getReferenceAttitude().getRotation()), delta=1.0e-10)
        attitude1 = law.getAttitude(orbit.shiftedBy(zero.add(10.0)), date.shiftedBy(10.0), frame).getRotation()
        self.assertAlmostEqual(10 * rate, Rotation.distance(attitude1.toRotation(), law.getReferenceAttitude().getRotation()), delta=1.0e-10)
        attitude2 = law.getAttitude(orbit.shiftedBy(zero.add(-20.0)), date.shiftedBy(-20.0), frame).getRotation()
        self.assertAlmostEqual(20 * rate, Rotation.distance(attitude2.toRotation(), law.getReferenceAttitude().getRotation()), delta=1.0e-10)
        self.assertAlmostEqual(30 * rate, Rotation.distance(attitude2.toRotation(), attitude1.toRotation()), delta=1.0e-10)
        attitude3 = law.getAttitude(orbit.shiftedBy(zero.add(0.0)), date, frame).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(attitude3.toRotation(), law.getReferenceAttitude().getRotation()), delta=1.0e-10)

    def test_spin_field(self):
        field = Binary64Field.getInstance()
        zero = field.getZero()
        date = FieldAbsoluteDate(field, DateComponents(1970, 1, 1),
                                 TimeComponents(3, 25, 45.6789),
                                 TimeScalesFactory.getUTC())
        rate = 2 * math.pi / (12 * 60)
        law = FixedRate(Attitude(date.toAbsoluteDate(), FramesFactory.getEME2000(),
                                 Rotation(0.48, 0.64, 0.36, 0.48, False),
                                 Vector3D(rate, Vector3D.PLUS_K),
                                 Vector3D.ZERO))
        orbit = FieldKeplerianOrbit(zero.add(7178000.0), zero.add(1.e-4),
                                    zero.add(math.radians(50.)),
                                    zero.add(math.radians(10.)),
                                    zero.add(math.radians(20.)),
                                    zero.add(math.radians(30.)),
                                    PositionAngleType.MEAN,
                                    FramesFactory.getEME2000(), date, zero.add(3.986004415e14))
        propagator = FieldKeplerianPropagator(orbit, law)

        h = zero.add(0.01)
        s_minus = propagator.propagate(date.shiftedBy(h.negate()))
        s0 = propagator.propagate(date)
        s_plus = propagator.propagate(date.shiftedBy(h))

        error_angle_minus = FieldRotation.distance(s_minus.shiftedBy(h).getAttitude().getRotation(),
                                                   s0.getAttitude().getRotation()).getReal()
        evolution_angle_minus = FieldRotation.distance(s_minus.getAttitude().getRotation(),
                                                       s0.getAttitude().getRotation()).getReal()
        self.assertAlmostEqual(0.0, error_angle_minus, delta=1.0e-6 * evolution_angle_minus)

        error_angle_plus = FieldRotation.distance(s0.getAttitude().getRotation(),
                                                  s_plus.shiftedBy(h.negate()).getAttitude().getRotation()).getReal()
        evolution_angle_plus = FieldRotation.distance(s0.getAttitude().getRotation(),
                                                      s_plus.getAttitude().getRotation()).getReal()
        self.assertAlmostEqual(0.0, error_angle_plus, delta=1.0e-6 * evolution_angle_plus)

        spin0 = s0.getAttitude().getSpin()
        reference = FieldAngularCoordinates.estimateRate(s_minus.getAttitude().getRotation(),
                                                         s_plus.getAttitude().getRotation(),
                                                         h.multiply(2))
        self.assertAlmostEqual(0.0, spin0.subtract(reference).getNorm().getReal(), delta=1.0e-14)

    def test_field_get_attitude_rotation(self):
        pv = PVCoordinates(Vector3D(28812595.32012577, 5948437.4640250085, 0),
                           Vector3D(0, 0, 3680.853673522056))
        orbit = CartesianOrbit(pv, FramesFactory.getGCRF(),
                               AbsoluteDate.ARBITRARY_EPOCH, 3.986004415e14)
        field_orbit = FieldCartesianOrbit(Binary64Field.getInstance(), orbit)
        attitude = Attitude(orbit.getDate().shiftedBy(-100.),
                            FramesFactory.getEME2000(),
                            Rotation(0.48, 0.64, 0.36, 0.48, False),
                            Vector3D.ZERO, Vector3D.ZERO)
        fixed_rate = FixedRate(attitude)

        actual = fixed_rate.getAttitudeRotation(field_orbit, field_orbit.getDate(), orbit.getFrame())
        expected = fixed_rate.getAttitude(field_orbit, field_orbit.getDate(), orbit.getFrame()).getRotation()
        self.assertAlmostEqual(0.0, Rotation.distance(expected.toRotation(), actual.toRotation()), delta=2e-7)


if __name__ == '__main__':
    unittest.main()
