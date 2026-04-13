"""Python translation of org.orekit.gnss.DOPComputerTest by Codex."""

import math
import unittest

from orekit_jpype import initVM
initVM()

from jpype import JArray, JDouble  # noqa: E402
from orekit_jpype.pyhelpers import setup_orekit_curdir  # noqa: E402

from org.hipparchus.util import FastMath  # noqa: E402
from java.util import ArrayList  # noqa: E402
from org.orekit.bodies import GeodeticPoint, OneAxisEllipsoid  # noqa: E402
from org.orekit.errors import OrekitException  # noqa: E402
from org.orekit.frames import FramesFactory  # noqa: E402
from org.orekit.gnss import DOPComputer, YUMAParser  # noqa: E402
from org.orekit.propagation.analytical.gnss import GNSSPropagatorBuilder  # noqa: E402
from org.orekit.propagation.analytical.tle import TLE, TLEPropagator  # noqa: E402
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import Constants, ElevationMask, IERSConventions  # noqa: E402


class DOPComputerTest(unittest.TestCase):

    def setUp(self):
        setup_orekit_curdir("resources/gnss")
        self.earth = OneAxisEllipsoid(
            Constants.WGS84_EARTH_EQUATORIAL_RADIUS,
            Constants.WGS84_EARTH_FLATTENING,
            FramesFactory.getITRF(IERSConventions.IERS_2010, True),
        )
        self.location = GeodeticPoint(FastMath.toRadians(43.6), FastMath.toRadians(1.45), 0.0)
        self.utc = TimeScalesFactory.getUTC()

    def tearDown(self):
        self.earth = None
        self.location = None
        self.utc = None

    def test_basic_compute(self):
        computer = DOPComputer.create(self.earth, self.location)
        self.assertAlmostEqual(DOPComputer.DOP_MIN_ELEVATION, computer.getMinElevation(), delta=0.0)
        self.assertIsNone(computer.getElevationMask())

        date = AbsoluteDate(2016, 3, 31, 2, 0, 0.0, self.utc)
        dop = computer.compute(date, self._get_gps_propagators())

        self.assertEqual(11, dop.getGnssNb())
        self.assertEqual(self.location, dop.getLocation())
        self.assertEqual(date, dop.getDate())
        self.assertAlmostEqual(1.53, dop.getGdop(), delta=0.01)
        self.assertAlmostEqual(0.71, dop.getTdop(), delta=0.01)
        self.assertAlmostEqual(1.35, dop.getPdop(), delta=0.01)
        self.assertAlmostEqual(0.84, dop.getHdop(), delta=0.01)
        self.assertAlmostEqual(1.06, dop.getVdop(), delta=0.01)

    def test_compute_with_min_elevation(self):
        computer = DOPComputer.create(self.earth, self.location).withMinElevation(FastMath.toRadians(10.0))
        self.assertAlmostEqual(FastMath.toRadians(10.0), computer.getMinElevation(), delta=0.0)
        self.assertIsNone(computer.getElevationMask())

        date = AbsoluteDate(2016, 3, 31, 13, 0, 0.0, self.utc)
        dop = computer.compute(date, self._get_gps_propagators())

        self.assertEqual(10, dop.getGnssNb())
        self.assertEqual(self.location, dop.getLocation())
        self.assertEqual(date, dop.getDate())
        self.assertAlmostEqual(1.94, dop.getGdop(), delta=0.01)
        self.assertAlmostEqual(0.89, dop.getTdop(), delta=0.01)
        self.assertAlmostEqual(1.72, dop.getPdop(), delta=0.01)
        self.assertAlmostEqual(0.82, dop.getHdop(), delta=0.01)
        self.assertAlmostEqual(1.51, dop.getVdop(), delta=0.01)

    def test_compute_with_elevation_mask(self):
        computer = DOPComputer.create(self.earth, self.location).withElevationMask(self._get_mask())
        self.assertAlmostEqual(DOPComputer.DOP_MIN_ELEVATION, computer.getMinElevation(), delta=0.0)
        self.assertIsNotNone(computer.getElevationMask())

        date = AbsoluteDate(2016, 3, 31, 7, 0, 0.0, self.utc)
        dop = computer.compute(date, self._get_gps_propagators())

        self.assertEqual(6, dop.getGnssNb())
        self.assertEqual(self.location, dop.getLocation())
        self.assertEqual(date, dop.getDate())
        self.assertAlmostEqual(3.26, dop.getGdop(), delta=0.01)
        self.assertAlmostEqual(1.79, dop.getTdop(), delta=0.01)
        self.assertAlmostEqual(2.72, dop.getPdop(), delta=0.01)
        self.assertAlmostEqual(1.29, dop.getHdop(), delta=0.01)
        self.assertAlmostEqual(2.40, dop.getVdop(), delta=0.01)

    def test_no_dop_computed(self):
        computer = DOPComputer.create(self.earth, self.location).withElevationMask(self._get_mask())
        date = AbsoluteDate(2016, 3, 31, 10, 0, 0.0, self.utc)
        dop = computer.compute(date, self._get_gps_propagators())

        self.assertEqual(3, dop.getGnssNb())
        self.assertEqual(self.location, dop.getLocation())
        self.assertEqual(date, dop.getDate())
        self.assertTrue(math.isnan(dop.getGdop()))
        self.assertTrue(math.isnan(dop.getHdop()))
        self.assertTrue(math.isnan(dop.getPdop()))
        self.assertTrue(math.isnan(dop.getTdop()))
        self.assertTrue(math.isnan(dop.getVdop()))

    def test_compute_from_tle(self):
        computer = DOPComputer.create(self.earth, self.location)
        date = AbsoluteDate(2016, 3, 27, 12, 0, 0.0, self.utc)
        dop = computer.compute(date, self._get_tle_propagators())

        self.assertEqual(11, dop.getGnssNb())
        self.assertEqual(self.location, dop.getLocation())
        self.assertEqual(date, dop.getDate())
        self.assertAlmostEqual(1.40, dop.getGdop(), delta=0.01)
        self.assertAlmostEqual(0.81, dop.getHdop(), delta=0.01)
        self.assertAlmostEqual(1.28, dop.getPdop(), delta=0.01)
        self.assertAlmostEqual(0.56, dop.getTdop(), delta=0.01)
        self.assertAlmostEqual(1.00, dop.getVdop(), delta=0.01)

    def test_not_enough_sv(self):
        with self.assertRaises(OrekitException):
            gps = ArrayList()
            gps.add(TLEPropagator.selectExtrapolator(TLE("1 24876U 97035A   16084.84459975 -.00000010  00000-0  00000-0 0  9993",
                                                        "2 24876  55.6874 244.8168 0043829 115.0986 245.3138  2.00562757137015")))
            gps.add(TLEPropagator.selectExtrapolator(TLE("1 25933U 99055A   16085.52437157 -.00000002  00000-0  00000+0 0  9996",
                                                        "2 25933  51.3408  97.3364 0160004  86.4308 330.0871  2.00564826120645")))
            gps.add(TLEPropagator.selectExtrapolator(TLE("1 26360U 00025A   16085.38640501  .00000003  00000-0  00000+0 0  9993",
                                                        "2 26360  53.0703 173.6078 0045232  76.6879 342.6592  2.00558759116334")))
            computer = DOPComputer.create(self.earth, self.location)
            date = AbsoluteDate(2016, 3, 27, 12, 0, 0.0, self.utc)
            computer.compute(date, gps)

    def _get_gps_propagators(self):
        reader = YUMAParser(None)
        reader.loadData()
        propagators = ArrayList()
        for almanac in reader.getAlmanacs():
            propagators.add(GNSSPropagatorBuilder(almanac).build())
        return propagators

    def _get_tle_propagators(self):
        tle_lines = [
            ("1 37753U 11036A   16059.51505483 -.00000016  00000-0  00000+0 0  9995", "2 37753  55.2230 119.7200 0049958  23.9363 306.3749  2.00566105 33828"),
            ("1 28474U 04045A   16059.68518942 -.00000018 +00000-0 +00000-0 0  9992", "2 28474 054.0048 117.2153 0156693 236.8152 092.4773 02.00556694082981"),
            ("1 40294U 14068A   16059.64183862 +.00000012 +00000-0 +00000-0 0  9990", "2 40294 054.9632 179.3690 0003634 223.4011 136.5596 02.00553679009768"),
            ("1 34661U 09014A   16059.51658765 -.00000072  00000-0  00000+0 0  9997", "2 34661  56.3471   0.6400 0080177  48.0430 129.2467  2.00572451 50844"),
            ("1 35752U 09043A   16059.39819238  .00000011  00000-0  00000+0 0  9993", "2 35752  54.2243 178.7652 0044753  24.8598  29.4422  2.00555538 47893"),
            ("1 39741U 14026A   16059.18044747 -.00000016  00000-0  00000+0 0  9990", "2 39741  55.2140 119.2493 0005660 259.2190 100.7882  2.00566982 13061"),
            ("1 32711U 08012A   16059.36304856 -.00000033 +00000-0 +00000-0 0  9998", "2 32711 055.4269 300.7399 0091867 207.6311 151.9340 02.00564257058321"),
            ("1 40730U 15033A   16059.44106931 -.00000026 +00000-0 +00000-0 0  9994", "2 40730 055.1388 059.0069 0020452 282.1769 077.6168 02.00566073004562"),
            ("1 40105U 14045A   16059.27451329  .00000045  00000-0  00000+0 0  9996", "2 40105  54.7529 238.9873 0004485 121.4766 238.5557  2.00568637 11512"),
            ("1 41019U 15062A   16059.49433942  .00000013  00000-0  00000+0 0  9991", "2 41019  54.9785 179.1399 0012328 204.9013 155.0292  2.00561967  2382"),
            ("1 25933U 99055A   16059.51073770 -.00000024  00000-0  00000+0 0  9997", "2 25933  51.3239  98.4815 0159812  86.1576 266.7718  2.00565163120122"),
            ("1 29601U 06052A   16059.62966898 -.00000070 +00000-0 +00000-0 0  9994", "2 29601 056.7445 002.2755 0057667 037.0706 323.3313 02.00552237067968"),
            ("1 24876U 97035A   16059.41696335  .00000046  00000-0  00000+0 0  9998", "2 24876  55.6966 245.8203 0044339 114.8899 245.5712  2.00562657136305"),
            ("1 26605U 00071A   16059.56211888  .00000047  00000-0  00000+0 0  9997", "2 26605  55.2663 243.7251 0085518 248.7231  95.5323  2.00557009112094"),
            ("1 32260U 07047A   16059.45678257 +.00000044 +00000-0 +00000-0 0  9994", "2 32260 053.3641 236.0940 0079746 026.4105 333.9774 02.00547771061402"),
            ("1 27663U 03005A   16059.14440417 -.00000071  00000-0  00000+0 0  9996", "2 27663  56.7743   3.3691 0085346  17.6322 214.4333  2.00559487 95843"),
            ("1 28874U 05038A   16059.21070933 -.00000024  00000-0  00000+0 0  9997", "2 28874  55.8916  61.9596 0112077 248.9647 205.7384  2.00567116 76379"),
            ("1 26690U 01004A   16059.51332910  .00000008  00000-0  00000+0 0  9990", "2 26690  52.9999 177.6630 0169501 250.8579 153.6293  2.00563995110499"),
            ("1 28190U 04009A   16058.12363503 -.00000030  00000-0  00000+0 0  9999", "2 28190  55.7230  64.8110 0105865  40.0254 321.4519  2.00572212 87500"),
            ("1 26360U 00025A   16059.44770263  .00000005  00000-0  00000+0 0  9992", "2 26360  53.0712 174.6895 0046205  76.0615 334.4302  2.00559931115818"),
            ("1 27704U 03010A   16059.50719524 -.00000019  00000-0  00000+0 0  9998", "2 27704  53.6134 117.9454 0234081 255.6874 199.2128  2.00564673 94659"),
            ("1 28129U 03058A   16059.06680941  .00000008  00000-0  00000+0 0  9990", "2 28129  52.8771 177.7253 0079127 245.1376 114.0279  2.00398763 89357"),
            ("1 28361U 04023A   16059.54310021  .00000046  00000-0  00000+0 0  9995", "2 28361  54.2347 239.3240 0106509 211.5355  11.7648  2.00557932 85613"),
            ("1 38833U 12053A   16059.04618549 -.00000032  00000-0  00000+0 0  9999", "2 38833  54.4591 298.1383 0042253  18.7074 341.5041  2.00568407 24895"),
            ("1 36585U 10022A   16059.29300735 -.00000074  00000-0  00000+0 0  9993", "2 36585  56.0738 359.4320 0050768  38.3425  49.1794  2.00578535 42134"),
            ("1 40534U 15013A   16059.28299301 -.00000076  00000-0  00000+0 0  9994", "2 40534  55.0430 359.0082 0009349 342.4081  17.5685  2.00558853  6801"),
            ("1 39166U 13023A   16059.40401153 -.00000025  00000-0  00000+0 0  9990", "2 39166  55.6020  59.1224 0032420   7.7969 352.2759  2.00568484 20414"),
            ("1 26407U 00040A   16059.80383354 -.00000069 +00000-0 +00000-0 0  9994", "2 26407 056.6988 003.6328 0201499 267.0948 317.6209 02.00569902114508"),
            ("1 32384U 07062A   16059.44770263 -.00000021  00000-0  00000+0 0  9992", "2 32384  55.9456  62.5022 0011922 319.9531 172.6730  2.00571577 60128"),
            ("1 39533U 14008A   16059.40267873 -.00000038 +00000-0 +00000-0 0  9996", "2 39533 054.6126 303.3404 0017140 179.4267 180.6311 02.00568364014251"),
            ("1 29486U 06042A   16059.50651990 -.00000032  00000-0  00000+0 0  9992", "2 29486  55.7041 301.2472 0084115 334.2804 254.9897  2.00560606 69098"),
            ("1 41328U 16007A   16059.56873502  .00000049  00000-0  00000+0 0  9991", "2 41328  55.0137 239.0304 0002157 298.9074  61.0768  1.99172830   453"),
        ]
        propagators = ArrayList()
        for l1, l2 in tle_lines:
            propagators.add(TLEPropagator.selectExtrapolator(TLE(l1, l2)))
        return propagators

    def _get_mask(self):
        mask = [
            [FastMath.toRadians(0.0), FastMath.toRadians(5.00)],
            [FastMath.toRadians(45.0), FastMath.toRadians(50.00)],
            [FastMath.toRadians(90.0), FastMath.toRadians(5.00)],
            [FastMath.toRadians(135.0), FastMath.toRadians(50.00)],
            [FastMath.toRadians(180.0), FastMath.toRadians(5.00)],
            [FastMath.toRadians(225.0), FastMath.toRadians(50.00)],
            [FastMath.toRadians(270.0), FastMath.toRadians(5.00)],
            [FastMath.toRadians(315.0), FastMath.toRadians(50.00)],
        ]
        return ElevationMask(JArray(JDouble, 2)(mask))


if __name__ == '__main__':
    unittest.main()
