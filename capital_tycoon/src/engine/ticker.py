"""Game Ticker - Main game loop coordinator."""

from typing import Dict, Any, Optional, Callable
import random

from ..core.state import GameState
from .production import ProductionManager
from .economy import EconomyManager
from .finance import FinanceManager
from .ai_competitors import CompetitorManager
from .event_manager import EventManager
from .prestige import PrestigeManager


class GameTicker:
    """
    Main game loop coordinator.
    Runs all simulation systems in order each tick.
    """
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        
        # Initialize managers
        self.production = ProductionManager(state, config)
        self.economy = EconomyManager(state, config)
        self.finance = FinanceManager(state, config)
        self.competitors = CompetitorManager(state, config)
        self.events = EventManager(state, config)
        self.prestige = PrestigeManager(state, config)
        
        # Tick counter
        self.tick_count = 0
        
        # Callbacks for UI updates
        self.on_tick_callbacks: list[Callable] = []
        
        # Set random seed for reproducibility
        random.seed(state.random_seed)
    
    def register_tick_callback(self, callback: Callable):
        """Register a callback to be called after each tick."""
        self.on_tick_callbacks.append(callback)
    
    def tick(self) -> Dict[str, Any]:
        """
        Execute one game tick.
        Returns summary of all system updates.
        """
        if self.state.paused:
            return {"paused": True}
        
        # Increment tick counters
        self.tick_count += 1
        self.state.run.ticks_played += 1
        
        summary = {
            "tick": self.tick_count,
            "systems": {},
        }
        
        # Run systems in order
        # 1. Production (creates resources)
        summary["systems"]["production"] = self.production.tick()
        
        # 2. Economy (updates prices, phases)
        summary["systems"]["economy"] = self.economy.tick()
        
        # 3. Finance (loan payments, taxes)
        summary["systems"]["finance"] = self.finance.tick()
        
        # 4. Competitors (AI decisions)
        summary["systems"]["competitors"] = self.competitors.tick()
        
        # 5. Events (random events)
        summary["systems"]["events"] = self.events.tick()
        
        # Call registered callbacks
        for callback in self.on_tick_callbacks:
            try:
                callback(summary)
            except Exception as e:
                print(f"Tick callback error: {e}")
        
        return summary
    
    def get_state_snapshot(self) -> Dict[str, Any]:
        """Get a snapshot of current game state for UI."""
        return {
            "tick": self.tick_count,
            "cash": self.state.run.cash,
            "net_worth": self.state.run.net_worth(),
            "income_per_tick": self.state.run.income_per_tick(),
            "factories_count": len(self.state.run.factories),
            "resources": {
                name: {"amount": r.amount, "capacity": r.capacity}
                for name, r in self.state.run.resources.items()
            },
            "economic_phase": self.state.economic_phase,
            "inflation_rate": self.state.inflation_rate * 100,
            "market_share": self.state.run.market_share * 100,
            "notifications": self.state.notifications,
            "paused": self.state.paused,
        }
    
    def pause(self):
        """Pause the game."""
        self.state.paused = True
    
    def resume(self):
        """Resume the game."""
        self.state.paused = False
    
    def toggle_pause(self) -> bool:
        """Toggle pause state. Returns new paused state."""
        self.state.paused = not self.state.paused
        return self.state.paused
    
    def set_game_speed(self, speed: float):
        """Set game speed multiplier."""
        self.state.game_speed = max(0.1, min(5.0, speed))
    
    def quick_save(self, save_path: str) -> bool:
        """Quick save to file."""
        from ..services.save_manager import SaveManager
        return SaveManager.save_game(self.state, save_path)
    
    def quick_load(self, save_path: str) -> bool:
        """Quick load from file."""
        from ..services.save_manager import SaveManager
        new_state = SaveManager.load_game(save_path)
        if new_state:
            self.state = new_state
            # Re-initialize managers with new state
            self.__init__(new_state, self.config)
            return True
        return False
