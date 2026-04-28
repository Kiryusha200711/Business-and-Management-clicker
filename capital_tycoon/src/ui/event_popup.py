"""Event popup - Modal dialogs for game events."""

import flet as ft
from typing import Dict, Any, Optional, Callable, List


class EventPopup:
    """Modal popup for displaying and handling game events."""
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.on_action: Optional[Callable] = None
        self.current_event: Optional[Dict] = None
    
    def show_event(self, event_data: Dict[str, Any], on_action: Callable = None):
        """Show an event popup."""
        self.current_event = event_data
        self.on_action = on_action
        
        event_id = event_data.get("id", "unknown")
        event_name = event_data.get("name", "Event")
        description = event_data.get("description", event_data.get("message", ""))
        effects = event_data.get("effects", {})
        
        # Build effects list
        effects_list = []
        for key, value in effects.items():
            if isinstance(value, (int, float)):
                if value > 0:
                    effects_list.append(f"✓ +{value} {key.replace('_', ' ')}")
                else:
                    effects_list.append(f"✗ {value} {key.replace('_', ' ')}")
            elif isinstance(value, bool):
                effects_list.append(f"{'✓' if value else '✗'} {key.replace('_', ' ')}")
        
        # Build dialog actions based on event type
        actions = self._build_actions(event_id, effects)
        
        dialog = ft.AlertDialog(
            title=ft.Text(event_name, size=20, weight=ft.FontWeight.BOLD),
            content=ft.Column([
                ft.Text(description, size=14),
                ft.Divider() if effects_list else ft.Container(),
                ft.Column([
                    ft.Text("Effects:", weight=ft.FontWeight.BOLD, size=14),
                    *[ft.Text(effect, size=13) for effect in effects_list]
                ], spacing=4) if effects_list else ft.Container(),
            ], spacing=16),
            actions=actions,
            modal=True,
            open=True,
        )
        
        self.page.dialog = dialog
        self.page.update()
    
    def _build_actions(self, event_id: str, effects: Dict) -> List[ft.Control]:
        """Build appropriate action buttons for the event."""
        actions = []
        
        # Default close button
        actions.append(ft.TextButton("Close", on_click=self._on_close))
        
        # Special event types with custom actions
        if event_id == "economic_boom":
            actions.insert(0, ft.FilledButton(
                "Invest Heavily",
                on_click=lambda e: self._on_action("invest_heavy"),
            ))
        elif event_id == "market_crash":
            actions.insert(0, ft.FilledButton(
                "Buy Stocks",
                style=ft.ButtonStyle(bgcolor=ft.colors.GREEN),
                on_click=lambda e: self._on_action("buy_stocks"),
            ))
            actions.insert(1, ft.OutlinedButton(
                "Sell Everything",
                style=ft.ButtonStyle(bgcolor=ft.colors.RED),
                on_click=lambda e: self._on_action("sell_all"),
            ))
        elif event_id == "tech_breakthrough":
            actions.insert(0, ft.FilledButton(
                "Adopt Technology",
                on_click=lambda e: self._on_action("adopt_tech"),
            ))
        elif event_id == "labor_strike":
            actions.insert(0, ft.FilledButton(
                "Negotiate",
                on_click=lambda e: self._on_action("negotiate"),
            ))
            actions.insert(1, ft.OutlinedButton(
                "Wait It Out",
                on_click=lambda e: self._on_action("wait"),
            ))
        elif event_id == "competitor_bankruptcy":
            actions.insert(0, ft.FilledButton(
                "Acquire Assets",
                on_click=lambda e: self._on_action("acquire"),
            ))
        elif event_id == "regulatory_fine":
            actions.append(ft.TextButton(
                "Appeal",
                on_click=lambda e: self._on_action("appeal"),
            ))
        
        return actions
    
    def _on_close(self, e):
        """Handle close button click."""
        self.close()
    
    def _on_action(self, action: str):
        """Handle custom action button click."""
        self.close()
        if self.on_action:
            self.on_action(action, self.current_event)
    
    def close(self):
        """Close the popup."""
        self.page.dialog = None
        self.current_event = None
        self.page.update()
    
    def show_notification(self, message: str, duration: int = 3):
        """Show a simple notification snackbar."""
        snackbar = ft.SnackBar(
            content=ft.Text(message),
            duration=duration * 1000,
            behavior=ft.SnackBarBehavior.FLOATING,
        )
        self.page.snack_bar = snackbar
        self.page.update()
    
    def show_confirmation(
        self,
        title: str,
        message: str,
        confirm_text: str = "Confirm",
        cancel_text: str = "Cancel",
        on_confirm: Callable = None,
        on_cancel: Callable = None,
    ):
        """Show a confirmation dialog."""
        dialog = ft.AlertDialog(
            title=ft.Text(title),
            content=ft.Text(message),
            actions=[
                ft.TextButton(cancel_text, on_click=lambda e: self._close_confirmation(on_cancel)),
                ft.FilledButton(confirm_text, on_click=lambda e: self._close_confirmation(on_confirm)),
            ],
            modal=True,
            open=True,
        )
        
        self.page.dialog = dialog
        self.page.update()
    
    def _close_confirmation(self, callback: Callable = None):
        """Close confirmation dialog and call callback."""
        self.page.dialog = None
        self.page.update()
        if callback:
            callback()
    
    def show_error(self, title: str, message: str):
        """Show an error dialog."""
        dialog = ft.AlertDialog(
            title=ft.Text(title, color=ft.colors.RED),
            content=ft.Column([
                ft.Icon(ft.icons.ERROR, color=ft.colors.RED, size=48),
                ft.Text(message),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            actions=[ft.TextButton("OK", on_click=self._on_close)],
            modal=True,
            open=True,
        )
        
        self.page.dialog = dialog
        self.page.update()
    
    def show_prestige_dialog(
        self,
        prestige_points: float,
        current_wealth: float,
        on_prestige: Callable = None,
        on_cancel: Callable = None,
    ):
        """Show prestige reset confirmation dialog."""
        dialog = ft.AlertDialog(
            title=ft.Text("⚡ Prestige Reset", size=22, weight=ft.FontWeight.BOLD),
            content=ft.Column([
                ft.Text(
                    "Are you sure you want to reset your progress?",
                    size=14,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Divider(),
                ft.Text(
                    "You will lose:\n• All factories\n• Cash and resources\n• Market assets\n• Current research",
                    size=13,
                ),
                ft.Container(height=10),
                ft.Text(
                    "You will keep:\n• Prestige Points\n• Permanent unlocks\n• Achievements",
                    size=13,
                ),
                ft.Divider(),
                ft.Container(
                    content=ft.Column([
                        ft.Text(
                            f"Prestige Points Earned: {prestige_points:.1f}",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=ft.colors.PURPLE,
                        ),
                        ft.Text(
                            f"Current Wealth: ${current_wealth:,.0f}",
                            size=14,
                        ),
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                    bgcolor=ft.colors.PURPLE_50,
                    padding=ft.padding.all(16),
                    border_radius=8,
                ),
            ], spacing=12),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: self._close_prestige(on_cancel)),
                ft.FilledButton(
                    "⚡ PRESTIGE",
                    style=ft.ButtonStyle(bgcolor=ft.colors.PURPLE),
                    on_click=lambda e: self._close_prestige(on_prestige),
                ),
            ],
            modal=True,
            open=True,
        )
        
        self.page.dialog = dialog
        self.page.update()
    
    def _close_prestige(self, callback: Callable = None):
        """Close prestige dialog and call callback."""
        self.page.dialog = None
        self.page.update()
        if callback:
            callback()
    
    def show_tutorial_step(
        self,
        step_number: int,
        title: str,
        message: str,
        on_next: Callable = None,
        on_skip: Callable = None,
        is_last: bool = False,
    ):
        """Show a tutorial step dialog."""
        actions = [
            ft.TextButton("Skip Tutorial", on_click=lambda e: self._close_tutorial(on_skip)),
        ]
        
        if not is_last:
            actions.append(ft.FilledButton(
                f"Next ({step_number + 1})",
                on_click=lambda e: self._close_tutorial(on_next),
            ))
        else:
            actions.append(ft.FilledButton(
                "Complete Tutorial",
                on_click=lambda e: self._close_tutorial(on_next),
            ))
        
        dialog = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.icons.SCHOOL, color=ft.colors.BLUE),
                ft.Text(f"Step {step_number}: {title}"),
            ]),
            content=ft.Text(message, size=14),
            actions=actions,
            modal=True,
            open=True,
        )
        
        self.page.dialog = dialog
        self.page.update()
    
    def _close_tutorial(self, callback: Callable = None):
        """Close tutorial dialog and call callback."""
        self.page.dialog = None
        self.page.update()
        if callback:
            callback()
