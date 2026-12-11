"""UK take-home pay calculator (England, Wales and Northern Ireland)."""
from .calculator import TaxResult, calculate
from .rules import load_rules

__all__ = ["calculate", "TaxResult", "load_rules"]
