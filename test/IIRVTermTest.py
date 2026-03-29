import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.orekit.errors import OrekitException, OrekitIllegalArgumentException  # noqa: E402
from org.orekit.files.iirv.terms import (  # noqa: E402
    CheckSumTerm, CoordinateSystemTerm, CrossSectionalAreaTerm, DataSourceTerm,
    DayOfYearTerm, DragCoefficientTerm, IIRVTermUtils, MassTerm, MessageClassTerm,
    MessageEndConstantTerm, MessageIDTerm, MessageSourceTerm, MessageStartConstantTerm,
    MessageTypeTerm, OriginIdentificationTerm, OriginatorRoutingIndicatorTerm,
    PositionVectorComponentTerm, RoutingIndicatorTerm, SequenceNumberTerm,
    SolarReflectivityCoefficientTerm, SpareConstantTerm, SupportIdCodeTerm,
    TransferTypeConstantTerm, VectorTypeTerm, VehicleIdCodeTerm, VelocityVectorComponentTerm)
from org.orekit.files.iirv.terms.base import DoubleValuedIIRVTerm  # noqa: E402


class IIRVTermTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/regular-data")

    def test_check_sum_term(self):
        self.assertEqual(12, CheckSumTerm(12).value())
        self.assertEqual(12, CheckSumTerm("012").value())
        self.assertEqual("012", CheckSumTerm("012").toEncodedString())

        with self.assertRaises(OrekitIllegalArgumentException):
            CheckSumTerm(1000)
        with self.assertRaises(OrekitIllegalArgumentException):
            CheckSumTerm("x")
        with self.assertRaises(OrekitIllegalArgumentException):
            CheckSumTerm(-12)

        self.assertTrue(CheckSumTerm.validateLineCheckSum("00000000000000000-0000000001"))
        self.assertFalse(CheckSumTerm.validateLineCheckSum("00000000000000000-0000000000"))
        self.assertTrue(CheckSumTerm.validateLineCheckSum("00000000000000000 0000000000"))
        self.assertFalse(CheckSumTerm.validateLineCheckSum("00000000000000000 0000000001"))

        term1 = MessageClassTerm.NOMINAL
        term2 = DayOfYearTerm(202)
        term3 = VelocityVectorComponentTerm(-5.211)

        self.assertEqual(1,  CheckSumTerm.fromIIRVTerms(term1).value())
        self.assertEqual(4,  CheckSumTerm.fromIIRVTerms(term2).value())
        self.assertEqual(10, CheckSumTerm.fromIIRVTerms(term3).value())
        self.assertEqual(15, CheckSumTerm.fromIIRVTerms(term1, term2, term3).value())

    def test_coordinate_system_term(self):
        self.assertEqual(CoordinateSystemTerm("1"), CoordinateSystemTerm.GEOCENTRIC_TRUE_OF_DATE_ROTATING)
        self.assertEqual(CoordinateSystemTerm("2"), CoordinateSystemTerm.GEOCENTRIC_MEAN_B1950)
        self.assertEqual(CoordinateSystemTerm("3"), CoordinateSystemTerm.HELIOCENTRIC_B1950)
        self.assertEqual(CoordinateSystemTerm("4"), CoordinateSystemTerm.JPL_RESERVED_1)
        self.assertEqual(CoordinateSystemTerm("5"), CoordinateSystemTerm.JPL_RESERVED_2)
        self.assertEqual(CoordinateSystemTerm("6"), CoordinateSystemTerm.GEOCENTRIC_MEAN_OF_J2000)
        self.assertEqual(CoordinateSystemTerm("7"), CoordinateSystemTerm.HELIOCENTRIC_J2000)

        self.assertEqual(CoordinateSystemTerm("6"), CoordinateSystemTerm(6))
        self.assertEqual(CoordinateSystemTerm("6").hashCode(), CoordinateSystemTerm(6).hashCode())

        for bad in ["0", "-1", " 1", "1 ", "8"]:
            with self.assertRaises(OrekitIllegalArgumentException):
                CoordinateSystemTerm(bad)
        for bad_int in [0, -1, 8]:
            with self.assertRaises(OrekitIllegalArgumentException):
                CoordinateSystemTerm(bad_int)

        self.assertEqual("EME2000", str(CoordinateSystemTerm.GEOCENTRIC_MEAN_OF_J2000.getFrame()))
        self.assertEqual("Sun/inertial", str(CoordinateSystemTerm.HELIOCENTRIC_J2000.getFrame()))

        for unmapped in [CoordinateSystemTerm.GEOCENTRIC_MEAN_B1950,
                         CoordinateSystemTerm.HELIOCENTRIC_B1950,
                         CoordinateSystemTerm.JPL_RESERVED_1,
                         CoordinateSystemTerm.JPL_RESERVED_2]:
            with self.assertRaises(OrekitException):
                unmapped.getFrame()

    def test_cross_sectional_area_term(self):
        self.assertEqual(CrossSectionalAreaTerm.UNUSED, CrossSectionalAreaTerm(0))
        self.assertEqual(CrossSectionalAreaTerm("23181"), CrossSectionalAreaTerm(231.81))
        self.assertEqual(CrossSectionalAreaTerm("23181"), CrossSectionalAreaTerm(231.811))
        self.assertEqual(CrossSectionalAreaTerm("23181"), CrossSectionalAreaTerm(231.808))
        self.assertEqual(CrossSectionalAreaTerm("23181").hashCode(), CrossSectionalAreaTerm(231.808).hashCode())

    def test_data_source_term(self):
        self.assertEqual(DataSourceTerm.NOMINAL,       DataSourceTerm("1"))
        self.assertEqual(DataSourceTerm.NOMINAL,       DataSourceTerm(1))
        self.assertEqual(DataSourceTerm.REAL_TIME,     DataSourceTerm("2"))
        self.assertEqual(DataSourceTerm.REAL_TIME,     DataSourceTerm(2))
        self.assertEqual(DataSourceTerm.OFFLINE,       DataSourceTerm("3"))
        self.assertEqual(DataSourceTerm.OFFLINE,       DataSourceTerm(3))
        self.assertEqual(DataSourceTerm.OFFLINE_MEAN,  DataSourceTerm("4"))
        self.assertEqual(DataSourceTerm.OFFLINE_MEAN,  DataSourceTerm(4))

    def test_drag_coefficient_term(self):
        self.assertEqual(DragCoefficientTerm("1234"), DragCoefficientTerm(12.34))
        self.assertEqual(DragCoefficientTerm.UNUSED,  DragCoefficientTerm(0))

    def test_mass_term(self):
        self.assertEqual(MassTerm("00010000"), MassTerm(1000.0))
        self.assertEqual(MassTerm.UNUSED,      MassTerm(0))

    def test_message_class_term(self):
        self.assertEqual(MessageClassTerm.NOMINAL,        MessageClassTerm(10))
        self.assertEqual(MessageClassTerm.NOMINAL,        MessageClassTerm("10"))
        self.assertEqual(MessageClassTerm.INFLIGHT_UPDATE, MessageClassTerm(15))
        self.assertEqual(MessageClassTerm.INFLIGHT_UPDATE, MessageClassTerm("15"))

        with self.assertRaises(OrekitIllegalArgumentException):
            MessageClassTerm(1)
        with self.assertRaises(OrekitIllegalArgumentException):
            MessageClassTerm("1")
        with self.assertRaises(OrekitIllegalArgumentException):
            MessageClassTerm(-10)

    def test_message_end_constant_term(self):
        self.assertEqual("ITERM", MessageEndConstantTerm().value())
        self.assertEqual(MessageEndConstantTerm.MESSAGE_END_TERM_STRING, MessageEndConstantTerm().value())

    def test_message_id_term(self):
        self.assertEqual(MessageIDTerm(9381225), MessageIDTerm("9381225"))
        with self.assertRaises(OrekitIllegalArgumentException):
            MessageIDTerm("938122A")

    def test_message_source_term(self):
        self.assertEqual("0", MessageSourceTerm.DEFAULT.value())
        self.assertEqual("0", MessageSourceTerm("0").value())
        self.assertEqual("A", MessageSourceTerm("A").value())
        self.assertEqual("a", MessageSourceTerm("a").value())

        with self.assertRaises(OrekitIllegalArgumentException):
            MessageSourceTerm(",")
        with self.assertRaises(OrekitIllegalArgumentException):
            MessageSourceTerm("")

    def test_message_start_constant_term(self):
        self.assertEqual("GIIRV", MessageStartConstantTerm().value())

    def test_message_type_term(self):
        self.assertEqual(MessageTypeTerm("03"), MessageTypeTerm.DEFAULT)
        self.assertEqual("03", MessageTypeTerm("03").value())
        self.assertEqual("B9", MessageTypeTerm("B9").value())
        self.assertEqual("a ", MessageTypeTerm("a ").value())

        with self.assertRaises(OrekitIllegalArgumentException):
            MessageTypeTerm("$2")
        with self.assertRaises(OrekitIllegalArgumentException):
            MessageTypeTerm("222")
        with self.assertRaises(OrekitIllegalArgumentException):
            MessageTypeTerm("q")

    def test_originator_routing_indicator_term(self):
        self.assertEqual(OriginatorRoutingIndicatorTerm("GCQU"), OriginatorRoutingIndicatorTerm.GCQU)
        self.assertEqual(OriginatorRoutingIndicatorTerm("GAQD"), OriginatorRoutingIndicatorTerm.GAQD)

    def test_origin_identification_term(self):
        self.assertEqual(OriginIdentificationTerm(" "), OriginIdentificationTerm.GSFC)
        self.assertEqual(OriginIdentificationTerm("Z"), OriginIdentificationTerm.WLP)
        self.assertEqual(OriginIdentificationTerm("E"), OriginIdentificationTerm.ETR)
        self.assertEqual(OriginIdentificationTerm("L"), OriginIdentificationTerm.JPL)
        self.assertEqual(OriginIdentificationTerm("W"), OriginIdentificationTerm.WTR)
        self.assertEqual(OriginIdentificationTerm("J"), OriginIdentificationTerm.JSC)
        self.assertEqual(OriginIdentificationTerm("P"), OriginIdentificationTerm.PMR)
        self.assertEqual(OriginIdentificationTerm("A"), OriginIdentificationTerm.CSTC)
        self.assertEqual(OriginIdentificationTerm("K"), OriginIdentificationTerm.KMR)
        self.assertEqual(OriginIdentificationTerm("C"), OriginIdentificationTerm.CNES)

        with self.assertRaises(OrekitIllegalArgumentException):
            OriginIdentificationTerm("GSFC")

    def test_position_vector_component_term(self):
        self.assertEqual(PositionVectorComponentTerm(1800799.012),   PositionVectorComponentTerm(" 000001800799"))
        self.assertEqual(PositionVectorComponentTerm(-2068482.799),  PositionVectorComponentTerm("-000002068483"))

        pos_int    = 2954112
        pos_long   = 2954112
        pos_string = " 000002954112"
        self.assertEqual(PositionVectorComponentTerm(pos_int),  PositionVectorComponentTerm(pos_string))
        self.assertEqual(PositionVectorComponentTerm(pos_long), PositionVectorComponentTerm(pos_int))
        self.assertEqual(PositionVectorComponentTerm(-2954112), PositionVectorComponentTerm("-000002954112"))
        self.assertEqual(pos_int, PositionVectorComponentTerm(pos_long).toInt())

        self.assertEqual(1234, DoubleValuedIIRVTerm.computeValueFromString("1234", 0))

        with self.assertRaises(OrekitIllegalArgumentException):
            PositionVectorComponentTerm(" 00000799")
        with self.assertRaises(OrekitIllegalArgumentException):
            PositionVectorComponentTerm(" 00000000000000799")
        with self.assertRaises(OrekitIllegalArgumentException):
            PositionVectorComponentTerm(" 0000079a")
        with self.assertRaises(OrekitIllegalArgumentException):
            PositionVectorComponentTerm("0000001800799")
        with self.assertRaises(OrekitIllegalArgumentException):
            PositionVectorComponentTerm(99999999999991)
        with self.assertRaises(OrekitIllegalArgumentException):
            PositionVectorComponentTerm(-99999999999991)

        pos_zero = PositionVectorComponentTerm(" 000000000000")
        neg_zero = PositionVectorComponentTerm("-000000000000")
        self.assertEqual(pos_zero.toInt(),           neg_zero.toInt())
        self.assertEqual(pos_zero.value(),           neg_zero.value())
        self.assertEqual(pos_zero.toEncodedString(), neg_zero.toEncodedString())

    def test_routing_indicator_term(self):
        self.assertEqual(RoutingIndicatorTerm("GSFC"), RoutingIndicatorTerm.GSFC)
        self.assertEqual(RoutingIndicatorTerm(" WLP"), RoutingIndicatorTerm.WLP)
        self.assertEqual(RoutingIndicatorTerm(" ETR"), RoutingIndicatorTerm.ETR)
        self.assertEqual(RoutingIndicatorTerm(" JPL"), RoutingIndicatorTerm.JPL)
        self.assertEqual(RoutingIndicatorTerm(" WTR"), RoutingIndicatorTerm.WTR)
        self.assertEqual(RoutingIndicatorTerm(" JSC"), RoutingIndicatorTerm.JSC)
        self.assertEqual(RoutingIndicatorTerm(" PMR"), RoutingIndicatorTerm.PMR)
        self.assertEqual(RoutingIndicatorTerm("CSTC"), RoutingIndicatorTerm.CSTC)
        self.assertEqual(RoutingIndicatorTerm(" KMR"), RoutingIndicatorTerm.KMR)
        self.assertEqual(RoutingIndicatorTerm("CNES"), RoutingIndicatorTerm.CNES)
        self.assertEqual(RoutingIndicatorTerm("MANY"), RoutingIndicatorTerm.MANY)

        with self.assertRaises(OrekitIllegalArgumentException):
            RoutingIndicatorTerm(" ")
        with self.assertRaises(OrekitIllegalArgumentException):
            RoutingIndicatorTerm("KMR")

    def test_sequence_number_term(self):
        self.assertEqual(SequenceNumberTerm("000"), SequenceNumberTerm(0))
        self.assertEqual(SequenceNumberTerm("123"), SequenceNumberTerm(123))

        with self.assertRaises(OrekitIllegalArgumentException):
            SequenceNumberTerm(-1)
        with self.assertRaises(OrekitIllegalArgumentException):
            SequenceNumberTerm(1000)

    def test_solar_reflectivity_coefficient_term(self):
        self.assertEqual(SolarReflectivityCoefficientTerm(" 1000000"), SolarReflectivityCoefficientTerm(1))
        self.assertEqual(SolarReflectivityCoefficientTerm.UNUSED, SolarReflectivityCoefficientTerm(0))
        self.assertEqual(SolarReflectivityCoefficientTerm("-1000001"), SolarReflectivityCoefficientTerm(-1.000001))
        self.assertEqual(SolarReflectivityCoefficientTerm("-1000001"), SolarReflectivityCoefficientTerm(-1.0000006))

        with self.assertRaises(OrekitIllegalArgumentException):
            SolarReflectivityCoefficientTerm(10)

    def test_spare_constant_term(self):
        self.assertEqual(" ", SpareConstantTerm().value())
        self.assertEqual(SpareConstantTerm.SPARE_TERM_STRING, SpareConstantTerm().value())

    def test_support_id_code_term(self):
        self.assertEqual(SupportIdCodeTerm("3254"), SupportIdCodeTerm(3254))

        with self.assertRaises(OrekitIllegalArgumentException):
            SupportIdCodeTerm(-1)
        with self.assertRaises(OrekitIllegalArgumentException):
            SupportIdCodeTerm(10000)

    def test_transfer_type_constant_term(self):
        self.assertEqual("1", TransferTypeConstantTerm().value())
        self.assertEqual(TransferTypeConstantTerm.TRANSFER_TYPE_TERM_STRING, TransferTypeConstantTerm().value())

    def test_vector_type_term(self):
        self.assertEqual(VectorTypeTerm.FREE_FLIGHT,       VectorTypeTerm("1"))
        self.assertEqual(VectorTypeTerm.FORCED,            VectorTypeTerm("2"))
        self.assertEqual(VectorTypeTerm.SPARE3,            VectorTypeTerm("3"))
        self.assertEqual(VectorTypeTerm.MANEUVER_IGNITION, VectorTypeTerm("4"))
        self.assertEqual(VectorTypeTerm.MANEUVER_CUTOFF,   VectorTypeTerm("5"))
        self.assertEqual(VectorTypeTerm.REENTRY,           VectorTypeTerm("6"))
        self.assertEqual(VectorTypeTerm.POWERED_FLIGHT,    VectorTypeTerm("7"))
        self.assertEqual(VectorTypeTerm.STATIONARY,        VectorTypeTerm("8"))
        self.assertEqual(VectorTypeTerm.SPARE9,            VectorTypeTerm("9"))
        self.assertEqual(VectorTypeTerm("8"), VectorTypeTerm(8))

    def test_vehicle_id_code_term(self):
        self.assertEqual(VehicleIdCodeTerm.DEFAULT, VehicleIdCodeTerm(1))
        self.assertEqual(VehicleIdCodeTerm(2), VehicleIdCodeTerm("02"))

        with self.assertRaises(OrekitIllegalArgumentException):
            VehicleIdCodeTerm(0)
        with self.assertRaises(OrekitIllegalArgumentException):
            VehicleIdCodeTerm("1")

    def test_velocity_vector_component_term(self):
        self.assertEqual(VelocityVectorComponentTerm(1800.799),   VelocityVectorComponentTerm(" 000001800799"))
        self.assertEqual(VelocityVectorComponentTerm(-1800.799),  VelocityVectorComponentTerm("-000001800799"))
        self.assertEqual(VelocityVectorComponentTerm(1800),       VelocityVectorComponentTerm(" 000001800000"))
        self.assertEqual(VelocityVectorComponentTerm(1800),       VelocityVectorComponentTerm(1800))
        self.assertEqual(VelocityVectorComponentTerm(-1800),      VelocityVectorComponentTerm("-000001800000"))
        self.assertEqual(VelocityVectorComponentTerm(1800.99999), VelocityVectorComponentTerm(" 000001801000"))
        self.assertEqual(VelocityVectorComponentTerm(1800.7999),  VelocityVectorComponentTerm(" 000001800800"))
        self.assertEqual(VelocityVectorComponentTerm(1800.00001), VelocityVectorComponentTerm(" 000001800000"))
        self.assertEqual(VelocityVectorComponentTerm(1800.7991),  VelocityVectorComponentTerm(" 000001800799"))
        self.assertEqual(VelocityVectorComponentTerm(1800.7925),  VelocityVectorComponentTerm(" 000001800793"))
        self.assertEqual(VelocityVectorComponentTerm(-1800.7999), VelocityVectorComponentTerm("-000001800800"))
        self.assertEqual(VelocityVectorComponentTerm(1800.799).hashCode(),
                         VelocityVectorComponentTerm(" 000001800799").hashCode())

        pos_zero_one = VelocityVectorComponentTerm(" 000000000000")
        pos_zero_two = VelocityVectorComponentTerm(1e-16)
        neg_zero_one = VelocityVectorComponentTerm("-000000000000")
        neg_zero_two = VelocityVectorComponentTerm(-1e-16)
        self.assertEqual(pos_zero_one.toEncodedString(), pos_zero_two.toEncodedString())
        self.assertEqual(pos_zero_one.toEncodedString(), neg_zero_one.toEncodedString())
        self.assertEqual(pos_zero_one.toEncodedString(), neg_zero_two.toEncodedString())

        with self.assertRaises(OrekitIllegalArgumentException):
            VelocityVectorComponentTerm(" 00000799")
        with self.assertRaises(OrekitIllegalArgumentException):
            VelocityVectorComponentTerm(" 00000000000000799")
        with self.assertRaises(OrekitIllegalArgumentException):
            VelocityVectorComponentTerm(" 0000079a")
        with self.assertRaises(OrekitIllegalArgumentException):
            VelocityVectorComponentTerm("0000001800799")
        with self.assertRaises(OrekitIllegalArgumentException):
            VelocityVectorComponentTerm(9999999999.999)
        with self.assertRaises(OrekitIllegalArgumentException):
            VelocityVectorComponentTerm(-9999999999.999)

    def test_line_padding(self):
        test_string = "X"
        self.assertEqual("--X", IIRVTermUtils.addPadding(test_string, '-', 3, True))
        self.assertEqual("X--", IIRVTermUtils.addPadding(test_string, '-', 3, False))
        self.assertEqual("---", IIRVTermUtils.addPadding("", '-', 3, False))

        with self.assertRaises(OrekitException):
            IIRVTermUtils.addPadding(test_string, '-', -1, True)


if __name__ == '__main__':
    unittest.main()
