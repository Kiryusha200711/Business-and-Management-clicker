"""Data models for game entities."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class AssetType(Enum):
    STOCK = "stock"
    BOND = "bond"
    CRYPTO = "crypto"
    REAL_ESTATE = "real_estate"


class CompetitorStrategy(Enum):
    EXPANSION = "expansion"
    PRICE_WAR = "price_war"
    CONSERVATIVE = "conservative"


class ResearchStatus(Enum):
    LOCKED = "locked"
    AVAILABLE = "available"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class Factory:
    """Represents a production facility."""
    id: str
    recipe_id: str
    level: int = 1
    efficiency: float = 1.0
    workers: int = 0
    is_active: bool = False
    progress: float = 0.0  # 0.0 to 1.0, cycle progress
    cycle_time: float = 10.0  # base ticks per cycle
    
    def production_rate(self) -> float:
        """Calculate effective production rate per tick."""
        if not self.is_active:
            return 0.0
        worker_efficiency = min(1.0, self.workers / (self.level * 10))
        return (1.0 / self.cycle_time) * self.efficiency * worker_efficiency


@dataclass
class Resource:
    """Represents a resource or commodity."""
    name: str
    amount: float = 0.0
    capacity: float = 1000.0
    
    @property
    def fill_ratio(self) -> float:
        """Return how full the storage is (0.0 to 1.0)."""
        if self.capacity <= 0:
            return 1.0
        return min(1.0, self.amount / self.capacity)
    
    def can_store(self, amount: float) -> bool:
        """Check if resource can store additional amount."""
        return self.amount + amount <= self.capacity
    
    def store(self, amount: float) -> float:
        """Store amount, return actual stored (may be less if capacity exceeded)."""
        available_space = max(0, self.capacity - self.amount)
        actual = min(amount, available_space)
        self.amount += actual
        return actual
    
    def consume(self, amount: float) -> float:
        """Consume amount, return actual consumed (may be less if insufficient)."""
        actual = min(amount, self.amount)
        self.amount -= actual
        return actual


@dataclass
class MarketAsset:
    """Represents a tradable financial asset."""
    symbol: str
    name: str
    asset_type: AssetType
    base_price: float
    current_price: float
    volatility: float
    trend: float
    history: List[float] = field(default_factory=list)
    
    # Type-specific fields
    dividend_rate: float = 0.0
    coupon_rate: float = 0.0
    maturity_ticks: int = 0
    rental_yield: float = 0.0
    
    # State tracking
    purchase_price: float = 0.0  # average buy price
    quantity: float = 0.0
    last_dividend_tick: int = 0
    
    def add_to_history(self, price: float, max_history: int = 200):
        """Add price to history, maintaining max length."""
        self.history.append(price)
        if len(self.history) > max_history:
            self.history = self.history[-max_history:]
    
    def update_price(self, new_price: float):
        """Update current price and add to history."""
        self.current_price = new_price
        self.add_to_history(new_price)
    
    def market_value(self) -> float:
        """Calculate total market value of holdings."""
        return self.current_price * self.quantity
    
    def unrealized_pnl(self) -> float:
        """Calculate unrealized profit/loss."""
        if self.quantity <= 0:
            return 0.0
        return (self.current_price - self.purchase_price) * self.quantity


@dataclass
class Competitor:
    """Represents an AI competitor company."""
    name: str
    cash: float
    production: float
    aggression: float = 0.5
    strategy: CompetitorStrategy = CompetitorStrategy.EXPANSION
    market_share: float = 0.0
    efficiency: float = 1.0
    
    def think(self, player_state: dict) -> dict:
        """
        Simple AI decision making.
        Returns actions to take.
        """
        actions = {}
        
        if self.strategy == CompetitorStrategy.EXPANSION:
            if self.cash > 10000 * self.aggression:
                actions["expand"] = True
                self.cash -= 5000
                self.production *= 1.1
        
        elif self.strategy == CompetitorStrategy.PRICE_WAR:
            if player_state.get("market_share", 0) > 0.5:
                actions["price_cut"] = True
                self.aggression = min(1.0, self.aggression + 0.1)
        
        elif self.strategy == CompetitorStrategy.CONSERVATIVE:
            if self.cash < 5000:
                actions["cut_costs"] = True
                self.production *= 0.95
        
        return actions


@dataclass
class Employee:
    """Represents a worker or employee."""
    id: str
    skill_level: int = 1
    morale: float = 100.0
    salary: float = 50.0
    department: str = "production"
    is_on_strike: bool = False
    
    @property
    def effectiveness(self) -> float:
        """Calculate worker effectiveness based on morale and skill."""
        if self.is_on_strike:
            return 0.0
        morale_factor = max(0.1, self.morale / 100.0)
        return (1.0 + self.skill_level * 0.1) * morale_factor


@dataclass
class Loan:
    """Represents a bank loan."""
    id: str
    principal: float
    interest_rate: float
    term_ticks: int
    remaining_ticks: int
    payment_per_tick: float
    
    @property
    def remaining_balance(self) -> float:
        """Calculate remaining loan balance."""
        return self.principal * (self.remaining_ticks / self.term_ticks)
    
    def make_payment(self) -> float:
        """Make a payment, return amount paid."""
        if self.remaining_ticks <= 0:
            return 0.0
        self.remaining_ticks -= 1
        return self.payment_per_tick


@dataclass
class ResearchProject:
    """Represents a research/technology project."""
    id: str
    name: str
    description: str
    cost: float
    time_required: int
    status: ResearchStatus = ResearchStatus.LOCKED
    progress: int = 0
    effects: Dict[str, float] = field(default_factory=dict)
    prerequisites: List[str] = field(default_factory=list)


@dataclass
class MarketingCampaign:
    """Represents an active marketing campaign."""
    id: str
    name: str
    spend: float
    efficiency: float
    start_tick: int
    duration_ticks: int
    effect_multiplier: float = 1.0
    
    @property
    def remaining_ticks(self) -> int:
        """Calculate remaining campaign duration."""
        return max(0, self.duration_ticks - (self.start_tick + self.duration_ticks))
    
    @property
    def is_active(self) -> bool:
        """Check if campaign is still active."""
        return self.remaining_ticks > 0
    
    def current_effect(self) -> float:
        """Calculate current demand boost effect."""
        if not self.is_active:
            return 0.0
        decay = 1.0 - (1.0 - self.remaining_ticks / self.duration_ticks) * 0.5
        return self.spend * self.efficiency * self.effect_multiplier * decay
