"""Prestige system - Rebirth mechanics and permanent upgrades."""

import math
from typing import Dict, List, Any, Optional

from ..core.state import GameState


class PrestigeManager:
    """Manages prestige/rebirth mechanics."""
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        
        # Prestige upgrade definitions
        self.upgrades = {
            "production_boost": {
                "name": "Production Efficiency",
                "description": "+5% production per level",
                "base_cost": 1,
                "max_level": 10,
                "effect": lambda level: 1.0 + level * 0.05,
            },
            "market_insider": {
                "name": "Market Insider",
                "description": "Reduced slippage on trades",
                "base_cost": 2,
                "max_level": 5,
                "effect": lambda level: 1.0 - level * 0.1,
            },
            "research_grant": {
                "name": "Research Grant",
                "description": "+10% research speed per level",
                "base_cost": 3,
                "max_level": 5,
                "effect": lambda level: 1.0 + level * 0.1,
            },
            "tax_haven": {
                "name": "Tax Haven",
                "description": "-2% tax rate per level",
                "base_cost": 5,
                "max_level": 5,
                "effect": lambda level: max(0.05, 0.15 - level * 0.02),
            },
            "industry_veteran": {
                "name": "Industry Veteran",
                "description": "Start with extra cash after prestige",
                "base_cost": 2,
                "max_level": 10,
                "effect": lambda level: 10000 * (1.5 ** level),
            },
        }
        
        # Track purchased upgrades in current run
        self.purchased_upgrades: Dict[str, int] = {}
    
    def calculate_prestige_points(self) -> float:
        """Calculate prestige points earned on reset."""
        net_worth = self.state.run.net_worth()
        total_earned = self.state.permanent.total_wealth_earned + max(0, net_worth)
        
        threshold = self.config.get("prestige_base_threshold", 1000000)
        multiplier = self.config.get("prestige_multiplier", 1.5)
        
        # Logarithmic scaling
        if total_earned < threshold:
            return 0.0
        
        base_pp = math.log10(total_earned / threshold)
        
        # Time played factor (bonus for longer runs)
        time_factor = min(2.0, 1.0 + self.state.run.ticks_played / 1000)
        
        # Era multiplier (increases with prestige level)
        era_mult = 1.0 + self.state.permanent.prestige_level * 0.1
        
        pp = base_pp * time_factor * era_mult
        
        return max(0.0, pp)
    
    def can_prestige(self) -> bool:
        """Check if player can perform prestige."""
        return self.calculate_prestige_points() >= 1.0
    
    def get_prestige_preview(self) -> Dict[str, Any]:
        """Get preview of prestige rewards."""
        pp_earned = self.calculate_prestige_points()
        
        return {
            "can_prestige": self.can_prestige(),
            "pp_earned": pp_earned,
            "total_pp_after": self.state.permanent.prestige_points + pp_earned,
            "prestige_level_after": self.state.permanent.prestige_level + 1,
            "will_reset": {
                "cash": True,
                "factories": True,
                "resources": True,
                "portfolio": True,
                "loans": True,
                "research_progress": True,
                "marketing": True,
            },
            "will_keep": {
                "prestige_points": True,
                "unlocked_recipes": True,
                "unlocked_assets": True,
                "completed_research": True,
                "achievements": True,
                "permanent_multipliers": True,
            },
        }
    
    def perform_prestige(self) -> bool:
        """Execute prestige reset."""
        if not self.can_prestige():
            return False
        
        # Calculate rewards
        pp_earned = self.calculate_prestige_points()
        
        # Update permanent state
        self.state.permanent.prestige_points += pp_earned
        self.state.permanent.prestige_level += 1
        self.state.permanent.total_wealth_earned += max(0, self.state.run.net_worth())
        
        # Store current unlocked content
        unlocked_recipes = list(self.state.permanent.unlocked_recipes)
        unlocked_assets = list(self.state.permanent.unlocked_assets)
        completed_research = list(self.state.permanent.completed_research)
        achievements = list(self.state.permanent.achievements)
        permanent_multipliers = dict(self.state.permanent.permanent_multipliers)
        
        # Create new run state
        from ..core.state import RunState
        new_run = RunState()
        
        # Apply starting bonuses from permanent upgrades
        start_cash_bonus = self._get_upgrade_effect("industry_veteran")
        if start_cash_bonus:
            new_run.cash = start_cash_bonus
        
        # Copy permanent data
        self.state.permanent.unlocked_recipes = unlocked_recipes
        self.state.permanent.unlocked_assets = unlocked_assets
        self.state.permanent.completed_research = completed_research
        self.state.permanent.achievements = achievements
        self.state.permanent.permanent_multipliers = permanent_multipliers
        
        # Reset run state
        self.state.run = new_run
        
        # Reset economy state
        self.state.economic_phase = "normal"
        self.state.phase_ticks = 0
        self.state.inflation_rate = 0.002
        
        # Clear competitors
        self.state.competitors.clear()
        
        # Clear event log but keep recent
        self.state.event_log = self.state.event_log[-20:]
        
        # Add notification
        self.state.add_notification(
            title="Prestige Complete!",
            message=f"You've prestiged! Earned {pp_earned:.1f} PP. Starting fresh with bonuses.",
            notification_type="success"
        )
        
        return True
    
    def _get_upgrade_effect(self, upgrade_id: str) -> Any:
        """Get effect value for an upgrade based on purchased levels."""
        upgrade = self.upgrades.get(upgrade_id)
        if not upgrade:
            return None
        
        level = self.purchased_upgrades.get(upgrade_id, 0)
        return upgrade["effect"](level)
    
    def get_available_upgrades(self) -> List[Dict[str, Any]]:
        """Get list of available prestige upgrades."""
        result = []
        
        for upgrade_id, upgrade in self.upgrades.items():
            current_level = self.purchased_upgrades.get(upgrade_id, 0)
            cost = upgrade["base_cost"] * (2 ** current_level)
            
            result.append({
                "id": upgrade_id,
                "name": upgrade["name"],
                "description": upgrade["description"],
                "current_level": current_level,
                "max_level": upgrade["max_level"],
                "cost": cost,
                "can_afford": self.state.permanent.prestige_points >= cost,
                "can_upgrade": current_level < upgrade["max_level"],
                "next_effect": upgrade["effect"](current_level + 1),
            })
        
        return result
    
    def purchase_upgrade(self, upgrade_id: str) -> tuple[bool, str]:
        """Purchase a prestige upgrade."""
        upgrade = self.upgrades.get(upgrade_id)
        if not upgrade:
            return False, "Unknown upgrade"
        
        current_level = self.purchased_upgrades.get(upgrade_id, 0)
        
        if current_level >= upgrade["max_level"]:
            return False, "Upgrade already at max level"
        
        cost = upgrade["base_cost"] * (2 ** current_level)
        
        if self.state.permanent.prestige_points < cost:
            return False, f"Insufficient PP. Need {cost}, have {self.state.permanent.prestige_points}"
        
        # Purchase
        self.state.permanent.prestige_points -= cost
        self.purchased_upgrades[upgrade_id] = current_level + 1
        
        # Apply effect to permanent multipliers
        effect_key = f"upgrade_{upgrade_id}"
        current_mult = self.state.permanent.get_multiplier(effect_key, 1.0)
        new_mult = upgrade["effect"](current_level + 1)
        
        if isinstance(new_mult, (int, float)):
            self.state.permanent.add_multiplier(effect_key, new_mult / current_mult if current_mult != 1 else new_mult)
        
        return True, f"Purchased {upgrade['name']}! Now at level {current_level + 1}"
    
    def get_prestige_stats(self) -> Dict[str, Any]:
        """Get prestige statistics."""
        return {
            "prestige_points": self.state.permanent.prestige_points,
            "prestige_level": self.state.permanent.prestige_level,
            "total_wealth_earned": self.state.permanent.total_wealth_earned,
            "upgrades_purchased": sum(self.purchased_upgrades.values()),
            "total_prestiges": self.state.permanent.prestige_level,
        }
