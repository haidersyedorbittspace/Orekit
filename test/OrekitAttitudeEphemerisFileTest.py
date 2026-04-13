"""Python translation of org.orekit.files.general.OrekitAttitudeEphemerisFileTest by Codex."""

import math
import os
import tempfile
import unittest

from orekit_jpype import initVM
initVM()

from java.io import BufferedWriter, FileOutputStream, OutputStreamWriter  # noqa: E402
from java.nio.charset import StandardCharsets  # noqa: E402
from java.util import ArrayList  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.geometry.euclidean.threed import Rotation  # noqa: E402
from org.orekit.attitudes import AttitudeProvider, FrameAlignedProvider  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory  # noqa: E402
from org.orekit.data import DataSource  # noqa: E402
from org.orekit.errors import OrekitIllegalArgumentException, OrekitMessages  # noqa: E402
from org.orekit.files.ccsds.definitions import CelestialBodyFrame, FrameFacade, SpacecraftBodyFrame, TimeSystem  # noqa: E402
from org.orekit.files.ccsds.ndm import ParserBuilder, WriterBuilder  # noqa: E402
from org.orekit.files.ccsds.ndm.adm import AdmHeader, AttitudeType  # noqa: E402
from org.orekit.files.ccsds.ndm.adm.aem import AemMetadata, AttitudeWriter  # noqa: E402
from org.orekit.files.ccsds.utils import FileFormat  # noqa: E402
from org.orekit.files.general import OrekitAttitudeEphemerisFile  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.orbits import KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import SpacecraftState  # noqa: E402
from org.orekit.propagation.analytical import KeplerianPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import AngularDerivativesFilter, Constants  # noqa: E402


class OrekitAttitudeEphemerisFileTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_get_satellites(self):
        file = OrekitAttitudeEphemerisFile()
        self.assertIsNotNone(file.addSatellite("ID1"))
        self.assertIsNotNone(file.addSatellite("ID2"))

    def test_writing_to_aem(self):
        quaternion_tolerance = 1.0e-5
        sat_id = "SATELLITE1"
        date = AbsoluteDate()
        frame = FramesFactory.getEME2000()
        body = CelestialBodyFactory.getEarth()
        mu = body.getGM()
        initial_orbit = KeplerianOrbit(
            10000000.0,
            0.1,
            math.radians(45.0),
            0.0,
            0.0,
            0.0,
            PositionAngleType.TRUE,
            frame,
            date,
            mu,
        )
        ref_rot = Rotation(0.72501, -0.64585, 0.018542, -0.23854, False)
        propagator = KeplerianPropagator(initial_orbit, FrameAlignedProvider(ref_rot))

        states = ArrayList()
        dt = 0.0
        while dt < 1200.0:
            states.add(propagator.propagate(date.shiftedBy(dt)))
            dt += 60.0

        ephemeris_file = OrekitAttitudeEphemerisFile()
        satellite = ephemeris_file.addSatellite(sat_id)
        satellite.addNewSegment(
            states,
            OrekitAttitudeEphemerisFile.OrekitSatelliteAttitudeEphemeris.DEFAULT_INTERPOLATION_METHOD,
            OrekitAttitudeEphemerisFile.OrekitSatelliteAttitudeEphemeris.DEFAULT_INTERPOLATION_SIZE,
            AngularDerivativesFilter.USE_RR,
        )

        self.assertEqual(sat_id, satellite.getId())
        self.assertAlmostEqual(0.0, states.get(0).getDate().durationFrom(satellite.getStart()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, states.get(states.size() - 1).getDate().durationFrom(satellite.getStop()), delta=1.0e-15)

        segment = satellite.getSegments().get(0)
        self.assertEqual(
            OrekitAttitudeEphemerisFile.OrekitSatelliteAttitudeEphemeris.DEFAULT_INTERPOLATION_METHOD,
            segment.getInterpolationMethod(),
        )
        self.assertEqual(
            OrekitAttitudeEphemerisFile.OrekitSatelliteAttitudeEphemeris.DEFAULT_INTERPOLATION_SIZE,
            segment.getInterpolationSamples(),
        )
        self.assertEqual(AngularDerivativesFilter.USE_RR, segment.getAvailableDerivatives())

        attitude = segment.getAttitudeProvider().getAttitude(initial_orbit, date, frame)
        self.assertEqual(frame, attitude.getReferenceFrame())
        self.assertAlmostEqual(ref_rot.getQ0(), attitude.getRotation().getQ0(), delta=quaternion_tolerance)
        self.assertAlmostEqual(ref_rot.getQ1(), attitude.getRotation().getQ1(), delta=quaternion_tolerance)
        self.assertAlmostEqual(ref_rot.getQ2(), attitude.getRotation().getQ2(), delta=quaternion_tolerance)
        self.assertAlmostEqual(ref_rot.getQ3(), attitude.getRotation().getQ3(), delta=quaternion_tolerance)

        fd, temp_aem = tempfile.mkstemp(suffix=".aem", prefix="OrekitAttitudeEphemerisFileTest")
        os.close(fd)
        try:
            with BufferedWriter(OutputStreamWriter(FileOutputStream(temp_aem), StandardCharsets.UTF_8)) as writer:
                header = AdmHeader()
                header.setFormatVersion(1.0)
                AttitudeWriter(
                    WriterBuilder().buildAemWriter(),
                    header,
                    self._dummy_metadata(),
                    FileFormat.KVN,
                    "",
                    Constants.JULIAN_DAY,
                    60,
                ).write(writer, ephemeris_file)

            ephemeris_from = ParserBuilder().buildAemParser().parseMessage(DataSource(temp_aem))
            segment = ephemeris_from.getSatellites().get(sat_id).getSegments().get(0)
            self.assertEqual(states.get(0).getDate(), segment.getStart())
            self.assertEqual(states.get(states.size() - 1).getDate(), segment.getStop())
            self.assertEqual(states.size(), segment.getAngularCoordinates().size())
            for i in range(states.size()):
                expected = states.get(i).getAttitude().getOrientation()
                actual = segment.getAngularCoordinates().get(i)
                self.assertEqual(expected.getDate(), actual.getDate())
                self.assertAlmostEqual(0.0, Rotation.distance(ref_rot, actual.getRotation()), delta=quaternion_tolerance)
        finally:
            if os.path.exists(temp_aem):
                os.unlink(temp_aem)

    def test_no_states(self):
        satellite = OrekitAttitudeEphemerisFile().addSatellite("SATELLITE1")
        with self.assertRaises(OrekitIllegalArgumentException) as ctx:
            satellite.addNewSegment(
                ArrayList(),
                OrekitAttitudeEphemerisFile.OrekitSatelliteAttitudeEphemeris.DEFAULT_INTERPOLATION_METHOD,
                OrekitAttitudeEphemerisFile.OrekitSatelliteAttitudeEphemeris.DEFAULT_INTERPOLATION_SIZE,
                AngularDerivativesFilter.USE_RR,
            )
        self.assertEqual(OrekitMessages.NULL_ARGUMENT, ctx.exception.getSpecifier())

    def test_not_enough_data_for_interpolation(self):
        date = AbsoluteDate()
        frame = FramesFactory.getEME2000()
        mu = CelestialBodyFactory.getEarth().getGM()
        state = SpacecraftState(
            KeplerianOrbit(10000000.0, 0.1, math.radians(45.0), 0.0, 0.0, 0.0, PositionAngleType.TRUE, frame, date, mu)
        )
        states = ArrayList()
        states.add(state)
        satellite = OrekitAttitudeEphemerisFile().addSatellite("SATELLITE1")
        with self.assertRaises(OrekitIllegalArgumentException) as ctx:
            satellite.addNewSegment(states, "LINEAR", 1, AngularDerivativesFilter.USE_R)
        self.assertEqual(OrekitMessages.NOT_ENOUGH_DATA, ctx.exception.getSpecifier())

    def _dummy_metadata(self):
        metadata = AemMetadata(4)
        metadata.setTimeSystem(TimeSystem.TT)
        metadata.setObjectID("SATELLITE1")
        metadata.setObjectName("transgalactic")
        metadata.getEndpoints().setFrameA(FrameFacade(FramesFactory.getGCRF(), CelestialBodyFrame.GCRF, None, None, "GCRF"))
        metadata.getEndpoints().setFrameB(
            FrameFacade(
                None,
                None,
                None,
                SpacecraftBodyFrame(SpacecraftBodyFrame.BaseEquipment.GYRO_FRAME, "1"),
                "GYRO FRAME 1",
            )
        )
        metadata.getEndpoints().setA2b(True)
        metadata.setStartTime(AbsoluteDate.J2000_EPOCH.shiftedBy(80 * Constants.JULIAN_CENTURY))
        metadata.setStopTime(metadata.getStartTime().shiftedBy(Constants.JULIAN_YEAR))
        metadata.setAttitudeType(AttitudeType.QUATERNION_DERIVATIVE)
        metadata.setIsFirst(True)
        return metadata


if __name__ == "__main__":
    unittest.main()
