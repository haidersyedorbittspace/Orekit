# Python version translated from Java by Claude
# Original: org.orekit.frames.ITRFVersionTest
# Note: Mockito-dependent tests are omitted (testConverterGetKinematicTransform,
#       testConverterFieldGetKinematicTransform, testConverterFieldGetStaticTransform)

import unittest

from orekit_jpype import initVM
initVM()

from orekit_jpype.pyhelpers import setup_orekit_curdir, setup_orekit_data
setup_orekit_curdir("resources")

from org.hipparchus.geometry.euclidean.threed import Rotation  # noqa: E402
from org.orekit.errors import OrekitException, OrekitMessages  # noqa: E402
from org.orekit.frames import (FramesFactory, HelmertTransformation, ITRFVersion,  # noqa: E402
                                StaticTransform, Transform)
from org.orekit.time import AbsoluteDate, TimeScalesFactory  # noqa: E402
from org.orekit.utils import IERSConventions  # noqa: E402


class ITRFVersionTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        setup_orekit_data(["resources/compressed-data"], from_pip_library=False)

    @classmethod
    def tearDownClass(cls):
        setup_orekit_curdir("resources")

    def test_years(self):
        self.assertEqual(2014, ITRFVersion.ITRF_2014.getYear())
        self.assertEqual(2008, ITRFVersion.ITRF_2008.getYear())
        self.assertEqual(2005, ITRFVersion.ITRF_2005.getYear())
        self.assertEqual(2000, ITRFVersion.ITRF_2000.getYear())
        self.assertEqual(1997, ITRFVersion.ITRF_1997.getYear())
        self.assertEqual(1996, ITRFVersion.ITRF_1996.getYear())
        self.assertEqual(1994, ITRFVersion.ITRF_1994.getYear())
        self.assertEqual(1993, ITRFVersion.ITRF_1993.getYear())
        self.assertEqual(1992, ITRFVersion.ITRF_1992.getYear())
        self.assertEqual(1991, ITRFVersion.ITRF_1991.getYear())
        self.assertEqual(1990, ITRFVersion.ITRF_1990.getYear())
        self.assertEqual(1989, ITRFVersion.ITRF_1989.getYear())
        self.assertEqual(1988, ITRFVersion.ITRF_1988.getYear())

    def test_names(self):
        self.assertEqual("ITRF-2014", ITRFVersion.ITRF_2014.getName())
        self.assertEqual("ITRF-2008", ITRFVersion.ITRF_2008.getName())
        self.assertEqual("ITRF-2005", ITRFVersion.ITRF_2005.getName())
        self.assertEqual("ITRF-2000", ITRFVersion.ITRF_2000.getName())
        self.assertEqual("ITRF-1997", ITRFVersion.ITRF_1997.getName())
        self.assertEqual("ITRF-1996", ITRFVersion.ITRF_1996.getName())
        self.assertEqual("ITRF-1994", ITRFVersion.ITRF_1994.getName())
        self.assertEqual("ITRF-1993", ITRFVersion.ITRF_1993.getName())
        self.assertEqual("ITRF-1992", ITRFVersion.ITRF_1992.getName())
        self.assertEqual("ITRF-1991", ITRFVersion.ITRF_1991.getName())
        self.assertEqual("ITRF-1990", ITRFVersion.ITRF_1990.getName())
        self.assertEqual("ITRF-1989", ITRFVersion.ITRF_1989.getName())
        self.assertEqual("ITRF-1988", ITRFVersion.ITRF_1988.getName())

    def test_build_from_year(self):
        self.assertEqual(ITRFVersion.ITRF_2014, ITRFVersion.getITRFVersion(2014))
        self.assertEqual(ITRFVersion.ITRF_2008, ITRFVersion.getITRFVersion(2008))
        self.assertEqual(ITRFVersion.ITRF_2005, ITRFVersion.getITRFVersion(2005))
        self.assertEqual(ITRFVersion.ITRF_2000, ITRFVersion.getITRFVersion(2000))
        self.assertEqual(ITRFVersion.ITRF_1997, ITRFVersion.getITRFVersion(1997))
        self.assertEqual(ITRFVersion.ITRF_1996, ITRFVersion.getITRFVersion(1996))
        self.assertEqual(ITRFVersion.ITRF_1994, ITRFVersion.getITRFVersion(1994))
        self.assertEqual(ITRFVersion.ITRF_1993, ITRFVersion.getITRFVersion(1993))
        self.assertEqual(ITRFVersion.ITRF_1992, ITRFVersion.getITRFVersion(1992))
        self.assertEqual(ITRFVersion.ITRF_1991, ITRFVersion.getITRFVersion(1991))
        self.assertEqual(ITRFVersion.ITRF_1990, ITRFVersion.getITRFVersion(1990))
        self.assertEqual(ITRFVersion.ITRF_1989, ITRFVersion.getITRFVersion(1989))
        self.assertEqual(ITRFVersion.ITRF_1988, ITRFVersion.getITRFVersion(1988))
        # 2-digit year variants
        self.assertEqual(ITRFVersion.ITRF_1997, ITRFVersion.getITRFVersion(97))
        self.assertEqual(ITRFVersion.ITRF_1996, ITRFVersion.getITRFVersion(96))
        self.assertEqual(ITRFVersion.ITRF_1994, ITRFVersion.getITRFVersion(94))
        self.assertEqual(ITRFVersion.ITRF_1993, ITRFVersion.getITRFVersion(93))
        self.assertEqual(ITRFVersion.ITRF_1992, ITRFVersion.getITRFVersion(92))
        self.assertEqual(ITRFVersion.ITRF_1991, ITRFVersion.getITRFVersion(91))
        self.assertEqual(ITRFVersion.ITRF_1990, ITRFVersion.getITRFVersion(90))
        self.assertEqual(ITRFVersion.ITRF_1989, ITRFVersion.getITRFVersion(89))
        self.assertEqual(ITRFVersion.ITRF_1988, ITRFVersion.getITRFVersion(88))

    def test_inexistant_year(self):
        try:
            ITRFVersion.getITRFVersion(1999)
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.NO_SUCH_ITRF_FRAME, e.getSpecifier())
            self.assertEqual(1999, int(e.getParts()[0]))

    def test_build_from_name(self):
        self.assertEqual(ITRFVersion.ITRF_2014, ITRFVersion.getITRFVersion("ITRF-2014"))
        self.assertEqual(ITRFVersion.ITRF_2008, ITRFVersion.getITRFVersion("ItRf-2008"))
        self.assertEqual(ITRFVersion.ITRF_2005, ITRFVersion.getITRFVersion("iTrF-2005"))
        self.assertEqual(ITRFVersion.ITRF_2000, ITRFVersion.getITRFVersion("itrf_2000"))
        self.assertEqual(ITRFVersion.ITRF_1997, ITRFVersion.getITRFVersion("itrf 1997"))
        self.assertEqual(ITRFVersion.ITRF_1996, ITRFVersion.getITRFVersion("itrf1996"))
        self.assertEqual(ITRFVersion.ITRF_1994, ITRFVersion.getITRFVersion("itrf-1994"))
        self.assertEqual(ITRFVersion.ITRF_1993, ITRFVersion.getITRFVersion("itrf-1993"))
        self.assertEqual(ITRFVersion.ITRF_1992, ITRFVersion.getITRFVersion("itrf-1992"))
        self.assertEqual(ITRFVersion.ITRF_1991, ITRFVersion.getITRFVersion("itrf-1991"))
        self.assertEqual(ITRFVersion.ITRF_1990, ITRFVersion.getITRFVersion("itrf-1990"))
        self.assertEqual(ITRFVersion.ITRF_1989, ITRFVersion.getITRFVersion("itrf-1989"))
        self.assertEqual(ITRFVersion.ITRF_1988, ITRFVersion.getITRFVersion("itrf-1988"))
        # 2-digit name variants
        self.assertEqual(ITRFVersion.ITRF_1997, ITRFVersion.getITRFVersion("ITRF97"))
        self.assertEqual(ITRFVersion.ITRF_1996, ITRFVersion.getITRFVersion("itrf-96"))
        self.assertEqual(ITRFVersion.ITRF_1994, ITRFVersion.getITRFVersion("itrf-94"))
        self.assertEqual(ITRFVersion.ITRF_1993, ITRFVersion.getITRFVersion("itrf-93"))
        self.assertEqual(ITRFVersion.ITRF_1992, ITRFVersion.getITRFVersion("itrf-92"))
        self.assertEqual(ITRFVersion.ITRF_1991, ITRFVersion.getITRFVersion("itrf-91"))
        self.assertEqual(ITRFVersion.ITRF_1990, ITRFVersion.getITRFVersion("itrf-90"))
        self.assertEqual(ITRFVersion.ITRF_1989, ITRFVersion.getITRFVersion("itrf-89"))
        self.assertEqual(ITRFVersion.ITRF_1988, ITRFVersion.getITRFVersion("itrf-88"))

    def test_inexistant_name(self):
        try:
            ITRFVersion.getITRFVersion("itrf-99")
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.NO_SUCH_ITRF_FRAME, e.getSpecifier())
            self.assertEqual("itrf-99", str(e.getParts()[0]))

    def test_malformed_name(self):
        try:
            ITRFVersion.getITRFVersion("YTRF-2014")
            self.fail("an exception should have been thrown")
        except Exception as e:
            self.assertEqual(OrekitMessages.NO_SUCH_ITRF_FRAME, e.getSpecifier())
            self.assertEqual("YTRF-2014", str(e.getParts()[0]))

    def test_all_converters(self):
        last = ITRFVersion.getLast()
        itrf_last = FramesFactory.getITRF(IERSConventions.IERS_2010, True)
        tt = TimeScalesFactory.getTT()

        for origin in ITRFVersion.values():
            for destination in ITRFVersion.values():
                converter = ITRFVersion.getConverter(origin, destination)
                self.assertEqual(origin,      converter.getOrigin())
                self.assertEqual(destination, converter.getDestination())

                if origin == last:
                    origin_frame = itrf_last
                else:
                    origin_frame = (HelmertTransformation.Predefined
                                    .selectPredefined(last.getYear(), origin.getYear())
                                    .createTransformedITRF(itrf_last, str(origin)))

                if destination == last:
                    dest_frame = itrf_last
                else:
                    dest_frame = (HelmertTransformation.Predefined
                                  .selectPredefined(last.getYear(), destination.getYear())
                                  .createTransformedITRF(itrf_last, str(destination)))

                for year in range(2000, 2007):
                    date = AbsoluteDate(year, 4, 17, 12, 0, 0.0, tt)
                    looped = Transform(date,
                                       converter.getTransform(date),
                                       dest_frame.getTransformTo(origin_frame, date))
                    s_looped = StaticTransform.compose(
                        date,
                        converter.getStaticTransform(date),
                        dest_frame.getStaticTransformTo(origin_frame, date))

                    if origin != last and destination != last:
                        self.assertAlmostEqual(0, looped.getTranslation().getNorm(),  delta=3.0e-6)
                        self.assertAlmostEqual(0, looped.getVelocity().getNorm(),     delta=9.0e-23)
                        self.assertAlmostEqual(0, looped.getRotation().getAngle(),    delta=8.0e-13)
                        self.assertAlmostEqual(0, looped.getRotationRate().getNorm(), delta=2.0e-32)
                    else:
                        self.assertAlmostEqual(0, looped.getTranslation().getNorm(),  delta=2.0e-17)
                        self.assertAlmostEqual(0, looped.getVelocity().getNorm(),     delta=4.0e-26)
                        self.assertAlmostEqual(0, looped.getRotation().getAngle(),    delta=1.0e-50)
                        self.assertAlmostEqual(0, looped.getRotationRate().getNorm(), delta=2.0e-32)

                    lt = looped.getTranslation()
                    st = s_looped.getTranslation()
                    self.assertAlmostEqual(lt.getX(), st.getX(), delta=3.0e-6)
                    self.assertAlmostEqual(lt.getY(), st.getY(), delta=3.0e-6)
                    self.assertAlmostEqual(lt.getZ(), st.getZ(), delta=3.0e-6)
                    self.assertAlmostEqual(
                        0,
                        Rotation.distance(s_looped.getRotation(), looped.getRotation()),
                        delta=8.0e-13)


if __name__ == '__main__':
    unittest.main()
