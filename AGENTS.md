# AGENTS.md — Java-to-Python Test Translation Guide

This file is the primary guide for AI agents (Codex, Claude, etc.) working on this repository.
Its main task is translating Java tests from Orekit's test suite into Python.

## What this repo is

A JPype-based Python wrapper for [Orekit](https://www.orekit.org/), a Java space flight dynamics
library. It bridges Python and Java via JPype — Java classes are loaded from bundled JARs at
runtime and accessed directly from Python.

## Key dependencies

- `orekit` — the Orekit JAR (space flight dynamics library)
- `jpype1` — JPype bridge between Python and Java

**Package manager:** always use `uv`. Never use pip directly.

```bash
uv sync --all-extras          # install all dependencies
cd test && UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest .          # run all tests
cd test && UV_CACHE_DIR=/tmp/uv-cache uv run python -m pytest SomeTest.py -v   # run one test file
```

Always set `UV_CACHE_DIR=/tmp/uv-cache` when running tests in a sandboxed environment — the
default cache at `~/.cache/uv` may be inaccessible in restricted sessions.

Tests **must be run from the `test/` directory** — test files reference `resources/` as a relative path.

---

## Translation workflow

1. Pick a Java test from `tests-in-development/java-original-tests/java/org/orekit/`
2. Write the Python translation in `test-in-development/` while working on it
3. Run it: `cd test-in-development && uv run python -m pytest TheTest.py -v`
4. Once all translatable methods pass, move the file to `test/`
5. Update `COVERAGE.md` (mark ✅, update counts and progress bar)

Progress is tracked in `COVERAGE.md` at the repo root.

---

## Mandatory import order — every test file

```python
# 1. Pure Python stdlib and jpype itself — before JVM
import math
import unittest
import jpype
from jpype import JImplements, JOverride

# 2. Start the JVM — must happen before any Java class is imported
from orekit_jpype import initVM
initVM()

# 3. Load orekit data — must happen after JVM start
from orekit_jpype.pyhelpers import setup_orekit_curdir
# (module-level call only if all test methods use the same data root;
#  otherwise move into setUp — see "Data root" section below)

# 4. ALL orekit/hipparchus imports come here
#    Importing before initVM() raises ImportError
from org.orekit.time import AbsoluteDate
from org.hipparchus.geometry.euclidean.threed import Vector3D
# noqa: E402  ← suppress flake8 E402 on these lines if needed
```

Violating this order causes `ImportError` — JPype cannot resolve Java classes before the JVM is running.

---

## Data root per test class — critical rule

Java's `Utils.setDataRoot()` always calls `DM.clearProviders()` first. Python's
`setup_orekit_curdir` does the same. **Every test class must have a `setUp()` method** that
calls `setup_orekit_curdir` matching the Java `@BeforeEach` data root — otherwise providers
accumulate across tests, causing EOP gaps or missing-file errors in later tests.

```python
class MyTest(unittest.TestCase):
    def setUp(self):
        setup_orekit_curdir("resources/regular-data")
```

### Data root mapping

| Java `setDataRoot(...)`  | Python equivalent |
|--------------------------|-------------------|
| `"regular-data"` | `setup_orekit_curdir("resources/regular-data")` |
| `"gnss"` | `setup_orekit_curdir("resources/gnss")` |
| `"cr3bp:regular-data"` | `setup_orekit_data(filenames=["resources/cr3bp", "resources/regular-data"], from_pip_library=False)` |
| `"eop-prediction"` | `setup_orekit_curdir("resources/eop-prediction")` |

For colon-separated roots (multiple directories), `setup_orekit_curdir` does **not** split on
colons — use `setup_orekit_data(filenames=[...], from_pip_library=False)` with a list.

**Do NOT use a module-level `setup_orekit_curdir` call** — it only runs once at collection time
and gets cleared by subsequent tests.

### EOP gap in `resources/` root

`test/resources/` has an EOP gap 2020–2022. Tests calling `setup_orekit_curdir("resources")`
will fail for dates in that range. Always use the specific subdirectory matching the Java data root.

---

## Assertion mapping

| Java | Python |
|------|--------|
| `Assertions.assertEquals(expected, actual, delta)` | `self.assertAlmostEqual(actual, expected, delta=delta)` |
| `Assertions.assertEquals(a, b)` | `self.assertEqual(a, b)` |
| `Assertions.assertTrue(x)` | `self.assertTrue(x)` |
| `Assertions.assertFalse(x)` | `self.assertFalse(x)` |
| `Assertions.assertSame(a, b)` | `self.assertEqual(a, b)` — not `assertIs`; JPype wraps Java objects in new Python objects each time, so identity checks fail even for the same underlying Java object |
| `Assertions.assertNull(x)` | `self.assertIsNone(x)` |
| `Assertions.assertNotNull(x)` | `self.assertIsNotNone(x)` |
| `Assertions.assertThrows(Exc.class, () -> ...)` | `with self.assertRaises(Exception): ...` |

---

## Test structure mapping

| Java | Python |
|------|--------|
| `@Test void testFoo()` | `def test_foo(self):` in a `unittest.TestCase` subclass |
| `@BeforeEach void setUp()` | `def setUp(self):` |
| `@AfterEach void tearDown()` | `def tearDown(self):` |
| `@ParameterizedTest @ValueSource(ints={1,2,3})` | `for i in [1, 2, 3]: with self.subTest(i=i):` or separate methods |
| `@Disabled` | `@unittest.skip("reason")` |

---

## JPype-specific patterns

### Implementing Java interfaces

Use `@JImplements` / `@JOverride` instead of the JCC-era `PythonClassName` subclassing:

```python
@JImplements('org.orekit.propagation.sampling.OrekitFixedStepHandler')
class MyHandler:
    @JOverride
    def handleStep(self, state):
        ...
```

- No `.cast_()` calls needed — JPype resolves types automatically
- Cannot subclass abstract Java classes — only implement interfaces
- JVM cannot be restarted once shut down

### Java interface default methods

JPype cannot invoke default methods on proxies via `invokespecial`. You must explicitly override
every default method you want to call. Known required overrides:

```python
# EventHandler (org.orekit.propagation.events.handlers)
@JOverride
def init(self, s0, t, detector): pass

@JOverride
def finish(self, final_state, detector): pass

@JOverride
def resetState(self, detector, old_state): return old_state

# AdditionalDerivativesProvider (org.orekit.propagation.integration)
@JOverride
def init(self, s0, t): pass
```

### Java double arrays

```python
from jpype import JArray, JDouble
arr = JArray(JDouble)([0.0, 1.0, 2.0])   # pass to Java methods expecting double[]
```

### Package-private Java classes

Classes that are not `public` cannot be imported via JPype. Check with:

```python
self.assertIn('MODProvider', provider.getClass().getName())
```

### Python math instead of Java FastMath

Use Python's `math` stdlib instead of Java's `FastMath` or `MathUtils`:

```python
import math
math.pi          # not FastMath.PI
math.sqrt(x)     # not FastMath.sqrt(x)
math.radians(x)  # not FastMath.toRadians(x)
```

---

## JAR version mismatches

The bundled JARs may be a different Orekit version than the Java test sources you are translating.
Methods that exist in the Java test but cause `AttributeError` or `NoSuchMethodException` at
runtime are absent from the bundled JAR — skip them with:

```python
@unittest.skip("API not present in bundled JAR version (e.g. NadirPointing.getTargetPosition)")
```

Do **not** fail the whole translation for a version mismatch on a few methods.

## What to skip or mark partial (⚠️)

Some Java test patterns have no Python equivalent:

- **Mockito mocks of concrete Java classes** (e.g. `mock(SpacecraftState.class)`) — skip those test methods
- **`Utils.setLoaders()` / `Utils.buildEOPList()`** — Java-test-only helpers; skip test methods that depend on them
- **Java reflection** (`getClass().getDeclaredField(...)`) — usually skip
- **`@ParameterizedTest` with complex providers** — restructure or skip

Mark the translated file ⚠️ in COVERAGE.md with a brief note about what was omitted.

---

## After `set_loaders()` — restore UTC-TAI providers

If a test calls something equivalent to `Utils.setLoaders()`, call `setup_orekit_curdir` again
afterwards to restore UTC-TAI data providers. The `set_loaders()` pattern clears all providers
and only adds TAI-UTC data if explicitly requested.

---

## File locations

```
tests-in-development/java-original-tests/java/org/orekit/   # Java originals (read-only)
test-in-development/        # work-in-progress Python translations
test/                       # completed, passing Python tests
test/resources/             # orekit data files used by tests
COVERAGE.md                 # translation progress tracker
```

---

## Running a translation end-to-end (example)

```bash
# 1. Find a Java test to translate
ls tests-in-development/java-original-tests/java/org/orekit/time/

# 2. Translate it
# edit test-in-development/SomeTest.py

# 3. Run it from test-in-development (resources/ path still works via symlink or relative path)
cd test && uv run python -m pytest ../test-in-development/SomeTest.py -v

# 4. Move when passing
mv test-in-development/SomeTest.py test/SomeTest.py

# 5. Update COVERAGE.md
```
