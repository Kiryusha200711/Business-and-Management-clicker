"""Reusable UI widgets and components."""

import flet as ft
from typing import Optional, Dict, Any, List, Callable
from datetime import datetime


def format_number(num: float) -> str:
    """Format large numbers with K/M/B suffixes."""
    if num >= 1e12:
        return f"{num / 1e12:.2f}T"
    elif num >= 1e9:
        return f"{num / 1e9:.2f}B"
    elif num >= 1e6:
        return f"{num / 1e6:.2f}M"
    elif num >= 1e3:
        return f"{num / 1e3:.2f}K"
    else:
        return f"{num:.2f}"


def format_currency(num: float) -> str:
    """Format number as currency."""
    sign = "-" if num < 0 else ""
    return f"{sign}${format_number(abs(num))}"


def format_percent(num: float) -> str:
    """Format number as percentage."""
    sign = "+" if num > 0 else ""
    return f"{sign}{num * 100:.1f}%"


def create_card(
    content: ft.Control,
    title: str = None,
    subtitle: str = None,
    leading: ft.Control = None,
    actions: List[ft.Control] = None,
    expand: bool = False,
) -> ft.Card:
    """Create a styled card component."""
    content_list = []
    
    if title or subtitle or leading:
        header_content = []
        if leading:
            header_content.append(leading)
        
        text_column = []
        if title:
            text_column.append(ft.Text(title, weight=ft.FontWeight.BOLD, size=16))
        if subtitle:
            text_column.append(ft.Text(subtitle, size=12, color=ft.colors.GREY_600))
        
        if text_column:
            header_content.append(ft.Column(text_column, spacing=2))
        
        if header_content:
            content_list.append(ft.Row(header_content, spacing=10))
    
    content_list.append(content)
    
    if actions:
        content_list.append(ft.Divider())
        content_list.append(ft.Row(actions, alignment=ft.MainAxisAlignment.END))
    
    return ft.Card(
        content=ft.Container(
            content=ft.Column(content_list, spacing=10),
            padding=ft.padding.all(16),
        ),
        elevation=2,
        expand=expand,
    )


def create_progress_bar(value: float, label: str = None, color: str = None) -> ft.Column:
    """Create a progress bar with optional label."""
    value = max(0.0, min(1.0, value))
    
    if color is None:
        if value < 0.3:
            color = ft.colors.RED
        elif value < 0.7:
            color = ft.colors.AMBER
        else:
            color = ft.colors.GREEN
    
    content = [ft.ProgressBar(value=value, color=color, width=None)]
    
    if label:
        content.insert(0, ft.Text(label, size=12))
        content.append(ft.Text(f"{value * 100:.0f}%", size=12, text_align=ft.TextAlign.RIGHT))
    
    return ft.Column(content, spacing=4)


def create_circular_progress(value: float, size: int = 40, stroke: int = 4) -> ft.Stack:
    """Create a circular progress indicator."""
    value = max(0.0, min(1.0, value))
    
    # Background circle
    bg_circle = ft.CircleAvatar(
        radius=size // 2,
        bgcolor=ft.colors.GREY_300,
    )
    
    # Color based on value
    if value < 0.3:
        color = ft.colors.RED
    elif value < 0.7:
        color = ft.colors.AMBER
    else:
        color = ft.colors.GREEN
    
    # Foreground pie (simulated with CircularProgressIndicator)
    fg_progress = ft.CircularProgressIndicator(
        value=value,
        color=color,
        stroke_width=stroke,
    )
    
    # Text in center
    center_text = ft.Text(
        f"{int(value * 100)}%",
        size=12,
        weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER,
    )
    
    return ft.Stack(
        [
            ft.Container(bg_circle, alignment=ft.alignment.center),
            ft.Container(fg_progress, alignment=ft.alignment.center),
            ft.Container(center_text, alignment=ft.alignment.center),
        ],
        width=size,
        height=size,
    )


def create_stat_row(label: str, value: str, icon: str = None, color: str = None) -> ft.Row:
    """Create a row displaying a stat."""
    content = []
    
    if icon:
        content.append(ft.Icon(icon, size=20, color=color))
    
    content.append(ft.Text(label, size=14, weight=ft.FontWeight.W_500))
    content.append(ft.Container(width=None))  # Spacer
    content.append(ft.Text(value, size=14, weight=ft.FontWeight.BOLD, color=color))
    
    return ft.Row(content, alignment=ft.MainAxisAlignment.SPACE_BETWEEN, spacing=10)


def create_badge(text: str, color: str = ft.colors.BLUE, icon: str = None) -> ft.Chip:
    """Create a badge/chip component."""
    return ft.Chip(
        label=ft.Text(text, size=12),
        bgcolor=color,
        label_style=ft.TextStyle(color=ft.colors.WHITE),
        selected=True,
        shape=ft.RoundedRectangleBorder(radius=12),
    )


def create_button(
    text: str,
    on_click: Callable = None,
    icon: str = None,
    disabled: bool = False,
    tooltip: str = None,
    style: str = "elevated",
) -> ft.Control:
    """Create a button with consistent styling."""
    if style == "filled":
        return ft.FilledButton(
            text=text,
            on_click=on_click,
            icon=icon,
            disabled=disabled,
            tooltip=tooltip,
        )
    elif style == "outlined":
        return ft.OutlinedButton(
            text=text,
            on_click=on_click,
            icon=icon,
            disabled=disabled,
            tooltip=tooltip,
        )
    else:
        return ft.ElevatedButton(
            text=text,
            on_click=on_click,
            icon=icon,
            disabled=disabled,
            tooltip=tooltip,
        )


def create_icon_button(
    icon: str,
    on_click: Callable = None,
    tooltip: str = None,
    icon_color: str = None,
    size: int = 24,
) -> ft.IconButton:
    """Create an icon button."""
    return ft.IconButton(
        icon=icon,
        icon_size=size,
        icon_color=icon_color,
        on_click=on_click,
        tooltip=tooltip,
    )


def create_alert_dialog(
    title: str,
    content: str,
    confirm_text: str = "OK",
    cancel_text: str = None,
    on_confirm: Callable = None,
    on_cancel: Callable = None,
) -> ft.AlertDialog:
    """Create a standard alert dialog."""
    actions = [
        ft.TextButton(cancel_text, on_click=on_cancel) if cancel_text else None,
        ft.TextButton(confirm_text, on_click=on_confirm),
    ]
    actions = [a for a in actions if a is not None]
    
    return ft.AlertDialog(
        title=ft.Text(title),
        content=ft.Text(content),
        actions=actions,
        modal=True,
    )


def create_snackbar(message: str, duration: int = 3, action_label: str = None) -> ft.SnackBar:
    """Create a snackbar notification."""
    return ft.SnackBar(
        content=ft.Text(message),
        duration=duration * 1000,
        action=ft.SnackBarAction(action_label, lambda _: None) if action_label else None,
    )


def create_divider(color: str = None, height: int = 1) -> ft.Divider:
    """Create a styled divider."""
    return ft.Divider(color=color, height=height, thickness=height)


def create_section_header(title: str, subtitle: str = None, actions: List[ft.Control] = None) -> ft.Row:
    """Create a section header with optional actions."""
    content = [ft.Text(title, size=18, weight=ft.FontWeight.BOLD)]
    
    if subtitle:
        content.append(ft.Text(subtitle, size=14, color=ft.colors.GREY_600))
    
    header = ft.Row(content, spacing=8)
    
    if actions:
        return ft.Row([header, ft.Container(width=None), ft.Row(actions)], 
                     alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
    
    return header


def create_empty_state(icon: str, title: str, subtitle: str = None) -> ft.Column:
    """Create an empty state placeholder."""
    content = [
        ft.Icon(icon, size=64, color=ft.colors.GREY_400),
        ft.Text(title, size=18, weight=ft.FontWeight.BOLD, color=ft.colors.GREY_600),
    ]
    
    if subtitle:
        content.append(ft.Text(subtitle, size=14, color=ft.colors.GREY_500))
    
    return ft.Column(
        content,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=16,
    )


def create_loading_indicator(size: int = 40) -> ft.CircularProgressIndicator:
    """Create a loading spinner."""
    return ft.CircularProgressIndicator(stroke_width=4)


def create_tooltip(child: ft.Control, message: str) -> ft.Tooltip:
    """Wrap a control with a tooltip."""
    return ft.Tooltip(
        content=child,
        message=message,
        wait_duration=500,
    )


class RefManager:
    """Helper class to manage Flet Refs for direct widget access."""
    
    def __init__(self):
        self.refs: Dict[str, ft.Ref] = {}
    
    def get_ref(self, name: str) -> ft.Ref:
        """Get or create a ref by name."""
        if name not in self.refs:
            self.refs[name] = ft.Ref()
        return self.refs[name]
    
    def update_value(self, name: str, value: Any, page: ft.Page):
        """Update the value property of a referenced control."""
        ref = self.refs.get(name)
        if ref and ref.current:
            ref.current.value = value
            ref.current.update()
    
    def update_visibility(self, name: str, visible: bool, page: ft.Page):
        """Update the visibility of a referenced control."""
        ref = self.refs.get(name)
        if ref and ref.current:
            ref.current.visible = visible
            ref.current.update()
    
    def update_progress(self, name: str, value: float, page: ft.Page):
        """Update the progress value of a referenced control."""
        ref = self.refs.get(name)
        if ref and ref.current and hasattr(ref.current, 'value'):
            ref.current.value = max(0.0, min(1.0, value))
            ref.current.update()


# Pre-defined color schemes
COLOR_SCHEMES = {
    "success": {"bg": ft.colors.GREEN_50, "border": ft.colors.GREEN, "text": ft.colors.GREEN_800},
    "warning": {"bg": ft.colors.AMBER_50, "border": ft.colors.AMBER, "text": ft.colors.AMBER_800},
    "error": {"bg": ft.colors.RED_50, "border": ft.colors.RED, "text": ft.colors.RED_800},
    "info": {"bg": ft.colors.BLUE_50, "border": ft.colors.BLUE, "text": ft.colors.BLUE_800},
}


def create_status_box(
    status: str,
    title: str,
    content: str,
) -> ft.Container:
    """Create a colored status box."""
    scheme = COLOR_SCHEMES.get(status, COLOR_SCHEMES["info"])
    
    return ft.Container(
        content=ft.Column([
            ft.Text(title, weight=ft.FontWeight.BOLD, color=scheme["text"]),
            ft.Text(content, size=14),
        ], spacing=4),
        bgcolor=scheme["bg"],
        border=ft.border.all(1, scheme["border"]),
        border_radius=8,
        padding=ft.padding.all(12),
    )
