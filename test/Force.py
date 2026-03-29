# Python equivalent of the Java Force enum used in estimation tests.
# Each constant is an object with a getForceModel(context) method.

import orekit_jpype as orekit
orekit.initVM()

from org.orekit.forces.drag import DragForce  # noqa: E402
from org.orekit.forces.gravity import HolmesFeatherstoneAttractionModel, OceanTides, Relativity, SolidTides, ThirdBodyAttraction  # noqa: E402
from org.orekit.forces.radiation import SolarRadiationPressure  # noqa: E402
from org.orekit.models.earth.atmosphere import HarrisPriester  # noqa: E402


class _Force:
    def __init__(self, name, fn):
        self._name = name
        self._fn = fn

    def getForceModel(self, context):
        return self._fn(context)

    def __repr__(self):
        return f"Force.{self._name}"


POTENTIAL = _Force("POTENTIAL",
    lambda ctx: HolmesFeatherstoneAttractionModel(ctx.earth.getBodyFrame(), ctx.gravity))

THIRD_BODY_SUN = _Force("THIRD_BODY_SUN",
    lambda ctx: ThirdBodyAttraction(ctx.sun))

THIRD_BODY_MOON = _Force("THIRD_BODY_MOON",
    lambda ctx: ThirdBodyAttraction(ctx.moon))

DRAG = _Force("DRAG",
    lambda ctx: DragForce(HarrisPriester(ctx.sun, ctx.earth), ctx.dragSensitive))

SOLAR_RADIATION_PRESSURE = _Force("SOLAR_RADIATION_PRESSURE",
    lambda ctx: SolarRadiationPressure(ctx.sun, ctx.earth, ctx.radiationSensitive))

OCEAN_TIDES = _Force("OCEAN_TIDES",
    lambda ctx: OceanTides(ctx.earth.getBodyFrame(), ctx.gravity.getAe(), ctx.gravity.getMu(),
                           7, 7, ctx.conventions, ctx.ut1))

SOLID_TIDES = _Force("SOLID_TIDES",
    lambda ctx: SolidTides(ctx.earth.getBodyFrame(), ctx.gravity.getAe(), ctx.gravity.getMu(),
                           ctx.gravity.getTideSystem(), ctx.conventions, ctx.ut1, ctx.sun, ctx.moon))

RELATIVITY = _Force("RELATIVITY",
    lambda ctx: Relativity(ctx.gravity.getMu()))
