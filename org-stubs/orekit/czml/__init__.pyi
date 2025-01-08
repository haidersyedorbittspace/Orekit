
import sys
if sys.version_info >= (3, 8):
    from typing import Protocol
else:
    from typing_extensions import Protocol

import org.orekit.czml.archi
import org.orekit.czml.errors
import org.orekit.czml.file
import org.orekit.czml.object
import typing


class __module_protocol__(Protocol):
    # A module protocol which reflects the result of ``jp.JPackage("org.orekit.czml")``.

    archi: org.orekit.czml.archi.__module_protocol__
    errors: org.orekit.czml.errors.__module_protocol__
    file: org.orekit.czml.file.__module_protocol__
    object: org.orekit.czml.object.__module_protocol__
