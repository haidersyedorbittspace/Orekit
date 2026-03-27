# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A JPype-based Python wrapper for [Orekit](https://www.orekit.org/), a Java space flight dynamics library. It bridges Python and Java via JPype — Java classes are loaded from bundled JARs at runtime and accessed directly from Python.

## Commands

**Package manager:** always use `uv`. Never use pip directly or activate venvs manually.

```bash
# Install all dependencies (including dev/test)
uv sync --all-extras

# Run all tests
cd test && uv run python -m pytest .

# Run a single test file
cd test && uv run python -m pytest OrekitStepHandlerTest.py -v

# Run with coverage
cd test && uv run python -m pytest --cov --cov-report term

# Lint
uv run flake8 --max-line-length=127 orekit_jpype

# Build wheel
uv run python -m build

# Examples environment (heavier deps: plotly, scipy, etc.)
uv sync --package orekit-jpype-example
uv run --package orekit-jpype-example jupyter lab
```

Tests **must be run from the `test/` directory** — test files reference `resources/` as a relative path.

## Architecture

```
orekit_jpype/           # main package
  __init__.py           # exports initVM, JArray, JDouble
  orekit_jpype.py       # initVM() — starts JVM, adds JAR classpath
  orekit_converters.py  # JPype customizers: auto-converts AbsoluteDate↔datetime,
                        # adds .to_numpy() to Java double arrays, __repr__ for objects
  pyhelpers.py          # setup_orekit_data(), download_orekit_data_curdir(),
                        # absolutedate_to_datetime(), datetime_to_absolutedate(), etc.
  jars/                 # bundled Orekit + Hipparchus JAR files
  java-stubs/           # stub-only packages for IDE type hints (PEP 561)
  org-stubs/
  jpype-stubs/
  _pyinstaller/         # PyInstaller hooks for packaging

test/                   # completed Python test translations (all must pass)
  resources/            # orekit data files used by tests
test-in-development/    # in-progress translations (may not all pass)
tests-in-development/
  java-original-tests/  # original Java test source (reference only, do not modify)
  GroundPointingTest.py # in-progress translation
examples/               # Jupyter notebooks + separate uv workspace member
  pyproject.toml        # heavier deps (plotly, scipy, matplotlib, etc.)
```

## JPype / Orekit-specific patterns

### Mandatory import order in every test and script

```python
# 1. Pure Python stdlib and jpype itself — before JVM
import math, unittest
import jpype
from jpype import JImplements, JOverride

# 2. Start the JVM — must happen before any Java class is imported
from orekit_jpype import initVM
initVM()

# 3. Load orekit data — must happen after JVM start
from orekit_jpype.pyhelpers import setup_orekit_data
setup_orekit_data()
# or in tests: setup_orekit_curdir("resources")

# 4. ALL orekit/hipparchus imports come here — JPype resolves Java classes
#    from JARs at runtime; importing before initVM() will fail
from org.orekit.time import AbsoluteDate
from org.hipparchus.geometry.euclidean.threed import Vector3D
```

Violating this order causes `ImportError` — JPype cannot resolve Java classes before the JVM is running.

### Implementing Java interfaces

Use `@JImplements` / `@JOverride` instead of the JCC-era `PythonClassName` subclassing pattern:

```python
@JImplements('org.orekit.propagation.sampling.OrekitFixedStepHandler')
class MyHandler:
    @JOverride
    def handleStep(self, state):
        ...
```

### Other differences from JCC wrapper

- No `.cast_()` calls needed — JPype resolves types automatically
- Cannot subclass abstract Java classes (only implement interfaces)
- JVM cannot be restarted once shut down
- Java imports after `initVM()` will trigger flake8 E402; suppress with `# noqa: E402`

## Test translation

Python test coverage of the Java originals is tracked in `COVERAGE.md`. Currently ~8% (86/1018).

**Workflow:** pick a Java test from `tests-in-development/java-original-tests/java/org/orekit/`, translate to Python in `test-in-development/`, move to `test/` once passing, update `COVERAGE.md`.

**Java → Python test mapping:**

- `@BeforeEach` + `Utils.setDataRoot("some-dir")` → `setUp(self)` method calling `setup_orekit_curdir("resources/some-dir")`. **Do NOT use a module-level call** — it only runs once at collection time and gets cleared by subsequent tests. Each test class must have a `setUp()` that re-establishes its data providers.
- `@Test` → `def test*(self)` in a `unittest.TestCase` subclass
- `Assertions.assertEquals(a, b, delta)` → `self.assertAlmostEqual(a, b, delta=delta)`
- `Assertions.assertTrue` / `assertFalse` → `self.assertTrue` / `self.assertFalse`
- `Assertions.assertSame(a, b)` → `self.assertEqual(a, b)` — JPype wraps Java objects in new Python objects each time, so `assertIs` (Python identity) will fail even for the same underlying Java object; `==` works because JPype overloads `__eq__`
- `@ParameterizedTest @ValueSource(ints = {1,2,3})` → loop with `self.subTest(i=i)` or separate test methods
- Mockito mocks of Java interfaces → `@JImplements` / `@JOverride`; Mockito mocks of concrete Java classes (e.g. `SpacecraftState`) are not feasible — skip or restructure those tests

**Java interface default methods in `@JImplements`:**

JPype cannot invoke default methods on proxies via `invokespecial`; you must explicitly override every default method you want to call. This is a known JPype limitation planned to be fixed in a future release — see [JPype issue tracker](https://github.com/jpype-project/jpype/issues). Until then:

- If a default method is a lifecycle hook you need to *implement* (e.g. `init`, `finish`), add a `@JOverride` that provides the desired body (usually a no-op or return-self pattern).
- If a default method provides *logic you want to call from Python* (e.g. `compareTo` on a `@JImplements` proxy), this is not possible through the proxy. Either skip the test (`@unittest.skip`) or restructure the test to call the method via a real Java object instead.

Known required overrides:

```python
# EventHandler (org.orekit.propagation.events.handlers)
@JOverride
def init(self, s0, t, detector): pass

@JOverride
def finish(self, final_state, detector): pass   # finish(SpacecraftState, EventDetector)

@JOverride
def resetState(self, detector, old_state): return old_state

# AdditionalDerivativesProvider (org.orekit.propagation.integration)
@JOverride
def init(self, s0, t): pass   # init(SpacecraftState, AbsoluteDate)
```

**Java double arrays in Python:**

```python
from jpype import JArray, JDouble
arr = JArray(JDouble)([0.0, 1.0, 2.0])   # pass to Java methods expecting double[]
```

**Package-private Java classes:**

Classes that are not `public` (e.g. `org.orekit.frames.MODProvider`) cannot be imported via JPype. Check class visibility with `instance.getClass().getName()` instead:

```python
self.assertIn('MODProvider', provider.getClass().getName())
```

**Data root per test — critical rule:**

Java's `Utils.setDataRoot()` always calls `DM.clearProviders()` first. Python's `setup_orekit_curdir` does the same. Every test class **must** have a `setUp()` that calls `setup_orekit_curdir` matching the Java `@BeforeEach` data root — otherwise providers accumulate across tests, causing EOP gaps or missing-file errors in later tests.

The `test/resources/` subdirectories mirror the Java test data roots:

| Java `setDataRoot(...)`  | Python equivalent                                                                                    |
| ------------------------ | ---------------------------------------------------------------------------------------------------- |
| `"regular-data"`         | `setup_orekit_curdir("resources/regular-data")`                                                      |
| `"gnss"`                 | `setup_orekit_curdir("resources/gnss")`                                                              |
| `"cr3bp:regular-data"`   | `setup_orekit_data(filenames=["resources/cr3bp", "resources/regular-data"], from_pip_library=False)` |
| `"eop-prediction"`       | `setup_orekit_curdir("resources/eop-prediction")`                                                    |

For colon-separated roots (multiple directories), `setup_orekit_curdir` does **not** split on colons — use `setup_orekit_data(filenames=[...], from_pip_library=False)` with a list instead.

**EOP gap in `resources/` root:**

`test/resources/` contains `eop-xml/eopc04_20.2022-now.xml` (starts 2022-01-01) and `eop-xml/finals2000A.daily.xml` (ends 2020-06-07), creating a 2020-2022 EOP gap. Tests that call `setup_orekit_curdir("resources")` will fail with `missing Earth Orientation Parameters` for dates in that range. Always use the specific subdirectory matching the Java data root instead of `"resources"` directly.

**EOP / numerical tolerances in tests:**

The `test/resources/` data may differ slightly from the data used when the Java tests were authored (different file versions, different data extent). When a test asserts a specific EOP value to 1e-10, a tolerance of 1e-5 to 1e-4 is usually sufficient. Tests that assert data ends at a specific date (e.g. `getUT1MinusUTC` returns 0 after end-of-file) may need that assertion removed if the Python resources have more recent data.

## Updating JARs / stubs

When a new Orekit version is released:
1. Update the version in `pom.xml`
2. Run `python3 dl_jars_and_render_stubs.py` (requires `maven` and `stubgenj`)
3. Bump version in `pyproject.toml` to match Orekit version (e.g. Orekit `13.1.4` → package `13.1.4.x`)

## Release checklist

1. Open MR into `master` with changes + version bump
2. CI must pass (tests on Python 3.9–3.14)
3. After merge, tag commit with package version (e.g. `13.1.4.1`)
4. Build: `python3 -m build`
5. Upload: `python3 -m twine upload dist/*`
