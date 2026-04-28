"""Number formatting utilities for display."""

from typing import Union

Number = Union[int, float]


def format_number(value: Number, precision: int = 2) -> str:
    """
    Format large numbers with suffixes (K, M, B, T).
    
    Examples:
        1000 -> "1.00K"
        1500000 -> "1.50M"
        2500000000 -> "2.50B"
    """
    if value < 0:
        return f"-{format_number(-value, precision)}"
    
    suffixes = [
        (1e18, "E"),  # Exa
        (1e15, "P"),  # Peta
        (1e12, "T"),  # Tera
        (1e9, "B"),   # Billion
        (1e6, "M"),   # Million
        (1e3, "K"),   # Thousand
    ]
    
    for divisor, suffix in suffixes:
        if value >= divisor:
            formatted = value / divisor
            return f"{formatted:.{precision}f}{suffix}"
    
    return f"{value:.{precision}f}"


def format_currency(value: Number, currency: str = "$") -> str:
    """Format value as currency."""
    return f"{currency}{format_number(value, 2)}"


def format_percentage(value: Number, precision: int = 1) -> str:
    """Format value as percentage."""
    return f"{value:.{precision}f}%"


def format_change(value: Number, show_sign: bool = True) -> str:
    """Format a change value with color-coded sign."""
    if value > 0:
        sign = "+" if show_sign else ""
        return f"{sign}{value:.2f}%"
    elif value < 0:
        return f"{value:.2f}%"
    else:
        return "0.00%"


def format_time(ticks: int) -> str:
    """Format tick count as readable time."""
    if ticks < 60:
        return f"{ticks}s"
    elif ticks < 3600:
        minutes = ticks // 60
        seconds = ticks % 60
        return f"{minutes}m {seconds}s"
    else:
        hours = ticks // 3600
        minutes = (ticks % 3600) // 60
        return f"{hours}h {minutes}m"


def format_progress(current: Number, total: Number, precision: int = 1) -> str:
    """Format progress as percentage."""
    if total <= 0:
        return "0.0%"
    
    pct = (current / total) * 100
    return f"{pct:.{precision}f}%"
