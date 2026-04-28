"""AI Competitors system - Competitor simulation."""

from typing import Dict, List, Any
import random

from ..core.state import GameState
from ..core.models import Competitor, CompetitorStrategy


class CompetitorManager:
    """Manages AI competitor behavior and market dynamics."""
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        self.ai_tick_counter = 0
        self.ai_interval = config.get("ai_tick_interval", 30)
    
    def tick(self) -> Dict[str, Any]:
        """Process competitor AI decisions."""
        summary = {"actions": [], "market_share_changes": {}}
        
        self.ai_tick_counter += 1
        
        # AI thinks only every N ticks
        if self.ai_tick_counter < self.ai_interval:
            return summary
        
        self.ai_tick_counter = 0
        
        # Update each competitor
        for comp_id, competitor in self.state.competitors.items():
            actions = self._competitor_think(competitor)
            
            if actions:
                summary["actions"].append({
                    "competitor": comp_id,
                    "actions": actions,
                })
        
        # Recalculate market shares
        summary["market_share_changes"] = self._recalculate_market_shares()
        
        return summary
    
    def _competitor_think(self, competitor: Competitor) -> Dict[str, Any]:
        """Process a single competitor's decision making."""
        actions = {}
        player_state = {
            "market_share": self.state.run.market_share,
            "cash": self.state.run.cash,
            "production": self.state.run.total_production,
        }
        
        # Get AI actions from model
        ai_actions = competitor.think(player_state)
        
        # Execute actions
        if ai_actions.get("expand"):
            competitor.production *= 1.1
            actions["expanded"] = True
        
        if ai_actions.get("price_cut"):
            actions["price_war"] = True
            # This would affect market prices in a full implementation
        
        if ai_actions.get("cut_costs"):
            competitor.production *= 0.95
            actions["cut_costs"] = True
        
        # Random events for competitors
        if random.random() < 0.05:  # 5% chance of management error
            competitor.production *= 0.9
            actions["management_error"] = True
        
        # Cap aggression
        competitor.aggression = min(
            self.config.get("ai_aggression_cap", 1.0),
            competitor.aggression
        )
        
        return actions
    
    def _recalculate_market_shares(self) -> Dict[str, float]:
        """Recalculate market shares for all participants."""
        total_production = self.state.run.total_production
        
        # Add competitor production
        for comp in self.state.competitors.values():
            total_production += comp.production
        
        if total_production <= 0:
            return {}
        
        changes = {}
        
        # Player share
        old_player_share = self.state.run.market_share
        new_player_share = self.state.run.total_production / total_production
        self.state.run.market_share = new_player_share
        changes["player"] = new_player_share - old_player_share
        
        # Competitor shares
        for comp_id, competitor in self.state.competitors.items():
            old_share = competitor.market_share
            new_share = competitor.production / total_production
            competitor.market_share = new_share
            changes[comp_id] = new_share - old_share
        
        return changes
    
    def add_competitor(self, name: str, strategy: str = "expansion") -> Competitor:
        """Add a new AI competitor."""
        comp_id = f"comp_{len(self.state.competitors)}"
        
        strategies = {
            "expansion": CompetitorStrategy.EXPANSION,
            "price_war": CompetitorStrategy.PRICE_WAR,
            "conservative": CompetitorStrategy.CONSERVATIVE,
        }
        
        competitor = Competitor(
            name=name,
            cash=50000.0,
            production=100.0,
            aggression=0.5,
            strategy=strategies.get(strategy, CompetitorStrategy.EXPANSION),
        )
        
        self.state.competitors[comp_id] = competitor
        return competitor
    
    def get_competitor_info(self, comp_id: str) -> Dict[str, Any]:
        """Get detailed competitor information."""
        competitor = self.state.competitors.get(comp_id)
        if not competitor:
            return {}
        
        return {
            "id": comp_id,
            "name": competitor.name,
            "strategy": competitor.strategy.value,
            "aggression": competitor.aggression,
            "market_share": competitor.market_share * 100,
            "production": competitor.production,
            "efficiency": competitor.efficiency,
        }
    
    def get_competitors_summary(self) -> List[Dict[str, Any]]:
        """Get summary of all competitors."""
        return [
            {
                "id": comp_id,
                "name": comp.name,
                "market_share": comp.market_share * 100,
                "strategy": comp.strategy.value,
                "aggression": comp.aggression,
            }
            for comp_id, comp in self.state.competitors.items()
        ]
