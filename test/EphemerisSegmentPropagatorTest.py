"""Python translation of org.orekit.files.general.EphemerisSegmentPropagatorTest by Codex."""

import unittest

from orekit_jpype import initVM
initVM()

from jpype import JImplements, JOverride  # noqa: E402
from java.lang import Boolean  # noqa: E402
from java.util import Arrays  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.files.general import EphemerisFile, EphemerisSegmentPropagator  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import CartesianDerivativesFilter, Constants, PVCoordinates, TimeStampedPVCoordinates  # noqa: E402


@JImplements(EphemerisFile.EphemerisSegment)
class _TestSegment:
    def __init__(self, frame, start, end, coordinates):
        self._frame = frame
        self._start = start
        self._end = end
        self._coordinates = Arrays.asList(*coordinates)

    @JOverride
    def getMu(self):
        return Constants.EGM96_EARTH_MU

    @JOverride
    def getFrame(self):
        return self._frame

    @JOverride
    def getInterpolationSamples(self):
        return 2

    @JOverride
    def getAvailableDerivatives(self):
        return CartesianDerivativesFilter.USE_P

    @JOverride
    def getCoordinates(self):
        return self._coordinates

    @JOverride
    def getStart(self):
        return self._start

    @JOverride
    def getStop(self):
        return self._end


class EphemerisSegmentPropagatorTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_propagator(self):
        start = AbsoluteDate.J2000_EPOCH
        end = start.shiftedBy(60.0)
        frame = FramesFactory.getEME2000()
        coordinates = [
            TimeStampedPVCoordinates(start, Vector3D(6778137, 0, 0), Vector3D(0, 7.5e3, 0)),
            TimeStampedPVCoordinates(start.shiftedBy(30.0), Vector3D(6778138, 0, 0), Vector3D(0, 7.5e3, 0)),
            TimeStampedPVCoordinates(end, Vector3D(6778140, 0, 0), Vector3D(0, 7.5e3, 0)),
        ]
        ephemeris = _TestSegment(frame, start, end, coordinates)

        propagator = EphemerisFile.EphemerisSegment.class_.getMethod("getPropagator").invoke(ephemeris)

        self.assertEqual(start, propagator.getMinDate())
        self.assertEqual(end, propagator.getMaxDate())
        self.assertEqual(frame, propagator.getFrame())

        expected = PVCoordinates(Vector3D(6778137, 0, 0), Vector3D(1.0 / 30.0, 0, 0))
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), propagator.propagate(start).getPVCoordinates().getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), propagator.propagate(start).getPVCoordinates().getVelocity()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), propagator.getPVCoordinates(start, frame).getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), propagator.getPVCoordinates(start, frame).getVelocity()), delta=1.0e-15)

        expected = PVCoordinates(Vector3D(6778139, 0, 0), Vector3D(2.0 / 30.0, 0, 0))
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), propagator.propagate(start.shiftedBy(45.0)).getPVCoordinates().getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), propagator.propagate(start.shiftedBy(45.0)).getPVCoordinates().getVelocity()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), propagator.getPVCoordinates(start.shiftedBy(45.0), frame).getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), propagator.getPVCoordinates(start.shiftedBy(45.0), frame).getVelocity()), delta=1.0e-15)

        expected = PVCoordinates(Vector3D(6778140, 0, 0), Vector3D(2.0 / 30.0, 0, 0))
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), propagator.propagate(end).getPVCoordinates().getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), propagator.propagate(end).getPVCoordinates().getVelocity()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), propagator.getPVCoordinates(end, frame).getPosition()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), propagator.getPVCoordinates(end, frame).getVelocity()), delta=1.0e-15)

        initial_state = propagator.propagate(start)
        with self.assertRaises(OrekitException) as ctx:
            propagator.resetInitialState(initial_state)
        self.assertEqual(OrekitMessages.NON_RESETABLE_STATE, ctx.exception.getSpecifier())

        with self.assertRaises(Exception) as ctx:
            method = EphemerisSegmentPropagator.class_.getDeclaredMethod("resetIntermediateState", SpacecraftState.class_, Boolean.TYPE)
            method.setAccessible(True)
            method.invoke(propagator, initial_state, True)
        error = getattr(ctx.exception, "__cause__", None) or ctx.exception
        while True:
            if hasattr(error, "getSpecifier"):
                break
            next_error = None
            if hasattr(error, "getCause") and error.getCause() is not None:
                next_error = error.getCause()
            elif getattr(error, "__cause__", None) is not None:
                next_error = error.__cause__
            if next_error is None:
                break
            error = next_error
        self.assertEqual(OrekitMessages.NON_RESETABLE_STATE, error.getSpecifier())


if __name__ == "__main__":
    unittest.main()
