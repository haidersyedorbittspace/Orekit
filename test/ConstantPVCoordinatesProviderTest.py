# Python version translated from Java by Claude
# Original: org.orekit.utils.ConstantPVCoordinatesProviderTest

import math
import random
import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Vector3D  # noqa: E402
from org.orekit.bodies import GeodeticPoint  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.models.earth import ReferenceEllipsoid  # noqa: E402
from org.orekit.time import AbsoluteDate, DateTimeComponents, TimeScalesFactory  # noqa: E402
from org.orekit.utils import (ConstantPVCoordinatesProvider, IERSConventions,  # noqa: E402
                               PVCoordinates, TimeStampedPVCoordinates)  # noqa: E402


class ConstantPVCoordinatesProviderTest(unittest.TestCase):

    def test_verify_ellipsoid_location(self):
        itrf = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        body = ReferenceEllipsoid.getWgs84(itrf)

        point = GeodeticPoint(math.radians(39.952330), math.radians(-75.16379), 12.192)

        pos_itrf = body.transform(point)
        vel_itrf = Vector3D.ZERO
        pv_itrf = PVCoordinates(pos_itrf, vel_itrf)

        gcrf    = FramesFactory.getGCRF()
        eme2000 = FramesFactory.getEME2000()

        utc   = TimeScalesFactory.getUTC()
        epoch = AbsoluteDate(DateTimeComponents.parseDateTime("2022-06-01T10:35:00Z"), utc)

        pv_prov = ConstantPVCoordinatesProvider(point, body)

        # verify at epoch
        tpv_itrf = pv_prov.getPVCoordinates(epoch, itrf)
        self.assertEqual(epoch,       tpv_itrf.getDate())
        self.assertEqual(pos_itrf,    tpv_itrf.getPosition())
        self.assertEqual(vel_itrf,    tpv_itrf.getVelocity())
        self.assertEqual(Vector3D.ZERO, tpv_itrf.getAcceleration())

        pv_gcrf = itrf.getTransformTo(gcrf, epoch).transformPVCoordinates(pv_itrf)
        tpv_gcrf = pv_prov.getPVCoordinates(epoch, gcrf)
        self.assertEqual(epoch,                  tpv_gcrf.getDate())
        self.assertEqual(pv_gcrf.getPosition(),  tpv_gcrf.getPosition())
        self.assertEqual(pv_gcrf.getVelocity(),  tpv_gcrf.getVelocity())
        self.assertEqual(pv_gcrf.getAcceleration(), tpv_gcrf.getAcceleration())

        pv_eme2000 = itrf.getTransformTo(eme2000, epoch).transformPVCoordinates(pv_itrf)
        tpv_eme2000 = pv_prov.getPVCoordinates(epoch, eme2000)
        self.assertEqual(epoch,                      tpv_eme2000.getDate())
        self.assertEqual(pv_eme2000.getPosition(),   tpv_eme2000.getPosition())
        self.assertEqual(pv_eme2000.getVelocity(),   tpv_eme2000.getVelocity())
        self.assertEqual(pv_eme2000.getAcceleration(), tpv_eme2000.getAcceleration())

        rng = random.Random()
        for _ in range(100):
            dt = rng.uniform(1.0, 604800.0)
            date = epoch.shiftedBy(dt)

            # verify itrf
            actual_itrf = pv_prov.getPVCoordinates(date, itrf)
            self.assertEqual(date,         actual_itrf.getDate())
            self.assertEqual(pos_itrf,     actual_itrf.getPosition())
            self.assertEqual(vel_itrf,     actual_itrf.getVelocity())
            self.assertEqual(Vector3D.ZERO, actual_itrf.getAcceleration())

            # verify gcrf
            expected_gcrf = itrf.getTransformTo(gcrf, date).transformPVCoordinates(pv_itrf)
            actual_gcrf   = pv_prov.getPVCoordinates(date, gcrf)
            self.assertEqual(date,                       actual_gcrf.getDate())
            self.assertEqual(expected_gcrf.getPosition(),  actual_gcrf.getPosition())
            self.assertEqual(expected_gcrf.getVelocity(),  actual_gcrf.getVelocity())
            self.assertEqual(expected_gcrf.getAcceleration(), actual_gcrf.getAcceleration())

            # verify eme2000
            expected_eme2000 = itrf.getTransformTo(eme2000, date).transformPVCoordinates(pv_itrf)
            actual_eme2000   = pv_prov.getPVCoordinates(date, eme2000)
            self.assertEqual(date,                          actual_eme2000.getDate())
            self.assertEqual(expected_eme2000.getPosition(),  actual_eme2000.getPosition())
            self.assertEqual(expected_eme2000.getVelocity(),  actual_eme2000.getVelocity())
            self.assertEqual(expected_eme2000.getAcceleration(), actual_eme2000.getAcceleration())


if __name__ == '__main__':
    unittest.main()
