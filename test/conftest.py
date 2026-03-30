import os

try:
    import jdk4py
    os.environ["JAVA_HOME"] = str(jdk4py.JAVA_HOME)
except ImportError:
    pass
