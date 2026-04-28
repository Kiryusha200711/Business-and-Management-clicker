"""Event Manager - Random events and their effects."""

from typing import Dict, List, Any, Optional, Callable
import random

from ..core.state import GameState


class EventManager:
    """Manages random events generation and application."""
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        self.events_pool = config.get("events", [])
        self.active_events: Dict[str, Dict] = {}
    
    def tick(self) -> Dict[str, Any]:
        """Process event tick - check for new events and update active ones."""
        summary = {"new_events": [], "expired_events": []}
        
        # Check for expired events
        expired = self._update_active_events()
        summary["expired_events"] = expired
        
        # Roll for new event (small chance each tick)
        if random.random() < 0.03:  # 3% base chance
            new_event = self._roll_event()
            if new_event:
                self._apply_event(new_event)
                summary["new_events"].append(new_event["id"])
        
        return summary
    
    def _update_active_events(self) -> List[str]:
        """Update active events, remove expired ones."""
        expired = []
        
        for event_id, event_data in list(self.active_events.items()):
            event_data["remaining_ticks"] -= 1
            
            if event_data["remaining_ticks"] <= 0:
                expired.append(event_id)
                self._remove_event_effects(event_data)
                del self.active_events[event_id]
        
        return expired
    
    def _roll_event(self) -> Optional[Dict]:
        """Roll for a random event based on weights and conditions."""
        # Filter events that can trigger
        valid_events = []
        
        for event in self.events_pool:
            if self._check_conditions(event):
                valid_events.append(event)
        
        if not valid_events:
            return None
        
        # Weighted random selection
        total_weight = sum(e.get("weight", 1.0) for e in valid_events)
        r = random.uniform(0, total_weight)
        
        cumulative = 0
        for event in valid_events:
            cumulative += event.get("weight", 1.0)
            if r <= cumulative:
                return event
        
        return None
    
    def _check_conditions(self, event: Dict) -> bool:
        """Check if event conditions are met."""
        conditions = event.get("condition", {})
        
        # Check minimum cash
        if "min_cash" in conditions:
            if self.state.run.cash < conditions["min_cash"]:
                return False
        
        # Check minimum factories
        if "min_factories" in conditions:
            if len(self.state.run.factories) < conditions["min_factories"]:
                return False
        
        # Check minimum research level
        if "min_research_level" in conditions:
            if self.state.run.research_level < conditions["min_research_level"]:
                return False
        
        # Check minimum profit margin (simplified)
        if "min_profit_margin" in conditions:
            margin = 0.2  # Placeholder
            if margin < conditions["min_profit_margin"]:
                return False
        
        # Check maximum morale
        if "max_morale" in conditions:
            if self.state.run.average_morale > conditions["max_morale"]:
                return False
        
        # Check minimum competitors
        if "min_competitors" in conditions:
            if len(self.state.competitors) < conditions["min_competitors"]:
                return False
        
        # Check minimum corruption
        if "min_corruption" in conditions:
            if self.state.run.corruption_level < conditions["min_corruption"]:
                return False
        
        # Check if event is already active
        if event["id"] in self.active_events:
            return False
        
        return True
    
    def _apply_event(self, event: Dict):
        """Apply event effects to the game state."""
        effects = event.get("effects", {})
        
        # Store active event
        self.active_events[event["id"]] = {
            "id": event["id"],
            "name": event.get("name", event["id"]),
            "remaining_ticks": effects.get("duration_ticks", 10),
            "effects": effects,
        }
        
        # Apply immediate effects
        if "cash_penalty" in effects:
            self.state.run.cash += effects["cash_penalty"]  # Negative = penalty
        
        if "market_share_gain" in effects:
            self.state.run.market_share = min(1.0, 
                self.state.run.market_share + effects["market_share_gain"])
        
        # Apply ongoing effects to active_effects
        for key, value in effects.items():
            if key not in ["duration_ticks", "message", "cash_penalty", "market_share_gain"]:
                self.state.run.active_effects[key] = value
        
        # Add notification
        message = effects.get("message", f"Event: {event.get('name', event['id'])}")
        self.state.add_notification(
            title=event.get("name", "Event"),
            message=message,
            notification_type="warning"
        )
        
        # Log event
        self.state.log_event(event["id"], {"effects": effects})
    
    def _remove_event_effects(self, event_data: Dict):
        """Remove effects when event expires."""
        effects = event_data.get("effects", {})
        
        for key in effects.keys():
            if key in self.state.run.active_effects:
                del self.state.run.active_effects[key]
    
    def get_active_events(self) -> List[Dict]:
        """Get list of currently active events."""
        return [
            {
                "id": data["id"],
                "name": data["name"],
                "remaining_ticks": data["remaining_ticks"],
            }
            for data in self.active_events.values()
        ]
    
    def force_event(self, event_id: str) -> bool:
        """Force a specific event to trigger (for testing/debugging)."""
        event = next((e for e in self.events_pool if e["id"] == event_id), None)
        
        if event:
            self._apply_event(event)
            return True
        
        return False
