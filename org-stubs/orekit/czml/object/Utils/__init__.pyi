
import sys
if sys.version_info >= (3, 8):
    from typing import Protocol
else:
    from typing_extensions import Protocol

import cesiumlanguagewriter
import java.util
import org.orekit.time
import typing



class DateUtils:
    @staticmethod
    def createTimeIntervals(list: java.util.List[cesiumlanguagewriter.JulianDate]) -> java.util.List[cesiumlanguagewriter.TimeInterval]: ...
    @staticmethod
    def secondsSinceJulianEpoch(absoluteDate: org.orekit.time.AbsoluteDate) -> float: ...
    @staticmethod
    def shitfedBy(timeInterval: cesiumlanguagewriter.TimeInterval, double: float) -> cesiumlanguagewriter.TimeInterval: ...
    @staticmethod
    def toAbsoluteDate(julianDate: cesiumlanguagewriter.JulianDate, timeScale: org.orekit.time.TimeScale) -> org.orekit.time.AbsoluteDate: ...
    @staticmethod
    def toAbsoluteDates(list: java.util.List[cesiumlanguagewriter.JulianDate], timeScale: org.orekit.time.TimeScale) -> java.util.List[org.orekit.time.AbsoluteDate]: ...
    @staticmethod
    def toJulianDate(absoluteDate: org.orekit.time.AbsoluteDate, timeScale: org.orekit.time.TimeScale) -> cesiumlanguagewriter.JulianDate: ...
    @typing.overload
    @staticmethod
    def toJulianDates(list: java.util.List[cesiumlanguagewriter.TimeInterval]) -> java.util.List[cesiumlanguagewriter.JulianDate]: ...
    @typing.overload
    @staticmethod
    def toJulianDates(list: java.util.List[org.orekit.time.AbsoluteDate], timeScale: org.orekit.time.TimeScale) -> java.util.List[cesiumlanguagewriter.JulianDate]: ...


class __module_protocol__(Protocol):
    # A module protocol which reflects the result of ``jp.JPackage("org.orekit.czml.object.Utils")``.

    DateUtils: typing.Type[DateUtils]
