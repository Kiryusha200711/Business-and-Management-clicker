"""Market view - Stock market with charts and trading controls."""

import flet as ft
from typing import Dict, Any, List, Optional, Callable
from .widgets import (
    format_currency,
    format_number,
    format_percent,
    create_card,
    create_button,
    create_badge,
    create_section_header,
    create_empty_state,
)


class MarketView:
    """View for stock market and trading."""
    
    def __init__(self, page: ft.Page, on_action: Callable = None):
        self.page = page
        self.on_action = on_action
        self.asset_refs: Dict[str, Dict[str, ft.Ref]] = {}
        self.selected_asset: Optional[str] = None
        
        # Chart data storage
        self.chart_data: Dict[str, List[ft.LineChartData]] = {}
        
        self._build()
    
    def _build(self):
        """Build the market view layout."""
        # Header
        self.header = ft.Row(
            [
                ft.Text("Market", size=24, weight=ft.FontWeight.BOLD),
                ft.Container(width=None),
                ft.ElevatedButton(
                    "Refresh Prices",
                    icon=ft.icons.REFRESH,
                    on_click=self._on_refresh,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        
        # Main chart area
        self.chart_container = ft.Container(
            content=ft.Column([
                ft.Text("Select an asset to view chart", color=ft.colors.GREY_600),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=ft.padding.all(16),
            border_radius=8,
            bgcolor=ft.colors.GREY_50,
            height=300,
        )
        
        # Asset list
        self.asset_list = ft.Column([], spacing=8)
        
        # Trading panel (hidden by default)
        self.trading_panel = ft.Column([], spacing=12)
        
        # Two-column layout
        self.main_content = ft.Row(
            [
                # Left column - Asset list
                ft.Container(
                    content=ft.Column([
                        ft.Text("Assets", size=18, weight=ft.FontWeight.BOLD),
                        ft.Divider(),
                        self.asset_list,
                    ], spacing=8),
                    width=300,
                    padding=ft.padding.all(16),
                ),
                
                # Right column - Chart and trading
                ft.Container(
                    content=ft.Column([
                        self.chart_container,
                        ft.Divider(),
                        ft.Text("Trading", size=18, weight=ft.FontWeight.BOLD),
                        self.trading_panel,
                    ], spacing=16),
                    expand=True,
                    padding=ft.padding.all(16),
                ),
            ],
            spacing=16,
            expand=True,
        )
        
        self.content = ft.Column(
            [
                self.header,
                ft.Divider(),
                self.main_content,
            ],
            expand=True,
            spacing=16,
        )
    
    def update(self, state: Dict[str, Any]):
        """Update market view with current state."""
        portfolio = state.get("run", {}).get("portfolio", {})
        
        if not portfolio:
            # Show empty state
            self.asset_list.controls.clear()
            self.asset_list.controls.append(
                create_empty_state(
                    ft.icons.TRENDING_UP,
                    "No Assets",
                    "Assets will appear here when available",
                )
            )
            self.page.update()
            return
        
        # Update or create asset entries
        current_symbols = set(portfolio.keys())
        
        # Remove deleted assets
        for symbol in list(self.asset_refs.keys()):
            if symbol not in current_symbols:
                self._remove_asset_entry(symbol)
        
        # Update or create asset entries
        for symbol, asset_data in portfolio.items():
            self._update_or_create_asset_entry(symbol, asset_data)
        
        # Update chart if asset selected
        if self.selected_asset and self.selected_asset in portfolio:
            self._update_chart(self.selected_asset, portfolio[self.selected_asset])
        
        self.page.update()
    
    def _update_or_create_asset_entry(self, symbol: str, asset_data: Dict[str, Any]):
        """Update existing asset entry or create new one."""
        name = asset_data.get("name", symbol)
        current_price = asset_data.get("current_price", 0)
        base_price = asset_data.get("base_price", current_price)
        quantity = asset_data.get("quantity", 0)
        purchase_price = asset_data.get("purchase_price", 0)
        asset_type = asset_data.get("asset_type", "stock")
        
        # Calculate change
        price_change = ((current_price - base_price) / base_price * 100) if base_price > 0 else 0
        pnl = (current_price - purchase_price) * quantity if quantity > 0 else 0
        
        # Create refs if not exists
        if symbol not in self.asset_refs:
            self.asset_refs[symbol] = {
                "price": ft.Ref(),
                "change": ft.Ref(),
                "quantity": ft.Ref(),
                "pnl": ft.Ref(),
            }
            
            # Create asset card
            card = self._create_asset_card(symbol, name, asset_type, price_change >= 0)
            self.asset_list.controls.append(card)
        
        # Update refs
        refs = self.asset_refs[symbol]
        
        if refs["price"].current:
            refs["price"].current.value = format_currency(current_price)
        
        if refs["change"].current:
            refs["change"].current.value = format_percent(price_change / 100)
            refs["change"].current.color = ft.colors.GREEN if price_change >= 0 else ft.colors.RED
        
        if refs["quantity"].current:
            refs["quantity"].current.value = f"{format_number(quantity)} shares"
        
        if refs["pnl"].current:
            refs["pnl"].current.value = format_currency(pnl)
            refs["pnl"].current.color = ft.colors.GREEN if pnl >= 0 else ft.colors.RED
    
    def _create_asset_card(self, symbol: str, name: str, asset_type: str, is_positive: bool) -> ft.Card:
        """Create an asset card."""
        refs = self.asset_refs[symbol]
        
        type_colors = {
            "stock": ft.colors.BLUE,
            "bond": ft.colors.GREEN,
            "crypto": ft.colors.AMBER,
            "real_estate": ft.colors.PURPLE,
        }
        type_color = type_colors.get(asset_type, ft.colors.GREY)
        
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    # Header
                    ft.Row([
                        ft.Icon(
                            self._get_type_icon(asset_type),
                            color=type_color,
                        ),
                        ft.Column([
                            ft.Text(name, size=14, weight=ft.FontWeight.BOLD),
                            ft.Text(symbol, size=11, color=ft.colors.GREY_600),
                        ], spacing=2),
                        ft.Container(width=None),
                        ft.Badge(
                            label=asset_type.upper(),
                            bgcolor=type_color,
                        ),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    
                    ft.Divider(),
                    
                    # Price and change
                    ft.Row([
                        ft.Column([
                            ft.Text("Price:", size=11, color=ft.colors.GREY_600),
                            ft.Text(ref=refs["price"], size=16, weight=ft.FontWeight.BOLD),
                        ]),
                        ft.Container(width=20),
                        ft.Column([
                            ft.Text("Change:", size=11, color=ft.colors.GREY_600),
                            ft.Text(ref=refs["change"], size=16, weight=ft.FontWeight.BOLD),
                        ]),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    
                    # Holdings
                    ft.Row([
                        ft.Column([
                            ft.Text("Owned:", size=11, color=ft.colors.GREY_600),
                            ft.Text(ref=refs["quantity"], size=12),
                        ]),
                        ft.Container(width=None),
                        ft.Column([
                            ft.Text("P/L:", size=11, color=ft.colors.GREY_600),
                            ft.Text(ref=refs["pnl"], size=12),
                        ], horizontal_alignment=ft.CrossAxisAlignment.END),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    
                    # Select button
                    ft.ElevatedButton(
                        "Trade",
                        icon=ft.icons.SWAP_HORIZ,
                        on_click=lambda e, s=symbol: self._on_select_asset(s),
                        width=None,
                    ),
                ], spacing=8),
                padding=ft.padding.all(12),
            ),
            elevation=1,
        )
    
    def _get_type_icon(self, asset_type: str) -> str:
        """Get icon for asset type."""
        icons = {
            "stock": ft.icons.TRENDING_UP,
            "bond": ft.icons.ACCOUNT_BALANCE,
            "crypto": ft.icons.CURRENCY_BITCOIN,
            "real_estate": ft.icons.HOME,
        }
        return icons.get(asset_type, ft.icons.STAR)
    
    def _remove_asset_entry(self, symbol: str):
        """Remove an asset entry."""
        if symbol in self.asset_refs:
            del self.asset_refs[symbol]
    
    def _on_select_asset(self, symbol: str):
        """Handle asset selection."""
        self.selected_asset = symbol
        self._show_trading_panel(symbol)
        
        if self.on_action:
            self.on_action("select_asset", symbol)
    
    def _show_trading_panel(self, symbol: str):
        """Show trading panel for selected asset."""
        self.trading_panel.controls.clear()
        
        self.trading_panel.controls.extend([
            ft.Text(f"Trading {symbol}", size=16, weight=ft.FontWeight.BOLD),
            ft.TextField(
                label="Quantity",
                keyboard_type=ft.KeyboardType.NUMBER,
                width=200,
            ),
            ft.Row([
                ft.ElevatedButton(
                    "Buy",
                    icon=ft.icons.ADD,
                    style=ft.ButtonStyle(bgcolor=ft.colors.GREEN),
                    on_click=lambda e: self._on_trade(symbol, "buy"),
                ),
                ft.ElevatedButton(
                    "Sell",
                    icon=ft.icons.REMOVE,
                    style=ft.ButtonStyle(bgcolor=ft.colors.RED),
                    on_click=lambda e: self._on_trade(symbol, "sell"),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_EVENLY),
        ])
    
    def _update_chart(self, symbol: str, asset_data: Dict[str, Any]):
        """Update chart for selected asset."""
        history = asset_data.get("history", [])
        
        if len(history) < 2:
            self.chart_container.content = ft.Column([
                ft.Text("Not enough data for chart", color=ft.colors.GREY_600),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            return
        
        # Create line chart
        data_points = [
            ft.LineChartData(
                x=i,
                y=price,
            )
            for i, price in enumerate(history)
        ]
        
        # Determine color based on trend
        if len(history) >= 2:
            is_positive = history[-1] >= history[0]
            line_color = ft.colors.GREEN if is_positive else ft.colors.RED
        else:
            line_color = ft.colors.BLUE
        
        self.chart_container.content = ft.LineChart(
            data_series=[
                ft.LineChartData(
                    data_points=data_points,
                    stroke_width=2,
                    color=line_color,
                    curved=False,
                ),
            ],
            horizontal_grid_lines=ft.ChartGridLines(
                color=ft.colors.GREY_300,
                width=1,
                dash_pattern=[5, 5],
            ),
            vertical_grid_lines=ft.ChartGridLines(
                color=ft.colors.GREY_300,
                width=1,
                dash_pattern=[5, 5],
            ),
            minX=0,
            maxX=len(history) - 1,
            tooltip_bgcolor=ft.colors.with_opacity(0.8, ft.colors.BLACK),
        )
    
    def _on_trade(self, symbol: str, action: str):
        """Handle trade action."""
        if self.on_action:
            self.on_action("trade", symbol, action)
    
    def _on_refresh(self, e):
        """Handle refresh button click."""
        if self.on_action:
            self.on_action("refresh")
    
    def get_view(self) -> ft.Column:
        """Return the main view."""
        return self.content
