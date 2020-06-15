import _jpype, jpype
import jpype.imports

from jpype.types import *
from jpype._jcustomizer import JImplementationFor, JConversion

import datetime, math
import os
dirpath = os.path.dirname(os.path.abspath(__file__))


def initVM():
    jpype.addClassPath(os.path.join(dirpath, 'jars','*'))

    # Launch the JVM
    if not jpype.isJVMStarted():
        jpype.startJVM(convertStrings=False)
    else:
        print("JVM already started, resuming on started JVM")

    # Perform modifications for orekit
    import orekit_jpype.orekit_converters




