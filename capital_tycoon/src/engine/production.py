"""Production system - Factory management and resource chains."""

from typing import Dict, List, Tuple, Optional, Any
import random

from ..core.state import GameState
from ..core.models import Factory, Resource
from ..core.modifiers import GlobalModifiers


class ProductionManager:
    """
    Manages all production-related logic:
    - Factory output calculation
    - Resource chain dependencies
    - Input/output balancing
    - Efficiency calculations
    """
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        self.recipes = {r["id"]: r for r in config.get("recipes", [])}
        self.global_mods = GlobalModifiers()
        
        # Tracking
        self.production_log: List[Dict] = []
        self.bottlenecks: Dict[str, List[str]] = {}  # factory_id -> missing resources
    
    def tick(self) -> Dict[str, Any]:
        """
        Process one production tick.
        Returns summary of production activity.
        """
        summary = {
            "factories_produced": 0,
            "resources_created": {},
            "resources_consumed": {},
            "bottlenecks": [],
        }
        
        # Update modifier stacks
        self.global_mods.tick()
        
        # Process each factory
        for factory_id, factory in self.state.run.factories.items():
            if not factory.is_active:
                continue
            
            result = self._process_factory(factory)
            
            if result["produced"]:
                summary["factories_produced"] += 1
                
                # Track outputs
                for res_name, amount in result["outputs"].items():
                    summary["resources_created"][res_name] = \
                        summary["resources_created"].get(res_name, 0) + amount
                
                # Track inputs
                for res_name, amount in result["inputs"].items():
                    summary["resources_consumed"][res_name] = \
                        summary["resources_consumed"].get(res_name, 0) + amount
            
            if result["bottleneck"]:
                summary["bottlenecks"].append({
                    "factory_id": factory_id,
                    "missing": result["bottleneck"],
                })
                self.bottlenecks[factory_id] = result["bottleneck"]
            else:
                self.bottlenecks.pop(factory_id, None)
        
        # Log production (keep last 100 ticks)
        self.production_log.append(summary)
        if len(self.production_log) > 100:
            self.production_log = self.production_log[-100:]
        
        return summary
    
    def _process_factory(self, factory: Factory) -> Dict[str, Any]:
        """
        Process a single factory for one tick.
        Returns production results.
        """
        recipe = self.recipes.get(factory.recipe_id)
        if not recipe:
            return {"produced": False, "outputs": {}, "inputs": {}, "bottleneck": None}
        
        result = {
            "produced": False,
            "outputs": {},
            "inputs": {},
            "bottleneck": None,
        }
        
        # Check input availability
        can_produce, missing = self._check_inputs(factory, recipe)
        
        if not can_produce:
            result["bottleneck"] = missing
            # Still advance progress slowly (inefficient production)
            factory.progress += 0.1 / factory.cycle_time
            if factory.progress >= 1.0:
                factory.progress = 0.0
            return result
        
        # Calculate production rate
        base_rate = factory.production_rate()
        
        # Apply modifiers
        efficiency_mult = self.global_mods.get_efficiency_multiplier()
        production_mult = self.global_mods.get_production_multiplier()
        
        # Apply permanent prestige bonuses
        prestige_mult = self.state.permanent.get_multiplier(
            f"production_{recipe['id']}", 
            default=1.0
        )
        
        effective_rate = base_rate * efficiency_mult * production_mult * prestige_mult
        
        # Consume inputs
        actual_input_ratio = 1.0
        for res_name, amount_per_cycle in recipe["inputs"].items():
            amount_needed = amount_per_cycle * effective_rate
            resource = self.state.run.get_resource(res_name)
            actual_consumed = resource.consume(amount_needed)
            
            if actual_consumed < amount_needed:
                actual_input_ratio = actual_consumed / amount_needed
            
            if actual_consumed > 0:
                result["inputs"][res_name] = actual_consumed
        
        # Adjust output based on actual input ratio
        effective_rate *= actual_input_ratio
        
        # Produce outputs
        for res_name, amount_per_cycle in recipe["outputs"].items():
            amount_produced = amount_per_cycle * effective_rate
            
            # Store in resources
            resource = self.state.run.get_resource(res_name)
            actual_stored = resource.store(amount_produced)
            
            if actual_stored > 0:
                result["outputs"][res_name] = actual_stored
                self.state.run.total_production += actual_stored
        
        # Advance cycle progress
        factory.progress += effective_rate / max(0.1, base_rate)
        
        if factory.progress >= 1.0:
            factory.progress = 0.0
            result["produced"] = True
        
        return result
    
    def _check_inputs(self, factory: Factory, recipe: dict) -> Tuple[bool, List[str]]:
        """
        Check if factory has enough inputs.
        Returns (can_produce, list_of_missing_resources).
        """
        if not recipe["inputs"]:
            return True, []
        
        missing = []
        rate = factory.production_rate()
        
        for res_name, amount_per_cycle in recipe["inputs"].items():
            resource = self.state.run.get_resource(res_name)
            needed = amount_per_cycle * rate
            
            if resource.amount < needed:
                missing.append(res_name)
        
        return len(missing) == 0, missing
    
    def create_factory(self, recipe_id: str, factory_id: str = None) -> Optional[Factory]:
        """Create a new factory for a recipe."""
        if recipe_id not in self.recipes:
            return None
        
        recipe = self.recipes[recipe_id]
        
        # Check if recipe is unlocked
        if recipe_id not in self.state.permanent.unlocked_recipes:
            if recipe.get("unlock_cost", 0) > 0:
                # Can't create locked factory
                return None
        
        if factory_id is None:
            factory_id = f"{recipe_id}_{len(self.state.run.factories)}"
        
        factory = Factory(
            id=factory_id,
            recipe_id=recipe_id,
            level=1,
            efficiency=1.0,
            workers=0,
            is_active=False,
            cycle_time=recipe["base_time"],
        )
        
        self.state.run.add_factory(factory)
        return factory
    
    def upgrade_factory(self, factory_id: str) -> bool:
        """Upgrade a factory to the next level."""
        factory = self.state.run.get_factory(factory_id)
        if not factory:
            return False
        
        upgrade_cost = self._get_upgrade_cost(factory)
        
        if self.state.run.cash >= upgrade_cost:
            self.state.run.cash -= upgrade_cost
            factory.level += 1
            factory.efficiency = min(2.0, factory.efficiency * 1.1)
            factory.cycle_time = max(1.0, factory.cycle_time * 0.95)
            return True
        
        return False
    
    def _get_upgrade_cost(self, factory: Factory) -> float:
        """Calculate upgrade cost based on current level."""
        base_cost = 1000
        return base_cost * (1.5 ** factory.level)
    
    def assign_workers(self, factory_id: str, workers: int) -> bool:
        """Assign workers to a factory."""
        factory = self.state.run.get_factory(factory_id)
        if not factory:
            return False
        
        max_workers = factory.level * 10
        
        # Check available workers
        current_assigned = sum(f.workers for f in self.state.run.factories.values())
        available = self.state.run.total_workers - current_assigned + factory.workers
        
        if workers > max_workers:
            workers = max_workers
        
        if workers <= available:
            factory.workers = workers
            return True
        
        return False
    
    def toggle_factory(self, factory_id: str) -> bool:
        """Toggle factory active state."""
        factory = self.state.run.get_factory(factory_id)
        if not factory:
            return False
        
        factory.is_active = not factory.is_active
        return True
    
    def get_factory_info(self, factory_id: str) -> Optional[Dict]:
        """Get detailed factory information for UI."""
        factory = self.state.run.get_factory(factory_id)
        if not factory:
            return None
        
        recipe = self.recipes.get(factory.recipe_id, {})
        can_produce, missing = self._check_inputs(factory, recipe)
        
        return {
            "id": factory.id,
            "recipe_id": factory.recipe_id,
            "recipe_name": recipe.get("name", factory.recipe_id),
            "level": factory.level,
            "efficiency": factory.efficiency,
            "workers": factory.workers,
            "max_workers": factory.level * 10,
            "is_active": factory.is_active,
            "progress": factory.progress,
            "cycle_time": factory.cycle_time,
            "production_rate": factory.production_rate(),
            "can_produce": can_produce,
            "missing_inputs": missing,
            "inputs": recipe.get("inputs", {}),
            "outputs": recipe.get("outputs", {}),
            "upgrade_cost": self._get_upgrade_cost(factory),
        }
    
    def unlock_recipe(self, recipe_id: str) -> bool:
        """Unlock a recipe permanently."""
        if recipe_id not in self.recipes:
            return False
        
        recipe = self.recipes[recipe_id]
        cost = recipe.get("unlock_cost", 0)
        
        if recipe_id in self.state.permanent.unlocked_recipes:
            return True  # Already unlocked
        
        if self.state.run.cash >= cost:
            self.state.run.cash -= cost
            self.state.permanent.unlocked_recipes.append(recipe_id)
            return True
        
        return False
    
    def get_available_recipes(self) -> List[Dict]:
        """Get list of recipes with unlock status."""
        result = []
        
        for recipe_id, recipe in self.recipes.items():
            is_unlocked = recipe_id in self.state.permanent.unlocked_recipes
            can_unlock = not is_unlocked and self.state.run.cash >= recipe.get("unlock_cost", 0)
            
            # Check prerequisites
            prereqs = recipe.get("prerequisites", [])
            prereqs_met = all(p in self.state.permanent.unlocked_recipes for p in prereqs)
            
            result.append({
                "id": recipe_id,
                "name": recipe.get("name", recipe_id),
                "inputs": recipe.get("inputs", {}),
                "outputs": recipe.get("outputs", {}),
                "base_time": recipe.get("base_time", 10),
                "unlock_cost": recipe.get("unlock_cost", 0),
                "is_unlocked": is_unlocked,
                "can_unlock": can_unlock and prereqs_met,
                "prerequisites_met": prereqs_met,
            })
        
        return result
