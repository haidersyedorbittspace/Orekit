
import sys
if sys.version_info >= (3, 8):
    from typing import Protocol
else:
    from typing_extensions import Protocol

import org.orekit.czml.archi.adaptor
import org.orekit.czml.archi.builder
import org.orekit.czml.archi.factory
import typing


class __module_protocol__(Protocol):
    # A module protocol which reflects the result of ``jp.JPackage("org.orekit.czml.archi")``.

    adaptor: org.orekit.czml.archi.adaptor.__module_protocol__
    builder: org.orekit.czml.archi.builder.__module_protocol__
    factory: org.orekit.czml.archi.factory.__module_protocol__
