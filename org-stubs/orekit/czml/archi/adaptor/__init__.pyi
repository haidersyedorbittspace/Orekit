
import sys
if sys.version_info >= (3, 8):
    from typing import Protocol
else:
    from typing_extensions import Protocol

import org.orekit.czml.object.primary
import org.orekit.czml.object.secondary
import org.orekit.files.ccsds.ndm.adm.aem
import org.orekit.files.ccsds.ndm.odm.oem
import org.orekit.propagation
import org.orekit.time
import typing



class AemAdaptor:
    def __init__(self, aem: org.orekit.files.ccsds.ndm.adm.aem.Aem): ...
    def buildOrientation(self, boundedPropagator: org.orekit.propagation.BoundedPropagator, header: org.orekit.czml.object.primary.Header) -> org.orekit.czml.object.secondary.Orientation: ...
    def getAem(self) -> org.orekit.files.ccsds.ndm.adm.aem.Aem: ...

class OemAdaptor:
    def __init__(self, oem: org.orekit.files.ccsds.ndm.odm.oem.Oem): ...
    def buildFinalDate(self) -> org.orekit.time.AbsoluteDate: ...
    def buildPropagator(self) -> org.orekit.propagation.Propagator: ...
    def buildStartDate(self) -> org.orekit.time.AbsoluteDate: ...
    def getOem(self) -> org.orekit.files.ccsds.ndm.odm.oem.Oem: ...


class __module_protocol__(Protocol):
    # A module protocol which reflects the result of ``jp.JPackage("org.orekit.czml.archi.adaptor")``.

    AemAdaptor: typing.Type[AemAdaptor]
    OemAdaptor: typing.Type[OemAdaptor]
