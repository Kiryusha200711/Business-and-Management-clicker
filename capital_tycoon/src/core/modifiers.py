"""Modifier stack for additive and multiplicative bonuses."""

import math
from typing import List, Dict
from dataclasses import dataclass, field


@dataclass
class Modifier:
    """Represents a single modifier with source and duration."""
    source: str
    value: float
    is_multiplicative: bool = True
    duration_ticks: int = -1  # -1 = permanent
    remaining_ticks: int = -1


class ModifierStack:
    """
    Manages a collection of additive and multiplicative modifiers.
    Used for production bonuses, price modifiers, efficiency boosts, etc.
    """
    
    def __init__(self):
        self.modifiers: List[Modifier] = []
    
    def add_multiplicative(self, value: float, source: str = "unknown", duration: int = -1):
        """Add a multiplicative modifier (e.g., +20% = 1.2)."""
        self.modifiers.append(Modifier(
            source=source,
            value=value,
            is_multiplicative=True,
            duration_ticks=duration,
            remaining_ticks=duration,
        ))
    
    def add_additive(self, value: float, source: str = "unknown", duration: int = -1):
        """Add an additive modifier (e.g., +50 units)."""
        self.modifiers.append(Modifier(
            source=source,
            value=value,
            is_multiplicative=False,
            duration_ticks=duration,
            remaining_ticks=duration,
        ))
    
    def remove_source(self, source: str):
        """Remove all modifiers from a specific source."""
        self.modifiers = [m for m in self.modifiers if m.source != source]
    
    def tick(self):
        """Advance modifiers by one tick, removing expired ones."""
        for mod in self.modifiers:
            if mod.duration_ticks > 0:
                mod.remaining_ticks -= 1
        
        # Remove expired modifiers
        self.modifiers = [
            m for m in self.modifiers 
            if m.duration_ticks < 0 or m.remaining_ticks > 0
        ]
    
    def get_multiplier(self) -> float:
        """Calculate total multiplicative multiplier."""
        mults = [m.value for m in self.modifiers if m.is_multiplicative]
        if not mults:
            return 1.0
        return math.prod(mults)
    
    def get_additive(self) -> float:
        """Calculate total additive bonus."""
        adds = [m.value for m in self.modifiers if not m.is_multiplicative]
        return sum(adds)
    
    def apply(self, base_value: float) -> float:
        """
        Apply all modifiers to a base value.
        Order: additive first, then multiplicative.
        """
        additive = self.get_additive()
        multiplicative = self.get_multiplier()
        
        result = (base_value + additive) * multiplicative
        return result
    
    def apply_with_cap(self, base_value: float, min_val: float = 0.0, max_val: float = None) -> float:
        """Apply modifiers with optional clamping."""
        result = self.apply(base_value)
        
        if max_val is not None:
            result = min(result, max_val)
        if min_val is not None:
            result = max(result, min_val)
        
        return result
    
    def get_summary(self) -> Dict[str, List[Dict]]:
        """Get a summary of active modifiers for UI display."""
        summary = {
            "multiplicative": [],
            "additive": [],
        }
        
        for mod in self.modifiers:
            item = {
                "source": mod.source,
                "value": mod.value,
                "duration": mod.remaining_ticks if mod.duration_ticks > 0 else None,
            }
            
            if mod.is_multiplicative:
                summary["multiplicative"].append(item)
            else:
                summary["additive"].append(item)
        
        return summary
    
    def clear(self):
        """Remove all modifiers."""
        self.modifiers.clear()
    
    def clone(self) -> "ModifierStack":
        """Create a copy of this modifier stack."""
        new_stack = ModifierStack()
        for mod in self.modifiers:
            new_stack.modifiers.append(Modifier(
                source=mod.source,
                value=mod.value,
                is_multiplicative=mod.is_multiplicative,
                duration_ticks=mod.duration_ticks,
                remaining_ticks=mod.remaining_ticks,
            ))
        return new_stack


class GlobalModifiers:
    """
    Singleton-like manager for global game modifiers.
    Tracks economy-wide buffs/debuffs from events, prestige, etc.
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.production_mod = ModifierStack()
        self.price_mod = ModifierStack()
        self.efficiency_mod = ModifierStack()
        self.demand_mod = ModifierStack()
        self.research_mod = ModifierStack()
    
    def tick(self):
        """Advance all modifier stacks by one tick."""
        self.production_mod.tick()
        self.price_mod.tick()
        self.efficiency_mod.tick()
        self.demand_mod.tick()
        self.research_mod.tick()
    
    def reset(self):
        """Reset all modifiers (used on prestige or new game)."""
        self.production_mod.clear()
        self.price_mod.clear()
        self.efficiency_mod.clear()
        self.demand_mod.clear()
        self.research_mod.clear()
    
    def get_production_multiplier(self) -> float:
        """Get total production multiplier."""
        return self.production_mod.get_multiplier()
    
    def get_price_multiplier(self) -> float:
        """Get total price multiplier."""
        return self.price_mod.get_multiplier()
    
    def get_efficiency_multiplier(self) -> float:
        """Get total efficiency multiplier."""
        return self.efficiency_mod.get_multiplier()
    
    def get_demand_multiplier(self) -> float:
        """Get total demand multiplier."""
        return self.demand_mod.get_multiplier()
    
    def get_research_multiplier(self) -> float:
        """Get total research speed multiplier."""
        return self.research_mod.get_multiplier()
