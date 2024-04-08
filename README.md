# orekit_jpype
An alternative implementation of orekit python wrapper based on jpype. The interface is largely similar to the original orekit version.

This is Work In Progress.

The main orekit python wrapper is located at:
https://gitlab.orekit.org/orekit-labs/python-wrapper/-/wikis/home

Please see the repository example notebooks and test cases for usage, as well as jpype documentation https://jpype.readthedocs.io/en/latest/index.html

## Notes

The biggest difference between JCC and Jpype is that JCC is a static wrapping, creating c++ classes that are pre-defined when building the package, while JPype is dynamic and investigating the java machine on-the-fly.

Each model has advantages and disadvantages.


### JCC Pro's
- Can (probably) implement anything that is doable in Java in Python using the special classes (subclassing, interfaces)
- Stable when a compiled version has been created
- Well tested with orekit
- Good support for JCC but mainly one person who maintains and understand the code.
  - Easier to add custom java code to the system

### JCC Con's
- Special classes for subclassing.
- Special classes for interfaces
- Casting of types for classes with multiple inheritance
- Can be tricky to get it to compile (but when it does it is stable)
- Poor docstring support
- Very hard to understand the inner working of the wrapping code
- Need to recompile to add user java code pieces

### JPype Pro's
- Support for docstrings, reasonable rendering of javadoc
- Automatic adaptors enabling things like automatic translation between python datetime and AbsoluteDate.
- Well documented
- Medium hard to understand the wrapping code
- The wrapping is separate from the orekit part, maybe less issues with compiling (using conda)
- Easy to add user java code pieces as separate jars
- Direct mapping of numpy arrays to java arrays

### JPype Cons
- No subclassing of Java classes (Abstract classes in orekit cannot be used)
- Issues with restarting the JVM
- The unknown issues we don't know.
- Seems to have a slight performance hit (~10% increase in time in some very basic tests)

# Installation

    if using mamba/conda:

    mamba install -c conda-forge jpype1



    git clone https://gitlab.orekit.org/Petrush/orekit_jpype.git
    pip install . -vv

    The pip will also install the orekitdata package from the orekitdata git respotory.


 # Development

    To generate stub files, use the stubgenj package
    https://gitlab.cern.ch/scripting-tools/stubgenj

    and command line:
    python -m stubgenj --convert-strings --classpath "orekit_jpype/jars/*.jar" org.orekit  org.hipparchus java

    To build the wheel:

    python -m build

    To upload to pypi:

    python3 -m twine upload --repository testpypi dist/*

    To install (something like):

    pip install -i https://test.pypi.org/simple/ orekit-jpype==12.0.2.dev2

# usage
See the example notebooks and the package test folder for examples.


## Usage difference from JCC based wrapper

### Casting
In the JCC version there is sometimes needed a .cast_() method to cast the object to the correct type. This is not needed in the JPype version.

### Implementation of Orekit interfaces
In the JCC version, the interfaces are implemented as special classes named PythonClassName that is then subclassed in Python. In the JPype version, the interfaces are implemented as python classes and marked with decorators, @JImplements and @JOverride, see https://jpype.readthedocs.io/en/latest/userguide.html#proxy-method-overloading

### Subclassing of Orekit abstract classes
In the JCC version of Orekit it is possible to subclass classes from the set of PythonClassName classes. This is not possible in the Jpype version of Orekit, which is limited to implementation of interfaces only.


# Packaging a project with `pyinstaller`

This repository contains hooks for `pyinstaller` so that your project relying on Orekit can be packaged into an executable. No additional arguments are needed to `pyinstaller` thanks to the hooks, as long as `orekit_jpype` is installed in your Python packages.

## Packaging the orekit data folder or library

### Using the orekitdata Python library

If you are using the [orekit data repository as a Python library](https://gitlab.orekit.org/orekit/orekit-data#notes-for-orekit-python-users), as the Orekit data files are not Python files, you have to specify the following option to `pyinstaller` to collect them into your executable:

```bash
pyinstaller --collect-data orekitdata <your main Python script>
```

This will create a folder `dist/` containing your executable.

### Locally managed orekit data folder

If the `orekit-data` folder is located in the same folder as your main Python script, you can for instance use the following syntax to load the orekit data in your Python code:

```python
from orekit_jpype.pyhelpers import setup_orekit_data
dirpath = os.path.dirname(os.path.abspath(__file__))
setup_orekit_data(filenames=os.path.join(dirpath, "orekit-data"), from_pip_library=False)
```

Then you can use the following option to package your `orekit-data` folder in your executable.

```bash
pyinstaller --add-data orekit-data/*:./orekit-data/ <your main Python script>
```

This will create a folder `dist/` containing your executable.

## For developers: testing the hook

```bash
python -m PyInstaller.utils.run_tests --include_only orekit_jpype._pyinstaller
```

This will package a minimal executable containing orekit_jpype, orekitdata and run the test case `test/OrekitDataLoadOnlyLibTest.py` to test that everything works as expected.
TODO: include this test procedure in a CI pipeline.
