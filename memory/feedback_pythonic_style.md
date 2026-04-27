---
name: Use pythonic style in translated tests
description: Prefer Python stdlib and idiomatic Python over Java equivalents when translating tests
type: feedback
---

Use Python's own equivalents instead of Java wrappers whenever possible.

**Why:** The user explicitly requested more Pythonic code. Java utility classes like FastMath exist because Java lacks convenient math; in Python those are already in the stdlib or the language itself.

**How to apply:**

- Use `math.radians()` instead of `FastMath.toRadians()`
- Use `math.pi` instead of `FastMath.PI` or `MathUtils.TWO_PI`
- Use `math.atan()`, `math.sin()`, `math.cos()`, etc. instead of `FastMath.*` equivalents
- Use `math.isnan()` instead of `Double.isNaN()`
- Use Python `float('nan')` instead of `Double.NaN`
- Still use `FastMath` (or other Java classes) when calling Java APIs that expect a Java-typed result, or when there is no Python equivalent (e.g. `FastMath.toRadians` inside a Java expression chain where the result feeds directly into a Java call — but even then, prefer `math.radians()` and let JPype auto-convert)
- Use Python `for`/`while` loops, list comprehensions, etc. instead of Java-style iteration helpers
- Use `isinstance()` for type checks, not Java reflection
