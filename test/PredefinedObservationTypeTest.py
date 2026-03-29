import unittest

from orekit_jpype import initVM
initVM()

from org.orekit.gnss import MeasurementType, PredefinedObservationType  # noqa: E402


class PredefinedObservationTypeTest(unittest.TestCase):

    def test_measurement_type(self):
        for rf in PredefinedObservationType.values():
            c = str(rf)[0]
            mtype = rf.getMeasurementType()
            if mtype == MeasurementType.PSEUDO_RANGE:
                self.assertIn(c, ('C', 'P'))
            elif mtype == MeasurementType.CARRIER_PHASE:
                self.assertEqual('L', c)
            elif mtype == MeasurementType.DOPPLER:
                self.assertEqual('D', c)
            elif mtype == MeasurementType.SIGNAL_STRENGTH:
                self.assertEqual('S', c)
            else:
                self.fail("unknown " + str(mtype))


if __name__ == '__main__':
    unittest.main()
