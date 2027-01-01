from config import knowledge
from decimal import Decimal

UNITS = knowledge("units.json")
ALIASES = knowledge("food_aliases.json")


def name_of(n):
    return ALIASES.get(n, n)


def measure(unit, q):
    target, factor = UNITS.get(unit.lower(), (unit, 1))
    return target, float(Decimal(str(q)) * factor)
