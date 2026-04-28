"""Dashboard view - Main overview with key stats and indicators."""

import flet as ft
from typing import Dict, Any, Optional
from .widgets import (
    format_currency,
    format_number,
    format_percent,
    create_stat_row,
    create_badge,
    create_section_header,
    create_card,
    create_status_box,
)


class DashboardView:
    """Main dashboard showing game overview."""
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.refs = {}
        
        # Key stat refs for direct updates
        self.cash_ref = ft.Ref()
        self.net_worth_ref = ft.Ref()
        self.income_ref = ft.Ref()
        self.production_ref = ft.Ref()
        self.market_share_ref = ft.Ref()
        self.inflation_ref = ft.Ref()
        self.phase_ref = ft.Ref()
        
        self._build()
    
    def _build(self):
        """Build the dashboard layout."""
        # Header stats row
        self.header_stats = ft.Row(
            [
                self._create_stat_card(
                    "Cash",
                    "$0",
                    ft.icons.ACCOUNT_BALANCE,
                    ft.colors.GREEN,
                    self.cash_ref,
                ),
                self._create_stat_card(
                    "Net Worth",
                    "$0",
                    ft.icons.TRENDING_UP,
                    ft.colors.BLUE,
                    self.net_worth_ref,
                ),
                self._create_stat_card(
                    "Income/Tick",
                    "$0",
                    ft.icons.MONETIZATION_ON,
                    ft.colors.AMBER,
                    self.income_ref,
                ),
                self._create_stat_card(
                    "Production",
                    "0",
                    ft.icons.FACTORY,
                    ft.colors.PURPLE,
                    self.production_ref,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            wrap=True,
        )
        
        # Secondary stats
        self.secondary_stats = ft.Row(
            [
                self._create_mini_stat(
                    "Market Share",
                    "0%",
                    ft.icons.PIE_CHART,
                    self.market_share_ref,
                ),
                self._create_mini_stat(
                    "Inflation",
                    "0.2%",
                    ft.icons.TRENDING_DOWN,
                    self.inflation_ref,
                ),
                self._create_phase_indicator(self.phase_ref),
            ],
            alignment=ft.MainAxisAlignment.SPACE_EVENLY,
            wrap=True,
        )
        
        # Quick actions
        self.quick_actions = ft.Row(
            [
                ft.ElevatedButton("Pause/Resume", icon=ft.icons.PLAY_ARROW, on_click=self._on_pause),
                ft.ElevatedButton("Save Game", icon=ft.icons.SAVE, on_click=self._on_save),
                ft.ElevatedButton("Settings", icon=ft.icons.SETTINGS, on_click=self._on_settings),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        )
        
        # Status alerts area
        self.alerts_container = ft.Column([], spacing=8)
        
        # Main content
        self.content = ft.Column(
            [
                ft.Text("Capital Tycoon", size=28, weight=ft.FontWeight.BOLD),
                ft.Divider(),
                self.header_stats,
                self.secondary_stats,
                ft.Divider(),
                self.quick_actions,
                ft.Container(height=20),
                self.alerts_container,
            ],
            spacing=16,
            expand=True,
        )
    
    def _create_stat_card(
        self,
        label: str,
        value: str,
        icon: str,
        color: str,
        ref: ft.Ref = None,
    ) -> ft.Card:
        """Create a stat card."""
        return ft.Card(
            content=ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(icon, size=32, color=color),
                        ft.Column(
                            [
                                ft.Text(label, size=12, color=ft.colors.GREY_600),
                                ft.Text(value, size=20, weight=ft.FontWeight.BOLD, ref=ref),
                            ],
                            spacing=4,
                        ),
                    ],
                    spacing=12,
                ),
                padding=ft.padding.all(16),
            ),
            elevation=2,
        )
    
    def _create_mini_stat(
        self,
        label: str,
        value: str,
        icon: str,
        ref: ft.Ref = None,
    ) -> ft.Container:
        """Create a smaller stat display."""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(icon, size=20, color=ft.colors.GREY_600),
                    ft.Column(
                        [
                            ft.Text(label, size=11, color=ft.colors.GREY_500),
                            ft.Text(value, size=14, weight=ft.FontWeight.BOLD, ref=ref),
                        ],
                        spacing=2,
                    ),
                ],
                spacing=8,
            ),
            padding=ft.padding.all(12),
            border_radius=8,
            bgcolor=ft.colors.GREY_50,
        )
    
    def _create_phase_indicator(self, ref: ft.Ref = None) -> ft.Container:
        """Create economic phase indicator."""
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.icons.GLOBE, size=20),
                    ft.Column(
                        [
                            ft.Text("Economy", size=11, color=ft.colors.GREY_500),
                            ft.Text("Normal", size=14, weight=ft.FontWeight.BOLD, ref=ref),
                        ],
                        spacing=2,
                    ),
                ],
                spacing=8,
            ),
            padding=ft.padding.all(12),
            border_radius=8,
            bgcolor=ft.colors.BLUE_50,
        )
    
    def update(self, state: Dict[str, Any]):
        """Update dashboard with current state."""
        run_state = state.get("run", {})
        
        # Update cash
        cash_ref = self.cash_ref.current
        if cash_ref:
            cash_ref.value = format_currency(run_state.get("cash", 0))
        
        # Update net worth
        net_worth_ref = self.net_worth_ref.current
        if net_worth_ref:
            net_worth = run_state.get("cash", 0)
            # Add asset values
            for asset in run_state.get("portfolio", {}).values():
                net_worth += asset.get("quantity", 0) * asset.get("current_price", 0)
            net_worth_ref.value = format_currency(net_worth)
        
        # Update income (rough estimate)
        income_ref = self.income_ref.current
        if income_ref:
            total_sales = run_state.get("total_sales", 0)
            ticks = max(1, run_state.get("ticks_played", 1))
            income_per_tick = total_sales / ticks
            income_ref.value = format_currency(income_per_tick)
        
        # Update production
        production_ref = self.production_ref.current
        if production_ref:
            production_ref.value = format_number(run_state.get("total_production", 0))
        
        # Update market share
        share_ref = self.market_share_ref.current
        if share_ref:
            share_ref.value = format_percent(run_state.get("market_share", 0))
        
        # Update inflation
        inflation_ref = self.inflation_ref.current
        if inflation_ref:
            inflation_ref.value = format_percent(state.get("inflation_rate", 0.002))
        
        # Update economic phase
        phase_ref = self.phase_ref.current
        if phase_ref:
            phase = state.get("economic_phase", "normal")
            phase_colors = {
                "normal": ("Normal", ft.colors.BLUE),
                "boom": ("Boom 📈", ft.colors.GREEN),
                "recession": ("Recession 📉", ft.colors.AMBER),
                "crisis": ("Crisis ⚠️", ft.colors.RED),
            }
            phase_text, phase_color = phase_colors.get(phase, ("Normal", ft.colors.BLUE))
            phase_ref.value = phase_text
    
    def show_alert(self, status: str, title: str, message: str):
        """Show a status alert."""
        alert = create_status_box(status, title, message)
        self.alerts_container.controls.insert(0, alert)
        
        # Keep only last 3 alerts
        if len(self.alerts_container.controls) > 3:
            self.alerts_container.controls = self.alerts_container.controls[:3]
        
        self.page.update()
    
    def clear_alerts(self):
        """Clear all alerts."""
        self.alerts_container.controls.clear()
        self.page.update()
    
    def _on_pause(self, e):
        """Handle pause/resume button click."""
        # This will be handled by the main app controller
        pass
    
    def _on_save(self, e):
        """Handle save button click."""
        # This will be handled by the main app controller
        pass
    
    def _on_settings(self, e):
        """Handle settings button click."""
        # This will be handled by the main app controller
        pass
    
    def get_view(self) -> ft.Column:
        """Return the main view."""
        return self.content
