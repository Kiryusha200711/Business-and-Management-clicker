"""Game state management - Single source of truth."""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

from .models import (
    Factory,
    Resource,
    MarketAsset,
    Competitor,
    Employee,
    Loan,
    ResearchProject,
    MarketingCampaign,
    AssetType,
    ResearchStatus,
)


@dataclass
class PermanentState:
    """
    Persistent state that survives prestige resets.
    This is the "meta-progression" data.
    """
    # Prestige currency and multipliers
    prestige_points: float = 0.0
    prestige_level: int = 0
    total_wealth_earned: float = 0.0
    
    # Unlocked content
    unlocked_recipes: List[str] = field(default_factory=list)
    unlocked_assets: List[str] = field(default_factory=list)
    completed_research: List[str] = field(default_factory=list)
    
    # Achievements
    achievements: List[str] = field(default_factory=list)
    
    # Permanent bonuses (from prestige upgrades)
    permanent_multipliers: Dict[str, float] = field(default_factory=dict)
    
    def get_multiplier(self, key: str, default: float = 1.0) -> float:
        """Get a permanent multiplier by key."""
        return self.permanent_multipliers.get(key, default)
    
    def add_multiplier(self, key: str, value: float):
        """Add or update a permanent multiplier."""
        current = self.permanent_multipliers.get(key, 1.0)
        self.permanent_multipliers[key] = current * value


@dataclass
class RunState:
    """
    Current run state that gets reset on prestige.
    This is the active gameplay data.
    """
    # Basic resources
    cash: float = 10000.0
    resources: Dict[str, Resource] = field(default_factory=dict)
    
    # Production
    factories: Dict[str, Factory] = field(default_factory=dict)
    
    # Financial portfolio
    portfolio: Dict[str, MarketAsset] = field(default_factory=dict)
    loans: Dict[str, Loan] = field(default_factory=dict)
    
    # Workforce
    employees: Dict[str, Employee] = field(default_factory=dict)
    total_workers: int = 0
    average_morale: float = 100.0
    
    # Research & Development
    research_projects: Dict[str, ResearchProject] = field(default_factory=dict)
    active_research: Optional[str] = None
    research_level: int = 0
    
    # Marketing
    marketing_campaigns: List[MarketingCampaign] = field(default_factory=list)
    brand_awareness: float = 0.0
    
    # Government & Lobbying
    lobbying_level: int = 0
    corruption_level: float = 0.0
    tax_rate_override: Optional[float] = None
    
    # Market position
    market_share: float = 0.0
    reputation: float = 50.0
    
    # Statistics
    total_production: float = 0.0
    total_sales: float = 0.0
    ticks_played: int = 0
    start_time: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Active events/effects
    active_effects: Dict[str, Any] = field(default_factory=dict)
    
    def get_resource(self, name: str) -> Resource:
        """Get or create a resource by name."""
        if name not in self.resources:
            self.resources[name] = Resource(name=name)
        return self.resources[name]
    
    def get_factory(self, factory_id: str) -> Optional[Factory]:
        """Get a factory by ID."""
        return self.factories.get(factory_id)
    
    def add_factory(self, factory: Factory):
        """Add a factory to the state."""
        self.factories[factory.id] = factory
    
    def remove_factory(self, factory_id: str):
        """Remove a factory by ID."""
        if factory_id in self.factories:
            del self.factories[factory_id]
    
    def get_asset(self, symbol: str) -> Optional[MarketAsset]:
        """Get a market asset by symbol."""
        return self.portfolio.get(symbol)
    
    def add_loan(self, loan: Loan):
        """Add a loan to the state."""
        self.loans[loan.id] = loan
    
    def remove_loan(self, loan_id: str):
        """Remove a loan by ID."""
        if loan_id in self.loans:
            del self.loans[loan_id]
    
    def total_assets_value(self) -> float:
        """Calculate total value of all assets."""
        asset_value = sum(asset.market_value() for asset in self.portfolio.values())
        resource_value = sum(r.amount * 10 for r in self.resources.values())  # rough estimate
        factory_value = sum(f.level * 1000 for f in self.factories.values())
        return self.cash + asset_value + resource_value + factory_value
    
    def net_worth(self) -> float:
        """Calculate net worth (assets - liabilities)."""
        assets = self.total_assets_value()
        liabilities = sum(loan.remaining_balance for loan in self.loans.values())
        return assets - liabilities
    
    def income_per_tick(self) -> float:
        """Estimate income per tick (rough calculation)."""
        # This should be calculated by the engine, but useful for UI preview
        production_income = self.total_sales / max(1, self.ticks_played)
        passive_income = sum(
            asset.quantity * asset.dividend_rate * asset.base_price / 100
            for asset in self.portfolio.values()
            if asset.asset_type == AssetType.STOCK
        )
        loan_payments = -sum(loan.payment_per_tick for loan in self.loans.values())
        salary_costs = -sum(e.salary for e in self.employees.values())
        
        return production_income + passive_income + loan_payments + salary_costs


@dataclass
class GameState:
    """
    Complete game state combining permanent and run state.
    This is the main state object passed between engine and UI.
    """
    version: int = 1
    save_version: str = "1.0.0"
    last_saved: str = field(default_factory=lambda: datetime.now().isoformat())
    
    permanent: PermanentState = field(default_factory=PermanentState)
    run: RunState = field(default_factory=RunState)
    
    # Game settings (can be adjusted)
    tick_rate: float = 1.0
    paused: bool = False
    game_speed: float = 1.0
    
    # Random state for reproducibility
    random_seed: int = 42
    
    # Macroeconomic state
    inflation_rate: float = 0.002
    economic_phase: str = "normal"  # normal, boom, recession, crisis
    phase_ticks: int = 0
    phase_duration: int = 100
    
    # Competitors
    competitors: Dict[str, Competitor] = field(default_factory=dict)
    
    # Event log
    event_log: List[Dict[str, Any]] = field(default_factory=list)
    
    # Pending notifications for UI
    notifications: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Convert state to dictionary for serialization."""
        return {
            "version": self.version,
            "save_version": self.save_version,
            "last_saved": self.last_saved,
            "tick_rate": self.tick_rate,
            "paused": self.paused,
            "game_speed": self.game_speed,
            "random_seed": self.random_seed,
            "inflation_rate": self.inflation_rate,
            "economic_phase": self.economic_phase,
            "phase_ticks": self.phase_ticks,
            "phase_duration": self.phase_duration,
            "permanent": self._permanent_to_dict(),
            "run": self._run_to_dict(),
            "competitors": self._competitors_to_dict(),
            "event_log": self.event_log[-100:],  # Keep last 100 events
            "notifications": self.notifications,
        }
    
    def _permanent_to_dict(self) -> dict:
        """Serialize permanent state."""
        p = self.permanent
        return {
            "prestige_points": p.prestige_points,
            "prestige_level": p.prestige_level,
            "total_wealth_earned": p.total_wealth_earned,
            "unlocked_recipes": p.unlocked_recipes,
            "unlocked_assets": p.unlocked_assets,
            "completed_research": p.completed_research,
            "achievements": p.achievements,
            "permanent_multipliers": p.permanent_multipliers,
        }
    
    def _run_to_dict(self) -> dict:
        """Serialize run state."""
        r = self.run
        return {
            "cash": r.cash,
            "resources": {k: {"name": v.name, "amount": v.amount, "capacity": v.capacity} 
                         for k, v in r.resources.items()},
            "factories": {k: self._factory_to_dict(v) for k, v in r.factories.items()},
            "portfolio": {k: self._asset_to_dict(v) for k, v in r.portfolio.items()},
            "loans": {k: self._loan_to_dict(v) for k, v in r.loans.items()},
            "employees": {k: self._employee_to_dict(v) for k, v in r.employees.items()},
            "total_workers": r.total_workers,
            "average_morale": r.average_morale,
            "research_projects": {k: self._research_to_dict(v) for k, v in r.research_projects.items()},
            "active_research": r.active_research,
            "research_level": r.research_level,
            "marketing_campaigns": [self._marketing_to_dict(m) for m in r.marketing_campaigns],
            "brand_awareness": r.brand_awareness,
            "lobbying_level": r.lobbying_level,
            "corruption_level": r.corruption_level,
            "tax_rate_override": r.tax_rate_override,
            "market_share": r.market_share,
            "reputation": r.reputation,
            "total_production": r.total_production,
            "total_sales": r.total_sales,
            "ticks_played": r.ticks_played,
            "start_time": r.start_time,
            "active_effects": r.active_effects,
        }
    
    def _factory_to_dict(self, f: Factory) -> dict:
        return {
            "id": f.id,
            "recipe_id": f.recipe_id,
            "level": f.level,
            "efficiency": f.efficiency,
            "workers": f.workers,
            "is_active": f.is_active,
            "progress": f.progress,
            "cycle_time": f.cycle_time,
        }
    
    def _asset_to_dict(self, a: MarketAsset) -> dict:
        return {
            "symbol": a.symbol,
            "name": a.name,
            "asset_type": a.asset_type.value,
            "base_price": a.base_price,
            "current_price": a.current_price,
            "volatility": a.volatility,
            "trend": a.trend,
            "history": a.history[-50:],  # Keep only recent history
            "dividend_rate": a.dividend_rate,
            "coupon_rate": a.coupon_rate,
            "maturity_ticks": a.maturity_ticks,
            "rental_yield": a.rental_yield,
            "purchase_price": a.purchase_price,
            "quantity": a.quantity,
            "last_dividend_tick": a.last_dividend_tick,
        }
    
    def _loan_to_dict(self, l: Loan) -> dict:
        return {
            "id": l.id,
            "principal": l.principal,
            "interest_rate": l.interest_rate,
            "term_ticks": l.term_ticks,
            "remaining_ticks": l.remaining_ticks,
            "payment_per_tick": l.payment_per_tick,
        }
    
    def _employee_to_dict(self, e: Employee) -> dict:
        return {
            "id": e.id,
            "skill_level": e.skill_level,
            "morale": e.morale,
            "salary": e.salary,
            "department": e.department,
            "is_on_strike": e.is_on_strike,
        }
    
    def _research_to_dict(self, r: ResearchProject) -> dict:
        return {
            "id": r.id,
            "name": r.name,
            "description": r.description,
            "cost": r.cost,
            "time_required": r.time_required,
            "status": r.status.value,
            "progress": r.progress,
            "effects": r.effects,
            "prerequisites": r.prerequisites,
        }
    
    def _marketing_to_dict(self, m: MarketingCampaign) -> dict:
        return {
            "id": m.id,
            "name": m.name,
            "spend": m.spend,
            "efficiency": m.efficiency,
            "start_tick": m.start_tick,
            "duration_ticks": m.duration_ticks,
            "effect_multiplier": m.effect_multiplier,
        }
    
    def _competitors_to_dict(self) -> dict:
        return {
            k: {
                "name": c.name,
                "cash": c.cash,
                "production": c.production,
                "aggression": c.aggression,
                "strategy": c.strategy.value,
                "market_share": c.market_share,
                "efficiency": c.efficiency,
            }
            for k, c in self.competitors.items()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "GameState":
        """Deserialize state from dictionary."""
        state = cls()
        state.version = data.get("version", 1)
        state.save_version = data.get("save_version", "1.0.0")
        state.last_saved = data.get("last_saved", datetime.now().isoformat())
        state.tick_rate = data.get("tick_rate", 1.0)
        state.paused = data.get("paused", False)
        state.game_speed = data.get("game_speed", 1.0)
        state.random_seed = data.get("random_seed", 42)
        state.inflation_rate = data.get("inflation_rate", 0.002)
        state.economic_phase = data.get("economic_phase", "normal")
        state.phase_ticks = data.get("phase_ticks", 0)
        state.phase_duration = data.get("phase_duration", 100)
        
        state.permanent = cls._dict_to_permanent(data.get("permanent", {}))
        state.run = cls._dict_to_run(data.get("run", {}))
        state.competitors = cls._dict_to_competitors(data.get("competitors", {}))
        state.event_log = data.get("event_log", [])
        state.notifications = data.get("notifications", [])
        
        return state
    
    @staticmethod
    def _dict_to_permanent(data: dict) -> PermanentState:
        """Deserialize permanent state."""
        return PermanentState(
            prestige_points=data.get("prestige_points", 0.0),
            prestige_level=data.get("prestige_level", 0),
            total_wealth_earned=data.get("total_wealth_earned", 0.0),
            unlocked_recipes=data.get("unlocked_recipes", []),
            unlocked_assets=data.get("unlocked_assets", []),
            completed_research=data.get("completed_research", []),
            achievements=data.get("achievements", []),
            permanent_multipliers=data.get("permanent_multipliers", {}),
        )
    
    @staticmethod
    def _dict_to_run(data: dict) -> RunState:
        """Deserialize run state."""
        r = RunState()
        r.cash = data.get("cash", 10000.0)
        
        # Resources
        for k, v in data.get("resources", {}).items():
            r.resources[k] = Resource(
                name=v.get("name", k),
                amount=v.get("amount", 0.0),
                capacity=v.get("capacity", 1000.0),
            )
        
        # Factories
        for k, v in data.get("factories", {}).items():
            r.factories[k] = Factory(
                id=v.get("id", k),
                recipe_id=v.get("recipe_id", ""),
                level=v.get("level", 1),
                efficiency=v.get("efficiency", 1.0),
                workers=v.get("workers", 0),
                is_active=v.get("is_active", False),
                progress=v.get("progress", 0.0),
                cycle_time=v.get("cycle_time", 10.0),
            )
        
        # Portfolio
        for k, v in data.get("portfolio", {}).items():
            r.portfolio[k] = MarketAsset(
                symbol=v.get("symbol", k),
                name=v.get("name", k),
                asset_type=AssetType(v.get("asset_type", "stock")),
                base_price=v.get("base_price", 100.0),
                current_price=v.get("current_price", 100.0),
                volatility=v.get("volatility", 0.02),
                trend=v.get("trend", 0.0),
                history=v.get("history", []),
                dividend_rate=v.get("dividend_rate", 0.0),
                coupon_rate=v.get("coupon_rate", 0.0),
                maturity_ticks=v.get("maturity_ticks", 0),
                rental_yield=v.get("rental_yield", 0.0),
                purchase_price=v.get("purchase_price", 0.0),
                quantity=v.get("quantity", 0.0),
                last_dividend_tick=v.get("last_dividend_tick", 0),
            )
        
        # Loans
        for k, v in data.get("loans", {}).items():
            r.loans[k] = Loan(
                id=v.get("id", k),
                principal=v.get("principal", 0.0),
                interest_rate=v.get("interest_rate", 0.05),
                term_ticks=v.get("term_ticks", 60),
                remaining_ticks=v.get("remaining_ticks", 60),
                payment_per_tick=v.get("payment_per_tick", 0.0),
            )
        
        # Employees
        for k, v in data.get("employees", {}).items():
            r.employees[k] = Employee(
                id=v.get("id", k),
                skill_level=v.get("skill_level", 1),
                morale=v.get("morale", 100.0),
                salary=v.get("salary", 50.0),
                department=v.get("department", "production"),
                is_on_strike=v.get("is_on_strike", False),
            )
        
        r.total_workers = data.get("total_workers", 0)
        r.average_morale = data.get("average_morale", 100.0)
        
        # Research
        for k, v in data.get("research_projects", {}).items():
            r.research_projects[k] = ResearchProject(
                id=v.get("id", k),
                name=v.get("name", k),
                description=v.get("description", ""),
                cost=v.get("cost", 0.0),
                time_required=v.get("time_required", 60),
                status=ResearchStatus(v.get("status", "locked")),
                progress=v.get("progress", 0),
                effects=v.get("effects", {}),
                prerequisites=v.get("prerequisites", []),
            )
        
        r.active_research = data.get("active_research")
        r.research_level = data.get("research_level", 0)
        
        # Marketing
        for m in data.get("marketing_campaigns", []):
            r.marketing_campaigns.append(MarketingCampaign(
                id=m.get("id", ""),
                name=m.get("name", ""),
                spend=m.get("spend", 0.0),
                efficiency=m.get("efficiency", 0.001),
                start_tick=m.get("start_tick", 0),
                duration_ticks=m.get("duration_ticks", 60),
                effect_multiplier=m.get("effect_multiplier", 1.0),
            ))
        
        r.brand_awareness = data.get("brand_awareness", 0.0)
        r.lobbying_level = data.get("lobbying_level", 0)
        r.corruption_level = data.get("corruption_level", 0.0)
        r.tax_rate_override = data.get("tax_rate_override")
        r.market_share = data.get("market_share", 0.0)
        r.reputation = data.get("reputation", 50.0)
        r.total_production = data.get("total_production", 0.0)
        r.total_sales = data.get("total_sales", 0.0)
        r.ticks_played = data.get("ticks_played", 0)
        r.start_time = data.get("start_time", datetime.now().isoformat())
        r.active_effects = data.get("active_effects", {})
        
        return r
    
    @staticmethod
    def _dict_to_competitors(data: dict) -> Dict[str, Competitor]:
        """Deserialize competitors."""
        competitors = {}
        for k, v in data.items():
            from .models import CompetitorStrategy
            competitors[k] = Competitor(
                name=v.get("name", k),
                cash=v.get("cash", 10000.0),
                production=v.get("production", 0.0),
                aggression=v.get("aggression", 0.5),
                strategy=CompetitorStrategy(v.get("strategy", "expansion")),
                market_share=v.get("market_share", 0.0),
                efficiency=v.get("efficiency", 1.0),
            )
        return competitors
    
    def add_notification(self, title: str, message: str, notification_type: str = "info"):
        """Add a notification for the UI to display."""
        self.notifications.append({
            "title": title,
            "message": message,
            "type": notification_type,
            "timestamp": datetime.now().isoformat(),
        })
        # Keep only last 10 notifications
        if len(self.notifications) > 10:
            self.notifications = self.notifications[-10:]
    
    def clear_notifications(self):
        """Clear all pending notifications."""
        self.notifications.clear()
    
    def log_event(self, event_id: str, details: dict):
        """Log an event for history."""
        self.event_log.append({
            "event_id": event_id,
            "tick": self.run.ticks_played,
            "details": details,
            "timestamp": datetime.now().isoformat(),
        })
