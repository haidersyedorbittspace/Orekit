
import sys
if sys.version_info >= (3, 8):
    from typing import Protocol
else:
    from typing_extensions import Protocol

import java.io
import java.lang
import java.util
import jpype.protocol
import org.hipparchus.exception
import org.hipparchus.geometry.euclidean.threed
import org.orekit.bodies
import org.orekit.rugged.api
import org.orekit.rugged.linesensor
import org.orekit.rugged.raster
import org.orekit.rugged.utils
import org.orekit.time
import typing



class DumpReplayer:
    """
    public class DumpReplayer extends :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Object?is`
    
        Replayer for Rugged debug dumps.
    
        Also see:
            :class:`~org.orekit.rugged.errors.DumpManager`, :code:`Dump`
    """
    def __init__(self): ...
    def createRugged(self) -> org.orekit.rugged.api.Rugged:
        """
            Create a Rugged instance from parsed data.
        
            Returns:
                rugged instance
        
        
        """
        ...
    def execute(self, rugged: org.orekit.rugged.api.Rugged) -> typing.MutableSequence['DumpReplayer.Result']:
        """
            Execute all dumped calls.
        
            The dumped calls correspond to computation methods like direct or inverse location.
        
            Parameters:
                rugged (:class:`~org.orekit.rugged.api.Rugged`): Rugged instance on which calls will be performed
        
            Returns:
                results of all dumped calls
        
        
        """
        ...
    def parse(self, file: typing.Union[java.io.File, jpype.protocol.SupportsPath]) -> None:
        """
            Parse a dump file.
        
            Parameters:
                file (:class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.io.File?is`): dump file to parse
        
        
        """
        ...
    class Result:
        def getExpected(self) -> typing.Any: ...
        def getReplayed(self) -> typing.Any: ...

class RuggedException(java.lang.RuntimeException, org.hipparchus.exception.LocalizedException):
    """
    public class RuggedException extends :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.RuntimeException?is` implements org.hipparchus.exception.LocalizedException
    
        This class is the base class for all specific exceptions thrown by the rugged library classes.
    
        This class is heavily based on :code:`OrekitException`, which is distributed under the terms of the Apache License V2.
    
        Also see:
            :meth:`~serialized`
    """
    @typing.overload
    def __init__(self, throwable: java.lang.Throwable, localizable: org.hipparchus.exception.Localizable, *object: typing.Any): ...
    @typing.overload
    def __init__(self, localizable: org.hipparchus.exception.Localizable, *object: typing.Any): ...
    def getLocalizedMessage(self) -> str:
        """
        
            Overrides:
                :meth:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable.html?is` in
                class :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable?is`
        
        
        """
        ...
    @typing.overload
    def getMessage(self) -> str:
        """
        
            Overrides:
                :meth:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable.html?is` in
                class :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable?is`
        
        
        """
        ...
    @typing.overload
    def getMessage(self, locale: java.util.Locale) -> str:
        """
        
            Specified by:
                :code:`getMessage` in interface :code:`org.hipparchus.exception.LocalizedException`
        
        """
        ...
    def getParts(self) -> typing.MutableSequence[typing.Any]:
        """
            Get the variable parts of the error message.
        
            Specified by:
                :code:`getParts` in interface :code:`org.hipparchus.exception.LocalizedException`
        
            Returns:
                a copy of the variable parts of the error message
        
        
        """
        ...
    def getSpecifier(self) -> org.hipparchus.exception.Localizable:
        """
            Get the localizable specifier of the error message.
        
            Specified by:
                :code:`getSpecifier` in interface :code:`org.hipparchus.exception.LocalizedException`
        
            Returns:
                localizable specifier of the error message
        
        
        """
        ...

class RuggedExceptionWrapper(java.lang.RuntimeException):
    """
    :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Deprecated?is` public class RuggedExceptionWrapper extends :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.RuntimeException?is`
    
        Deprecated.
        as of 2.1, this class is not used anymore, as :class:`~org.orekit.rugged.errors.RuggedException` is now an unchecked
        exception
        This class allows to wrap :class:`~org.orekit.rugged.errors.RuggedException` instances in :code:`RuntimeException`.
    
        Wrapping :class:`~org.orekit.rugged.errors.RuggedException` instances is useful when a low level method throws one such
        exception and this method must be called from another one which does not allow this exception. Typical examples are
        propagation methods that are used inside Hipparchus optimizers, integrators or solvers.
    
        This class is heavily based on :code:`OrekitException`, which is distributed under the terms of the Apache License V2.
    
        Also see:
            :meth:`~serialized`
    """
    def __init__(self, ruggedException: RuggedException): ...
    def getException(self) -> RuggedException:
        """
            Deprecated.
            Get the wrapped exception.
        
            Returns:
                wrapped exception
        
        
        """
        ...

class RuggedInternalError(java.lang.RuntimeException, org.hipparchus.exception.LocalizedException):
    """
    public class RuggedInternalError extends :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.RuntimeException?is` implements org.hipparchus.exception.LocalizedException
    
        Extension of :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Runtime?is` with
        localized message for internal errors only.
    
        Since:
            2.1
    
        Also see:
            :meth:`~serialized`
    """
    def __init__(self, throwable: java.lang.Throwable): ...
    def getLocalizedMessage(self) -> str:
        """
        
            Overrides:
                :meth:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable.html?is` in
                class :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable?is`
        
        
        """
        ...
    @typing.overload
    def getMessage(self) -> str:
        """
        
            Overrides:
                :meth:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable.html?is` in
                class :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Throwable?is`
        
        
        """
        ...
    @typing.overload
    def getMessage(self, locale: java.util.Locale) -> str:
        """
        
            Specified by:
                :code:`getMessage` in interface :code:`org.hipparchus.exception.LocalizedException`
        
        """
        ...
    def getParts(self) -> typing.MutableSequence[typing.Any]:
        """
        
            Specified by:
                :code:`getParts` in interface :code:`org.hipparchus.exception.LocalizedException`
        
        
        """
        ...
    def getSpecifier(self) -> org.hipparchus.exception.Localizable:
        """
        
            Specified by:
                :code:`getSpecifier` in interface :code:`org.hipparchus.exception.LocalizedException`
        
        
        """
        ...

class RuggedMessages(java.lang.Enum['RuggedMessages'], org.hipparchus.exception.Localizable):
    """
    public enum RuggedMessages extends :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.Enum?is`<:class:`~org.orekit.rugged.errors.RuggedMessages`> implements org.hipparchus.exception.Localizable
    
        Enumeration for localized messages formats.
    
        The constants in this enumeration represent the available formats as localized strings. These formats are intended to be
        localized using simple properties files, using the constant name as the key and the property value as the message
        format. The source English format is provided in the constants themselves to serve both as a reminder for developers to
        understand the parameters needed by each format, as a basis for translators to create localized properties files, and as
        a default format if some translation is missing.
    
        This class is heavily based on :code:`OrekitMessages`, which is distributed under the terms of the Apache License V2.
    """
    INTERNAL_ERROR: typing.ClassVar['RuggedMessages'] = ...
    OUT_OF_TILE_INDICES: typing.ClassVar['RuggedMessages'] = ...
    OUT_OF_TILE_ANGLES: typing.ClassVar['RuggedMessages'] = ...
    NO_DEM_DATA: typing.ClassVar['RuggedMessages'] = ...
    TILE_WITHOUT_REQUIRED_NEIGHBORS_SELECTED: typing.ClassVar['RuggedMessages'] = ...
    OUT_OF_TIME_RANGE: typing.ClassVar['RuggedMessages'] = ...
    UNINITIALIZED_CONTEXT: typing.ClassVar['RuggedMessages'] = ...
    EMPTY_TILE: typing.ClassVar['RuggedMessages'] = ...
    UNKNOWN_SENSOR: typing.ClassVar['RuggedMessages'] = ...
    LINE_OF_SIGHT_DOES_NOT_REACH_GROUND: typing.ClassVar['RuggedMessages'] = ...
    LINE_OF_SIGHT_NEVER_CROSSES_LATITUDE: typing.ClassVar['RuggedMessages'] = ...
    LINE_OF_SIGHT_NEVER_CROSSES_LONGITUDE: typing.ClassVar['RuggedMessages'] = ...
    LINE_OF_SIGHT_NEVER_CROSSES_ALTITUDE: typing.ClassVar['RuggedMessages'] = ...
    DEM_ENTRY_POINT_IS_BEHIND_SPACECRAFT: typing.ClassVar['RuggedMessages'] = ...
    FRAMES_MISMATCH_WITH_INTERPOLATOR_DUMP: typing.ClassVar['RuggedMessages'] = ...
    NOT_INTERPOLATOR_DUMP_DATA: typing.ClassVar['RuggedMessages'] = ...
    DEBUG_DUMP_ALREADY_ACTIVE: typing.ClassVar['RuggedMessages'] = ...
    DEBUG_DUMP_ACTIVATION_ERROR: typing.ClassVar['RuggedMessages'] = ...
    DEBUG_DUMP_NOT_ACTIVE: typing.ClassVar['RuggedMessages'] = ...
    CANNOT_PARSE_LINE: typing.ClassVar['RuggedMessages'] = ...
    LIGHT_TIME_CORRECTION_REDEFINED: typing.ClassVar['RuggedMessages'] = ...
    ABERRATION_OF_LIGHT_CORRECTION_REDEFINED: typing.ClassVar['RuggedMessages'] = ...
    ATMOSPHERIC_REFRACTION_REDEFINED: typing.ClassVar['RuggedMessages'] = ...
    TILE_ALREADY_DEFINED: typing.ClassVar['RuggedMessages'] = ...
    UNKNOWN_TILE: typing.ClassVar['RuggedMessages'] = ...
    NO_PARAMETERS_SELECTED: typing.ClassVar['RuggedMessages'] = ...
    NO_REFERENCE_MAPPINGS: typing.ClassVar['RuggedMessages'] = ...
    DUPLICATED_PARAMETER_NAME: typing.ClassVar['RuggedMessages'] = ...
    INVALID_RUGGED_NAME: typing.ClassVar['RuggedMessages'] = ...
    UNSUPPORTED_REFINING_CONTEXT: typing.ClassVar['RuggedMessages'] = ...
    NO_LAYER_DATA: typing.ClassVar['RuggedMessages'] = ...
    INVALID_STEP: typing.ClassVar['RuggedMessages'] = ...
    INVALID_RANGE_FOR_LINES: typing.ClassVar['RuggedMessages'] = ...
    SENSOR_PIXEL_NOT_FOUND_IN_RANGE_LINES: typing.ClassVar['RuggedMessages'] = ...
    SENSOR_PIXEL_NOT_FOUND_IN_PIXELS_LINE: typing.ClassVar['RuggedMessages'] = ...
    def getLocalizedString(self, locale: java.util.Locale) -> str:
        """
        
            Specified by:
                :code:`getLocalizedString` in interface :code:`org.hipparchus.exception.Localizable`
        
        
        """
        ...
    def getSourceString(self) -> str:
        """
        
            Specified by:
                :code:`getSourceString` in interface :code:`org.hipparchus.exception.Localizable`
        
        
        """
        ...
    _valueOf_0__T = typing.TypeVar('_valueOf_0__T', bound=java.lang.Enum)  # <T>
    @typing.overload
    @staticmethod
    def valueOf(class_: typing.Type[_valueOf_0__T], string: str) -> _valueOf_0__T: ...
    @typing.overload
    @staticmethod
    def valueOf(string: str) -> 'RuggedMessages':
        """
            Returns the enum constant of this type with the specified name. The string must match *exactly* an identifier used to
            declare an enum constant in this type. (Extraneous whitespace characters are not permitted.)
        
            Parameters:
                name (:class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.String?is`): the name of the enum constant to be returned.
        
            Returns:
                the enum constant with the specified name
        
            Raises:
                :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.IllegalArgumentException?is`: if this enum type has no constant with the specified name
                :class:`~org.orekit.rugged.errors.https:.docs.oracle.com.javase.8.docs.api.java.lang.NullPointerException?is`: if the argument is null
        
        
        """
        ...
    @staticmethod
    def values() -> typing.MutableSequence['RuggedMessages']:
        """
            Returns an array containing the constants of this enum type, in the order they are declared. This method may be used to
            iterate over the constants as follows:
        
            .. code-block: java
            
            for (RuggedMessages c : RuggedMessages.values())
                System.out.println(c);
            
        
            Returns:
                an array containing the constants of this enum type, in the order they are declared
        
        
        """
        ...
    class UTF8Control(java.util.ResourceBundle.Control):
        def __init__(self): ...
        def newBundle(self, string: str, locale: java.util.Locale, string2: str, classLoader: java.lang.ClassLoader, boolean: bool) -> java.util.ResourceBundle: ...


class __module_protocol__(Protocol):
    # A module protocol which reflects the result of ``jp.JPackage("org.orekit.rugged.errors")``.

    DumpReplayer: typing.Type[DumpReplayer]
    RuggedException: typing.Type[RuggedException]
    RuggedExceptionWrapper: typing.Type[RuggedExceptionWrapper]
    RuggedInternalError: typing.Type[RuggedInternalError]
    RuggedMessages: typing.Type[RuggedMessages]
