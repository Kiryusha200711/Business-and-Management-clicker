"""Economy system - Market dynamics, pricing, and macroeconomics."""

from typing import Dict, List, Any, Optional
import random
import math

from ..core.state import GameState
from ..core.models import MarketAsset, AssetType
from ..core.modifiers import GlobalModifiers


class EconomyManager:
    """
    Manages economic simulation:
    - Market price dynamics
    - Supply and demand
    - Inflation and economic phases
    - Trade execution
    """
    
    def __init__(self, state: GameState, config: dict):
        self.state = state
        self.config = config
        self.assets_config = {a["symbol"]: a for a in config.get("assets", [])}
        self.global_mods = GlobalModifiers()
        
        # Economic state
        self.supply_demand: Dict[str, float] = {}  # resource -> ratio (>1 = surplus)
        self.price_history: Dict[str, List[float]] = {}
        
        # Phase tracking
        self.phase_events: List[Dict] = []
    
    def tick(self) -> Dict[str, Any]:
        """Process one economy tick."""
        summary = {
            "price_changes": {},
            "phase_change": False,
            "inflation_applied": 0.0,
            "dividends_paid": 0.0,
        }
        
        # Update economic phase
        self._update_economic_phase()
        
        # Apply inflation
        inflation = self._apply_inflation()
        summary["inflation_applied"] = inflation
        
        # Update market prices
        price_changes = self._update_market_prices()
        summary["price_changes"] = price_changes
        
        # Calculate supply/demand ratios
        self._update_supply_demand()
        
        # Pay dividends and coupons
        dividends = self._process_passive_income()
        summary["dividends_paid"] = dividends
        
        # Update marketing effects
        self._update_marketing()
        
        return summary
    
    def _update_economic_phase(self):
        """Update the macroeconomic phase."""
        self.state.phase_ticks += 1
        
        if self.state.phase_ticks >= self.state.phase_duration:
            self.state.phase_ticks = 0
            self._change_economic_phase()
    
    def _change_economic_phase(self):
        """Transition to a new economic phase."""
        phases = ["normal", "boom", "recession", "crisis"]
        weights = {
            "normal": 0.5,
            "boom": 0.25,
            "recession": 0.2,
            "crisis": 0.05,
        }
        
        # Current phase affects next phase probabilities
        current = self.state.economic_phase
        
        if current == "boom":
            weights["recession"] = 0.35
            weights["normal"] = 0.4
        elif current == "crisis":
            weights["recession"] = 0.4
            weights["normal"] = 0.35
        elif current == "recession":
            weights["normal"] = 0.4
            weights["boom"] = 0.2
        
        # Weighted random selection
        total = sum(weights.values())
        r = random.uniform(0, total)
        cumulative = 0
        
        new_phase = "normal"
        for phase, weight in weights.items():
            cumulative += weight
            if r <= cumulative:
                new_phase = phase
                break
        
        if new_phase != current:
            self.state.economic_phase = new_phase
            self.state.add_notification(
                title="Economic Shift",
                message=f"The economy has entered a {new_phase.upper()} phase!",
                notification_type="warning" if new_phase in ["recession", "crisis"] else "info"
            )
    
    def _apply_inflation(self) -> float:
        """Apply inflation to prices."""
        base_inflation = self.state.inflation_rate
        
        # Phase modifiers
        phase_mult = {
            "normal": 1.0,
            "boom": 1.5,
            "recession": 0.5,
            "crisis": 0.3,
        }.get(self.state.economic_phase, 1.0)
        
        effective_inflation = base_inflation * phase_mult
        self.state.inflation_rate = effective_inflation
        
        return effective_inflation
    
    def _update_market_prices(self) -> Dict[str, float]:
        """Update all market asset prices."""
        changes = {}
        
        # Get phase multiplier
        phase_volatility = {
            "normal": 1.0,
            "boom": 0.7,
            "recession": 1.3,
            "crisis": 2.0,
        }.get(self.state.economic_phase, 1.0)
        
        for symbol, asset in self.state.run.portfolio.items():
            old_price = asset.current_price
            
            # Get config for this asset
            cfg = self.assets_config.get(symbol, {})
            
            # Base volatility from config
            base_volatility = cfg.get("volatility", 0.02)
            volatility = base_volatility * phase_volatility
            
            # Mean reversion
            base_price = cfg.get("base_price", asset.base_price)
            mean_revert = (base_price - asset.current_price) * 0.02
            
            # Random shock
            shock = random.gauss(0, volatility) * asset.current_price
            
            # Trend
            trend = cfg.get("trend", 0.0) * asset.current_price
            
            # Calculate new price
            new_price = asset.current_price + shock + mean_revert + trend
            
            # Apply global price modifier
            price_mult = self.global_mods.get_price_multiplier()
            new_price *= price_mult
            
            # Ensure minimum price
            new_price = max(0.01, new_price)
            
            # Update asset
            asset.update_price(new_price)
            
            # Track change percentage
            if old_price > 0:
                pct_change = (new_price - old_price) / old_price * 100
                changes[symbol] = pct_change
        
        return changes
    
    def _update_supply_demand(self):
        """Calculate supply/demand ratios for resources."""
        for res_name, resource in self.state.run.resources.items():
            # Simple model: ratio of current storage to capacity
            # > 1 means oversupply, < 1 means shortage
            if resource.capacity > 0:
                self.supply_demand[res_name] = resource.amount / (resource.capacity * 0.5)
            else:
                self.supply_demand[res_name] = 1.0
    
    def _process_passive_income(self) -> float:
        """Process dividends, coupons, and rental income."""
        total_income = 0.0
        tick = self.state.run.ticks_played
        
        for symbol, asset in self.state.run.portfolio.items():
            if asset.quantity <= 0:
                continue
            
            cfg = self.assets_config.get(symbol, {})
            income = 0.0
            
            # Stock dividends
            if asset.asset_type == AssetType.STOCK:
                dividend_rate = cfg.get("dividend_rate", asset.dividend_rate)
                if dividend_rate > 0 and tick % 30 == 0:  # Every 30 ticks
                    income = asset.quantity * asset.base_price * dividend_rate / 12  # Monthly
                    asset.last_dividend_tick = tick
            
            # Bond coupons
            elif asset.asset_type == AssetType.BOND:
                coupon_rate = cfg.get("coupon_rate", asset.coupon_rate)
                if coupon_rate > 0 and tick % 10 == 0:  # Every 10 ticks
                    income = asset.quantity * coupon_rate / 12
                    asset.last_dividend_tick = tick
                
                # Check maturity
                maturity = cfg.get("maturity_ticks", asset.maturity_ticks)
                if maturity > 0 and tick % maturity == 0:
                    # Return principal (simplified)
                    pass
            
            # Real estate rent
            elif asset.asset_type == AssetType.REAL_ESTATE:
                rental_yield = cfg.get("rental_yield", asset.rental_yield)
                if rental_yield > 0 and tick % 30 == 0:
                    income = asset.quantity * rental_yield / 12
                    asset.last_dividend_tick = tick
            
            if income > 0:
                self.state.run.cash += income
                total_income += income
        
        return total_income
    
    def _update_marketing(self):
        """Update marketing campaign effects."""
        active_campaigns = []
        total_effect = 0.0
        
        for campaign in self.state.run.marketing_campaigns:
            if campaign.is_active:
                effect = campaign.current_effect()
                total_effect += effect
                active_campaigns.append(campaign)
        
        self.state.run.marketing_campaigns = active_campaigns
        self.state.run.brand_awareness = min(100.0, self.state.run.brand_awareness + total_effect * 0.01)
    
    def get_asset_info(self, symbol: str) -> Optional[Dict]:
        """Get detailed asset information for UI."""
        asset = self.state.run.get_asset(symbol)
        if not asset:
            return None
        
        cfg = self.assets_config.get(symbol, {})
        
        return {
            "symbol": asset.symbol,
            "name": asset.name,
            "type": asset.asset_type.value,
            "current_price": asset.current_price,
            "base_price": asset.base_price,
            "change_24h": self._calculate_price_change(asset),
            "volatility": cfg.get("volatility", asset.volatility),
            "trend": cfg.get("trend", asset.trend),
            "quantity": asset.quantity,
            "market_value": asset.market_value(),
            "unrealized_pnl": asset.unrealized_pnl(),
            "dividend_rate": cfg.get("dividend_rate", asset.dividend_rate),
            "dividend_yield": self._calculate_dividend_yield(asset, cfg),
            "history": asset.history[-50:],  # Last 50 data points
        }
    
    def _calculate_price_change(self, asset: MarketAsset) -> float:
        """Calculate price change percentage (simulated 24h)."""
        if len(asset.history) < 2:
            return 0.0
        
        # Compare to ~24 ticks ago (assuming 1 tick = 1 hour game time)
        idx = min(24, len(asset.history) - 1)
        old_price = asset.history[-idx - 1]
        
        if old_price > 0:
            return (asset.current_price - old_price) / old_price * 100
        return 0.0
    
    def _calculate_dividend_yield(self, asset: MarketAsset, cfg: dict) -> float:
        """Calculate annual dividend yield."""
        if asset.current_price <= 0:
            return 0.0
        
        if asset.asset_type == AssetType.STOCK:
            rate = cfg.get("dividend_rate", asset.dividend_rate)
            return rate * 100
        elif asset.asset_type == AssetType.BOND:
            rate = cfg.get("coupon_rate", asset.coupon_rate)
            return rate * 100
        elif asset.asset_type == AssetType.REAL_ESTATE:
            rate = cfg.get("rental_yield", asset.rental_yield)
            return rate * 100
        
        return 0.0
    
    def buy_asset(self, symbol: str, quantity: float) -> tuple[bool, str, float]:
        """
        Buy an asset.
        Returns (success, message, total_cost).
        """
        if symbol not in self.assets_config:
            return False, "Unknown asset", 0.0
        
        asset = self.state.run.get_asset(symbol)
        cfg = self.assets_config[symbol]
        
        # Create asset if doesn't exist
        if not asset:
            asset = MarketAsset(
                symbol=symbol,
                name=cfg.get("name", symbol),
                asset_type=AssetType(cfg.get("type", "stock")),
                base_price=cfg.get("base_price", 100.0),
                current_price=cfg.get("base_price", 100.0),
                volatility=cfg.get("volatility", 0.02),
                trend=cfg.get("trend", 0.0),
                dividend_rate=cfg.get("dividend_rate", 0.0),
                coupon_rate=cfg.get("coupon_rate", 0.0),
                maturity_ticks=cfg.get("maturity_ticks", 0),
                rental_yield=cfg.get("rental_yield", 0.0),
            )
            self.state.run.portfolio[symbol] = asset
        
        # Calculate cost with slippage
        base_cost = asset.current_price * quantity
        slippage = self._calculate_slippage(symbol, quantity)
        total_cost = base_cost * (1 + slippage)
        
        if self.state.run.cash < total_cost:
            return False, f"Insufficient funds. Need ${total_cost:.2f}", total_cost
        
        # Execute purchase
        self.state.run.cash -= total_cost
        
        # Update average purchase price
        total_quantity = asset.quantity + quantity
        if total_quantity > 0:
            old_value = asset.purchase_price * asset.quantity
            new_value = total_cost
            asset.purchase_price = (old_value + new_value) / total_quantity
        
        asset.quantity += quantity
        
        return True, f"Bought {quantity:.2f} {symbol} @ ${asset.current_price:.2f}", total_cost
    
    def sell_asset(self, symbol: str, quantity: float) -> tuple[bool, str, float]:
        """
        Sell an asset.
        Returns (success, message, total_proceeds).
        """
        asset = self.state.run.get_asset(symbol)
        if not asset or asset.quantity < quantity:
            return False, "Insufficient holdings", 0.0
        
        # Calculate proceeds with slippage
        base_proceeds = asset.current_price * quantity
        slippage = self._calculate_slippage(symbol, -quantity)  # Negative for sell
        total_proceeds = base_proceeds * (1 - slippage)
        
        # Execute sale
        asset.quantity -= quantity
        self.state.run.cash += total_proceeds
        
        # Reset purchase price if sold out
        if asset.quantity <= 0:
            asset.purchase_price = 0.0
            asset.quantity = 0.0
        
        return True, f"Sold {quantity:.2f} {symbol} @ ${asset.current_price:.2f}", total_proceeds
    
    def _calculate_slippage(self, symbol: str, quantity: float) -> float:
        """Calculate price slippage based on trade size."""
        cfg = self.assets_config.get(symbol, {})
        base_slippage = 0.001  # 0.1%
        
        # Larger trades have more slippage
        trade_factor = abs(quantity) / 100  # Normalize
        slippage = base_slippage * (1 + trade_factor)
        
        # Volatile assets have more slippage
        volatility = cfg.get("volatility", 0.02)
        slippage *= (1 + volatility * 10)
        
        return min(slippage, 0.1)  # Cap at 10%
    
    def get_market_summary(self) -> Dict[str, Any]:
        """Get overall market summary for dashboard."""
        gainers = []
        losers = []
        
        for symbol in self.state.run.portfolio:
            info = self.get_asset_info(symbol)
            if info:
                change = info.get("change_24h", 0)
                if change > 0:
                    gainers.append((symbol, change))
                elif change < 0:
                    losers.append((symbol, change))
        
        gainers.sort(key=lambda x: x[1], reverse=True)
        losers.sort(key=lambda x: x[1])
        
        return {
            "phase": self.state.economic_phase,
            "inflation_rate": self.state.inflation_rate * 100,
            "gainers": [{"symbol": s, "change": c} for s, c in gainers[:5]],
            "losers": [{"symbol": s, "change": c} for s, c in losers[:5]],
            "portfolio_value": sum(a.market_value() for a in self.state.run.portfolio.values()),
        }
