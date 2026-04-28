"""Production view - Factory cards with progress bars and controls."""

import flet as ft
from typing import Dict, Any, List, Optional, Callable
from .widgets import (
    format_number,
    create_card,
    create_progress_bar,
    create_button,
    create_badge,
    create_section_header,
    create_empty_state,
    create_icon_button,
)


class ProductionView:
    """View for managing factories and production chains."""
    
    def __init__(self, page: ft.Page, on_action: Callable = None):
        self.page = page
        self.on_action = on_action  # Callback for user actions
        self.factory_refs: Dict[str, Dict[str, ft.Ref]] = {}
        
        self._build()
    
    def _build(self):
        """Build the production view layout."""
        # Header with actions
        self.header = ft.Row(
            [
                ft.Text("Production", size=24, weight=ft.FontWeight.BOLD),
                ft.Container(width=None),  # Spacer
                ft.ElevatedButton(
                    "New Factory",
                    icon=ft.icons.ADD,
                    on_click=self._on_new_factory,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        
        # Filter tabs
        self.filter_tabs = ft.Tabs(
            selected_index=0,
            tabs=[
                ft.Tab(text="All"),
                ft.Tab(text="Active"),
                ft.Tab(text="Inactive"),
                ft.Tab(text="Bottlenecks"),
            ],
            on_change=self._on_filter_change,
        )
        
        # Factory grid container
        self.factory_grid = ft.Row(wrap=True, spacing=16, run_spacing=16)
        
        # Empty state (shown when no factories)
        self.empty_state = create_empty_state(
            ft.icons.FACTORY,
            "No Factories Yet",
            "Click 'New Factory' to start production",
        )
        
        # Main content
        self.content = ft.Column(
            [
                self.header,
                self.filter_tabs,
                ft.Divider(),
                ft.Container(
                    content=self.factory_grid,
                    expand=True,
                ),
            ],
            expand=True,
            spacing=16,
        )
        
        self._show_empty_state(True)
    
    def _show_empty_state(self, show: bool):
        """Show or hide empty state."""
        if show:
            if self.empty_state not in self.factory_grid.controls:
                self.factory_grid.controls.clear()
                self.factory_grid.controls.append(self.empty_state)
        else:
            if self.empty_state in self.factory_grid.controls:
                self.factory_grid.controls.remove(self.empty_state)
    
    def update(self, state: Dict[str, Any]):
        """Update production view with current state."""
        factories = state.get("run", {}).get("factories", {})
        resources = state.get("run", {}).get("resources", {})
        
        if not factories:
            self._show_empty_state(True)
            self.page.update()
            return
        
        self._show_empty_state(False)
        
        # Track existing factory IDs
        current_ids = set(factories.keys())
        
        # Remove deleted factories
        for factory_id in list(self.factory_refs.keys()):
            if factory_id not in current_ids:
                self._remove_factory_card(factory_id)
        
        # Update or create factory cards
        for factory_id, factory_data in factories.items():
            self._update_or_create_factory_card(factory_id, factory_data, resources)
        
        self.page.update()
    
    def _update_or_create_factory_card(
        self,
        factory_id: str,
        factory_data: Dict[str, Any],
        resources: Dict[str, Any],
    ):
        """Update existing factory card or create new one."""
        recipe_id = factory_data.get("recipe_id", "")
        level = factory_data.get("level", 1)
        efficiency = factory_data.get("efficiency", 1.0)
        workers = factory_data.get("workers", 0)
        max_workers = level * 10
        is_active = factory_data.get("is_active", False)
        progress = factory_data.get("progress", 0.0)
        cycle_time = factory_data.get("cycle_time", 10.0)
        
        # Get recipe info
        inputs = factory_data.get("inputs", {})
        outputs = factory_data.get("outputs", {})
        recipe_name = factory_data.get("recipe_name", recipe_id)
        
        # Check bottlenecks
        can_produce = factory_data.get("can_produce", True)
        missing_inputs = factory_data.get("missing_inputs", [])
        
        # Create refs for this factory if not exists
        if factory_id not in self.factory_refs:
            self.factory_refs[factory_id] = {
                "progress": ft.Ref(),
                "status": ft.Ref(),
                "workers": ft.Ref(),
                "efficiency": ft.Ref(),
                "active_indicator": ft.Ref(),
            }
            
            # Create new card
            card = self._create_factory_card(
                factory_id,
                recipe_name,
                level,
                is_active,
                can_produce,
            )
            self.factory_grid.controls.append(card)
        
        # Update refs
        refs = self.factory_refs[factory_id]
        
        if refs["progress"].current:
            refs["progress"].current.value = progress
        
        if refs["status"].current:
            if not can_produce:
                refs["status"].current.value = f"⛔ Missing: {', '.join(missing_inputs)}"
                refs["status"].current.color = ft.colors.RED
            elif is_active:
                refs["status"].current.value = "✓ Running"
                refs["status"].current.color = ft.colors.GREEN
            else:
                refs["status"].current.value = "⏸ Inactive"
                refs["status"].current.color = ft.colors.GREY
        
        if refs["workers"].current:
            refs["workers"].current.value = f"{workers}/{max_workers} workers"
        
        if refs["efficiency"].current:
            refs["efficiency"].current.value = f"{efficiency * 100:.0f}% eff."
        
        if refs["active_indicator"].current:
            refs["active_indicator"].current.icon = (
                ft.icons.CHECK_CIRCLE if is_active else ft.icons.PAUSE_CIRCLE
            )
            refs["active_indicator"].current.icon_color = (
                ft.colors.GREEN if is_active else ft.colors.GREY
            )
    
    def _create_factory_card(
        self,
        factory_id: str,
        recipe_name: str,
        level: int,
        is_active: bool,
        can_produce: bool,
    ) -> ft.Card:
        """Create a factory card."""
        refs = self.factory_refs[factory_id]
        
        # Input/output display
        io_display = ft.Column([], spacing=4)
        
        # Content
        content = ft.Column(
            [
                # Header row
                ft.Row(
                    [
                        ft.Icon(ft.icons.FACTORY, size=32, color=ft.colors.BLUE),
                        ft.Column(
                            [
                                ft.Text(recipe_name, size=16, weight=ft.FontWeight.BOLD),
                                ft.Text(f"Level {level}", size=12, color=ft.colors.GREY_600),
                            ],
                            spacing=2,
                        ),
                        ft.Container(width=None),
                        refs["active_indicator"].current if refs["active_indicator"].current 
                        else ft.Icon(
                            ft.icons.CHECK_CIRCLE if is_active else ft.icons.PAUSE_CIRCLE,
                            color=ft.colors.GREEN if is_active else ft.colors.GREY,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                
                # Progress bar
                ft.Column([
                    ft.Text("Production Cycle:", size=12),
                    ft.ProgressBar(
                        value=0.0,
                        ref=refs["progress"],
                        color=ft.colors.BLUE if can_produce else ft.colors.RED,
                    ),
                ], spacing=4),
                
                # Status
                ft.Text(
                    "✓ Running" if is_active else "⏸ Inactive",
                    size=12,
                    ref=refs["status"],
                    color=ft.colors.GREEN if is_active else ft.colors.GREY,
                ),
                
                # Stats row
                ft.Row(
                    [
                        ft.Text(refs["workers"].current.value if refs["workers"].current else "0/10 workers", size=12),
                        ft.Container(width=None),
                        ft.Text(refs["efficiency"].current.value if refs["efficiency"].current else "100% eff.", size=12),
                    ],
                    ref=refs["workers"],
                ),
                
                ft.Divider(),
                
                # Actions
                ft.Row(
                    [
                        ft.ElevatedButton(
                            "Toggle",
                            icon=ft.icons.PLAY_ARROW,
                            on_click=lambda e, fid=factory_id: self._on_toggle_factory(fid),
                            width=90,
                        ),
                        ft.ElevatedButton(
                            "Upgrade",
                            icon=ft.icons.UPGRADE,
                            on_click=lambda e, fid=factory_id: self._on_upgrade_factory(fid),
                            width=90,
                        ),
                        ft.IconButton(
                            ft.icons.PEOPLE,
                            tooltip="Assign Workers",
                            on_click=lambda e, fid=factory_id: self._on_assign_workers(fid),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                ),
            ],
            spacing=12,
        )
        
        return ft.Card(
            content=ft.Container(
                content=content,
                padding=ft.padding.all(16),
                width=320,
            ),
            elevation=2,
        )
    
    def _remove_factory_card(self, factory_id: str):
        """Remove a factory card from the grid."""
        # Find and remove the card
        for control in self.factory_grid.controls[:]:
            if isinstance(control, ft.Card):
                # Check if this card belongs to the factory
                # (simplified - in real implementation would need better tracking)
                pass
        
        if factory_id in self.factory_refs:
            del self.factory_refs[factory_id]
    
    def _on_new_factory(self, e):
        """Handle new factory button click."""
        if self.on_action:
            self.on_action("new_factory")
    
    def _on_toggle_factory(self, factory_id: str):
        """Handle toggle factory button click."""
        if self.on_action:
            self.on_action("toggle_factory", factory_id)
    
    def _on_upgrade_factory(self, factory_id: str):
        """Handle upgrade factory button click."""
        if self.on_action:
            self.on_action("upgrade_factory", factory_id)
    
    def _on_assign_workers(self, factory_id: str):
        """Handle assign workers button click."""
        if self.on_action:
            self.on_action("assign_workers", factory_id)
    
    def _on_filter_change(self, e):
        """Handle filter tab change."""
        # Filtering logic would go here
        pass
    
    def get_view(self) -> ft.Column:
        """Return the main view."""
        return self.content
