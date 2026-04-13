"""Python translation of org.orekit.files.general.OrekitEphemerisFileTest by Codex."""

import math
import os
import tempfile
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from java.util import ArrayList  # noqa: E402
from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.attitudes import FrameAlignedProvider  # noqa: E402
from org.orekit.bodies import CelestialBodyFactory, GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.data import DataSource  # noqa: E402
from org.orekit.files.ccsds.definitions import BodyFacade, FrameFacade, TimeSystem  # noqa: E402
from org.orekit.files.ccsds.ndm import ParserBuilder, WriterBuilder  # noqa: E402
from org.orekit.files.ccsds.ndm.odm.oem import EphemerisOemWriter, OemMetadata  # noqa: E402
from org.orekit.files.ccsds.utils import FileFormat  # noqa: E402
from org.orekit.files.general import EphemerisSegmentPropagator, OrekitEphemerisFile  # noqa: E402
from org.orekit.frames import FramesFactory, TopocentricFrame  # noqa: E402
from org.orekit.orbits import CartesianOrbit, KeplerianOrbit, PositionAngleType  # noqa: E402
from org.orekit.propagation import SpacecraftState, SpacecraftStateInterpolator  # noqa: E402
from org.orekit.propagation.analytical import Ephemeris, KeplerianPropagator  # noqa: E402
from org.orekit.propagation.events import ElevationDetector, EventsLogger  # noqa: E402
from org.orekit.time import AbsoluteDate  # noqa: E402
from org.orekit.utils import CartesianDerivativesFilter, Constants, IERSConventions  # noqa: E402


class OrekitEphemerisFileTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_orekit_ephemeris_file(self):
        self.assertIsNotNone(OrekitEphemerisFile())

    def test_get_satellites(self):
        file = OrekitEphemerisFile()
        self.assertIsNotNone(file.addSatellite("ID1"))
        self.assertIsNotNone(file.addSatellite("ID2"))

    def test_writing_to_oem_kvn(self):
        self._do_test_writing_to_oem(FileFormat.KVN)

    def test_writing_to_oem_xml(self):
        self._do_test_writing_to_oem(FileFormat.XML)

    def _do_test_writing_to_oem(self, file_format):
        mu_tolerance = 1e-12
        position_tolerance = 1.0
        velocity_tolerance = 1e-2
        sat_id = "SATELLITE1"
        sma = 10000000.0
        inc = math.radians(45.0)
        ecc = 0.001
        raan = 0.0
        pa = 0.0
        ta = 0.0
        date = AbsoluteDate()
        frame = FramesFactory.getGCRF()
        body = CelestialBodyFactory.getEarth()
        mu = body.getGM()
        initial_orbit = KeplerianOrbit(sma, ecc, inc, pa, raan, ta, PositionAngleType.TRUE, frame, date, mu)
        propagator = KeplerianPropagator(initial_orbit)

        propagation_duration_seconds = 86400.0
        step_size_seconds = 60.0
        states = []
        dt = 0.0
        while dt < propagation_duration_seconds:
            states.append(propagator.propagate(date.shiftedBy(dt)))
            dt += step_size_seconds

        ephemeris_file = OrekitEphemerisFile()
        satellite = ephemeris_file.addSatellite(sat_id)
        java_states = ArrayList()
        for state in states:
            java_states.add(state)
        satellite.addNewSegment(java_states)
        self.assertEqual(sat_id, satellite.getId())
        self.assertAlmostEqual(body.getGM(), satellite.getMu(), delta=mu_tolerance)
        self.assertAlmostEqual(0.0, states[0].getDate().durationFrom(satellite.getStart()), delta=1.0e-15)
        self.assertAlmostEqual(0.0, states[-1].getDate().durationFrom(satellite.getStop()), delta=1.0e-15)
        self.assertEqual(CartesianDerivativesFilter.USE_PV, satellite.getSegments().get(0).getAvailableDerivatives())
        self.assertEqual("GCRF", satellite.getSegments().get(0).getFrame().getName())
        self.assertAlmostEqual(body.getGM(), satellite.getSegments().get(0).getMu(), delta=mu_tolerance)

        fd, temp_oem = tempfile.mkstemp(suffix=".oem", prefix="OrekitEphemerisFileTest")
        os.close(fd)
        try:
            template = OemMetadata(2)
            template.setTimeSystem(TimeSystem.UTC)
            template.setObjectID(sat_id)
            template.setObjectName(sat_id)
            template.setCenter(BodyFacade("EARTH", CelestialBodyFactory.getCelestialBodies().getEarth()))
            template.setReferenceFrame(FrameFacade.map(FramesFactory.getEME2000()))
            writer = EphemerisOemWriter(
                WriterBuilder().buildOemWriter(),
                None,
                template,
                file_format,
                "dummy",
                Constants.JULIAN_DAY,
                60,
            )
            writer.write(temp_oem, ephemeris_file)

            parser = ParserBuilder().withMu(body.getGM()).withDefaultInterpolationDegree(2).buildOemParser()
            ephemeris_from = parser.parse(DataSource(temp_oem))
            segment = ephemeris_from.getSatellites().get(sat_id).getSegments().get(0)

            self.assertEqual(states[0].getDate(), segment.getStart())
            self.assertEqual(states[-1].getDate(), segment.getStop())
            self.assertEqual(len(states), segment.getCoordinates().size())
            self.assertEqual(frame, segment.getFrame())
            self.assertAlmostEqual(body.getGM(), segment.getMu(), delta=mu_tolerance)
            self.assertEqual(CartesianDerivativesFilter.USE_PV, segment.getAvailableDerivatives())
            self.assertEqual("GCRF", segment.getFrame().getName())
            for i, state in enumerate(states):
                expected = state.getPVCoordinates()
                actual = segment.getCoordinates().get(i)
                self.assertEqual(expected.getDate(), actual.getDate())
                self.assertAlmostEqual(0.0, Vector3D.distance(expected.getPosition(), actual.getPosition()), delta=position_tolerance)
                self.assertAlmostEqual(0.0, Vector3D.distance(expected.getVelocity(), actual.getVelocity()), delta=velocity_tolerance)

            parent_shape = OneAxisEllipsoid(
                Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
                Constants.WGS84_EARTH_FLATTENING,
                FramesFactory.getITRF(IERSConventions.IERS_2010, True),
            )
            point = GeodeticPoint(0.0, 0.0, 0.0)
            topo = TopocentricFrame(parent_shape, point, "testPoint1")
            elevation_detector = ElevationDetector(topo)

            ephemeris_segment_propagator = EphemerisSegmentPropagator(segment, FrameAlignedProvider(segment.getInertialFrame()))
            lookup_logger = EventsLogger()
            ephemeris_segment_propagator.addEventDetector(lookup_logger.monitorDetector(elevation_detector))

            reference_logger = EventsLogger()
            propagator.clearEventsDetectors()
            propagator.addEventDetector(reference_logger.monitorDetector(elevation_detector))

            propagator.propagate(segment.getStart(), segment.getStop())
            ephemeris_segment_propagator.propagate(segment.getStart(), segment.getStop())

            date_epsilon = 4.2e-5
            self.assertGreater(reference_logger.getLoggedEvents().size(), 0)
            self.assertEqual(reference_logger.getLoggedEvents().size(), lookup_logger.getLoggedEvents().size())
            for i in range(reference_logger.getLoggedEvents().size()):
                reference = reference_logger.getLoggedEvents().get(i)
                actual = lookup_logger.getLoggedEvents().get(i)
                self.assertAlmostEqual(
                    0.0,
                    abs(reference.getState().getDate().durationFrom(actual.getState().getDate())),
                    delta=date_epsilon,
                )

            embedded_propagator = segment.getPropagator(FrameAlignedProvider(segment.getInertialFrame()))
            embedded_prop_logger = EventsLogger()
            embedded_propagator.addEventDetector(embedded_prop_logger.monitorDetector(elevation_detector))
            embedded_propagator.propagate(segment.getStart(), segment.getStop())
            self.assertEqual(reference_logger.getLoggedEvents().size(), embedded_prop_logger.getLoggedEvents().size())
            for i in range(reference_logger.getLoggedEvents().size()):
                reference = reference_logger.getLoggedEvents().get(i)
                actual = embedded_prop_logger.getLoggedEvents().get(i)
                self.assertAlmostEqual(
                    0.0,
                    abs(reference.getState().getDate().durationFrom(actual.getState().getDate())),
                    delta=date_epsilon,
                )

            read_in_states = ArrayList()
            for coordinates in segment.getCoordinates():
                read_in_states.add(SpacecraftState(CartesianOrbit(coordinates, frame, mu)))

            interpolator = SpacecraftStateInterpolator(5, frame, frame)
            direct_ephem_prop = Ephemeris(read_in_states, interpolator)
            direct_ephem_prop_logger = EventsLogger()
            direct_ephem_prop.addEventDetector(direct_ephem_prop_logger.monitorDetector(elevation_detector))
            direct_ephem_prop.propagate(segment.getStart(), segment.getStop())
            self.assertEqual(reference_logger.getLoggedEvents().size(), direct_ephem_prop_logger.getLoggedEvents().size())
            for i in range(reference_logger.getLoggedEvents().size()):
                reference = reference_logger.getLoggedEvents().get(i)
                actual = direct_ephem_prop_logger.getLoggedEvents().get(i)
                self.assertAlmostEqual(
                    0.0,
                    abs(reference.getState().getDate().durationFrom(actual.getState().getDate())),
                    delta=date_epsilon,
                )
        finally:
            if os.path.exists(temp_oem):
                os.unlink(temp_oem)


if __name__ == '__main__':
    unittest.main()
