#!/usr/bin/env python3
"""
Capital Tycoon - Main Entry Point

An economic simulation game built with Python and Flet.
"""

import flet as ft
import json
import os
from pathlib import Path

# Import game modules
from src.core.state import GameState
from src.engine.ticker import GameTicker
from src.services.save_manager import SaveManager


def load_config():
    """Load game configuration from YAML/JSON files."""
    config = {}
    config_dir = Path(__file__).parent / "config"
    
    # Load settings.yaml
    try:
        import yaml
        settings_path = config_dir / "settings.yaml"
        if settings_path.exists():
            with open(settings_path, 'r') as f:
                config.update(yaml.safe_load(f))
    except ImportError:
        # Fallback to defaults if yaml not installed
        pass
    
    # Load JSON configs
    for json_file in ["recipes.json", "assets.json", "events.json"]:
        try:
            json_path = config_dir / json_file
            if json_path.exists():
                with open(json_path, 'r') as f:
                    key = json_file.replace(".json", "")
                    config[key] = json.load(f)
        except Exception as e:
            print(f"Error loading {json_file}: {e}")
    
    return config


class CapitalTycoon:
    """Main game application class."""
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.config = load_config()
        
        # Initialize or load game state
        self.state = self._initialize_state()
        
        # Initialize game ticker
        self.ticker = GameTicker(self.state, self.config)
        
        # Register tick callback for UI updates
        self.ticker.register_tick_callback(self._on_tick)
        
        # UI references
        self.txt_cash = None
        self.txt_net_worth = None
        self.txt_income = None
        self.txt_tick = None
        self.lbl_phase = None
        self.progress_factory = None
        
        # Timer reference
        self.timer = None
    
    def _initialize_state(self) -> GameState:
        """Initialize or load game state."""
        # Try to load autosave
        autosave_path = "saves/autosave.json"
        if os.path.exists(autosave_path):
            state = SaveManager.load_game(autosave_path)
            if state:
                return state
        
        # Create new game state
        state = GameState()
        
        # Apply config settings
        state.tick_rate = self.config.get("tick_rate", 1.0)
        
        return state
    
    def _on_tick(self, summary: dict):
        """Callback after each game tick."""
        # Check for notifications
        if self.state.notifications:
            self._show_notifications()
    
    def _show_notifications(self):
        """Display pending notifications."""
        for notification in self.state.notifications:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text(notification["message"]),
                bgcolor={
                    "info": ft.colors.BLUE,
                    "warning": ft.colors.ORANGE,
                    "error": ft.colors.RED,
                    "success": ft.colors.GREEN,
                }.get(notification.get("type", "info"), ft.colors.BLUE),
            )
            self.page.snack_bar.open = True
        
        self.state.clear_notifications()
    
    def build_ui(self):
        """Build the main UI."""
        self.page.title = "Capital Tycoon"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.padding = 20
        
        # Header with stats
        header = ft.Row([
            ft.Column([
                ft.Text("💰 Cash", size=14, color=ft.colors.GREY_400),
                ft.Text("$10,000", size=24, weight=ft.FontWeight.BOLD, ref=self._set_cash_ref),
            ]),
            ft.Column([
                ft.Text("📊 Net Worth", size=14, color=ft.colors.GREY_400),
                ft.Text("$10,000", size=24, weight=ft.FontWeight.BOLD, ref=self._set_net_worth_ref),
            ]),
            ft.Column([
                ft.Text("📈 Income/tick", size=14, color=ft.colors.GREY_400),
                ft.Text("$0", size=24, weight=ft.FontWeight.BOLD, ref=self._set_income_ref),
            ]),
            ft.Column([
                ft.Text("⏱️ Tick", size=14, color=ft.colors.GREY_400),
                ft.Text("0", size=24, weight=ft.FontWeight.BOLD, ref=self._set_tick_ref),
            ]),
            ft.Column([
                ft.Text("🌍 Phase", size=14, color=ft.colors.GREY_400),
                ft.Text("Normal", size=24, weight=ft.FontWeight.BOLD, ref=self._set_phase_ref),
            ]),
        ], alignment=ft.MainAxisAlignment.SPACE_AROUND)
        
        # Control buttons
        controls = ft.Row([
            ft.ElevatedButton("▶️ Start", on_click=self._start_game, ref=self._set_start_btn_ref),
            ft.ElevatedButton("⏸️ Pause", on_click=self._pause_game, disabled=True, ref=self._set_pause_btn_ref),
            ft.ElevatedButton("💾 Save", on_click=self._save_game),
            ft.ElevatedButton("📂 Load", on_click=self._load_game),
            ft.ElevatedButton("🔄 Prestige", on_click=self._prestige, disabled=True),
        ], alignment=ft.MainAxisAlignment.CENTER)
        
        # Main content area (placeholder for now)
        content = ft.Container(
            content=ft.Column([
                ft.Text("Production & Factory management coming soon...", size=18),
                ft.Text("Market & Trading coming soon...", size=18),
                ft.Text("Finance & Loans coming soon...", size=18),
            ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=20,
        )
        
        # Layout
        self.page.add(
            header,
            ft.Divider(),
            controls,
            ft.Divider(),
            content,
        )
        
        # Update UI with current state
        self._update_ui()
    
    # Reference setters for UI elements
    def _set_cash_ref(self, ref):
        self.txt_cash = ref
    
    def _set_net_worth_ref(self, ref):
        self.txt_net_worth = ref
    
    def _set_income_ref(self, ref):
        self.txt_income = ref
    
    def _set_tick_ref(self, ref):
        self.txt_tick = ref
    
    def _set_phase_ref(self, ref):
        self.lbl_phase = ref
    
    def _set_start_btn_ref(self, ref):
        self.btn_start = ref
    
    def _set_pause_btn_ref(self, ref):
        self.btn_pause = ref
    
    def _update_ui(self):
        """Update UI with current game state."""
        snapshot = self.ticker.get_state_snapshot()
        
        if self.txt_cash:
            self.txt_cash.value = f"${snapshot['cash']:,.2f}"
        
        if self.txt_net_worth:
            self.txt_net_worth.value = f"${snapshot['net_worth']:,.2f}"
        
        if self.txt_income:
            income = snapshot['income_per_tick']
            sign = "+" if income >= 0 else ""
            self.txt_income.value = f"{sign}${income:,.2f}/tick"
        
        if self.txt_tick:
            self.txt_tick.value = str(snapshot['tick'])
        
        if self.lbl_phase:
            phase_colors = {
                "normal": ft.colors.BLUE,
                "boom": ft.colors.GREEN,
                "recession": ft.colors.ORANGE,
                "crisis": ft.colors.RED,
            }
            self.lbl_phase.value = snapshot['economic_phase'].title()
            self.lbl_phase.color = phase_colors.get(snapshot['economic_phase'], ft.colors.WHITE)
        
        self.page.update()
    
    def _start_game(self, e):
        """Start the game loop."""
        self.state.paused = False
        self.btn_start.disabled = True
        self.btn_pause.disabled = False
        
        # Start timer for game loop
        self.timer = ft.Timer(
            interval=self.state.tick_rate / self.state.game_speed,
            callback=self._game_loop,
        )
        
        self.page.update()
    
    def _pause_game(self, e):
        """Pause the game."""
        self.state.paused = True
        self.btn_start.disabled = False
        self.btn_pause.disabled = True
        
        if self.timer:
            self.timer.cancel()
        
        self.page.update()
    
    def _game_loop(self, e):
        """Main game loop callback."""
        self.ticker.tick()
        self._update_ui()
    
    def _save_game(self, e):
        """Save the game."""
        success = SaveManager.autosave(self.state)
        
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text("✅ Game saved!" if success else "❌ Save failed!"),
            bgcolor=ft.colors.GREEN if success else ft.colors.RED,
        )
        self.page.snack_bar.open = True
        self.page.update()
    
    def _load_game(self, e):
        """Load a saved game."""
        state = SaveManager.load_game("saves/autosave.json")
        
        if state:
            self.state = state
            self.ticker = GameTicker(self.state, self.config)
            self.ticker.register_tick_callback(self._on_tick)
            self._update_ui()
            
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("✅ Game loaded!"),
                bgcolor=ft.colors.GREEN,
            )
        else:
            self.page.snack_bar = ft.SnackBar(
                content=ft.Text("❌ No save found!"),
                bgcolor=ft.colors.RED,
            )
        
        self.page.snack_bar.open = True
        self.page.update()
    
    def _prestige(self, e):
        """Handle prestige action."""
        # Placeholder - full implementation would show prestige screen
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text("Prestige system coming soon!"),
            bgcolor=ft.colors.BLUE,
        )
        self.page.snack_bar.open = True
        self.page.update()


def main(page: ft.Page):
    """Flet app entry point."""
    app = CapitalTycoon(page)
    app.build_ui()


if __name__ == "__main__":
    ft.app(target=main)
