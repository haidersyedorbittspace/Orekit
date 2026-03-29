import sys
import unittest

import orekit_jpype as orekit
orekit.initVM()

from org.hipparchus.util import FastMath  # noqa: E402
from org.orekit.estimation.measurements import AngularAzEl, ObservableSatellite, Range  # noqa: E402
from org.orekit.estimation.measurements.generation import (  # noqa: E402
    AngularAzElBuilder, EventBasedScheduler, Generator, GatheringSubscriber,  # noqa: E402
    RangeBuilder, SignSemantic,
)
from org.orekit.orbits import OrbitType, PositionAngleType  # noqa: E402
from org.orekit.time import FixedStepSelector, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants  # noqa: E402

sys.path.insert(0, '.')
from EstimationTestUtils import EstimationTestUtils  # noqa: E402
from Force import POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON  # noqa: E402


class GeneratorTest(unittest.TestCase):

    def test_issue557(self):
        detector = EstimationTestUtils.getElevationDetector(
            self.context.stations.get(0).getBaseFrame(),
            FastMath.toRadians(0.0)
        )

        az_el_error = [FastMath.toRadians(0.015), FastMath.toRadians(0.015)]
        baseweight = [1.0, 1.0]
        range_sigma = 40.0
        range_bw = 1.0

        obs = ObservableSatellite(0)
        rB   = RangeBuilder(None, self.context.stations.get(0), False, range_sigma, range_bw, obs)
        aAEB = AngularAzElBuilder(None, self.context.stations.get(0), az_el_error, baseweight, obs)

        time_to_end = Constants.JULIAN_DAY
        initial_date = self.context.initialOrbit.getDate()
        final_date   = initial_date.shiftedBy(time_to_end)

        num_prop = EstimationTestUtils.createPropagator(self.context.initialOrbit, self.propagatorBuilder)

        fss_ae = FixedStepSelector(10.0, TimeScalesFactory.getUTC())
        fss_r  = FixedStepSelector(10.0, TimeScalesFactory.getUTC())

        # SignSemantic.FEASIBLE_MEASUREMENT_WHEN_NEGATIVE because detector fires when satellite
        # is below minimum elevation (negative sign = below horizon relative to min elevation)
        eBS  = EventBasedScheduler(rB,   fss_ae, num_prop, detector, SignSemantic.FEASIBLE_MEASUREMENT_WHEN_NEGATIVE)
        aeBS = EventBasedScheduler(aAEB, fss_r,  num_prop, detector, SignSemantic.FEASIBLE_MEASUREMENT_WHEN_NEGATIVE)

        genR = Generator()
        genR.addPropagator(num_prop)
        genR.addScheduler(aeBS)
        genR.addScheduler(eBS)

        gatherer = GatheringSubscriber()
        genR.addSubscriber(gatherer)

        genR.generate(initial_date, final_date)
        generated = gatherer.getGeneratedMeasurements()

        nb_az_el  = 0
        nb_range  = 0
        for m in generated:
            mtype = m.getObservedMeasurement().getMeasurementType()
            if mtype == AngularAzEl.MEASUREMENT_TYPE:
                nb_az_el += 1
            elif mtype == Range.MEASUREMENT_TYPE:
                nb_range += 1
            else:
                self.fail(f"unexpected measurement type: {m.__class__.__name__}")

        self.assertEqual(740, nb_az_el)
        self.assertEqual(740, nb_range)

    def setUp(self):
        self.context = EstimationTestUtils.eccentricContext("regular-data:potential:tides")
        self.propagatorBuilder = self.context.createBuilder(
            OrbitType.KEPLERIAN, PositionAngleType.TRUE, True,
            1.0e-6, 300.0, 0.001,
            POTENTIAL, THIRD_BODY_SUN, THIRD_BODY_MOON
        )


if __name__ == '__main__':
    unittest.main()
