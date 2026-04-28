"""Unit tests for market system."""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.models import MarketAsset, AssetType
from src.core.state import GameState, RunState


class TestMarketAsset:
    """Test MarketAsset model."""
    
    def test_asset_creation_stock(self):
        """Test stock asset creation."""
        asset = MarketAsset(
            symbol="TECH",
            name="Tech Corp",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=100.0,
            volatility=0.03,
            trend=0.01,
            dividend_rate=0.02,
        )
        
        assert asset.symbol == "TECH"
        assert asset.asset_type == AssetType.STOCK
        assert asset.base_price == 100.0
        assert asset.dividend_rate == 0.02
    
    def test_asset_creation_crypto(self):
        """Test crypto asset creation."""
        asset = MarketAsset(
            symbol="CRYPTO",
            name="CryptoCoin",
            asset_type=AssetType.CRYPTO,
            base_price=500.0,
            current_price=500.0,
            volatility=0.15,
            trend=0.0,
        )
        
        assert asset.asset_type == AssetType.CRYPTO
        assert asset.volatility == 0.15
    
    def test_market_value(self):
        """Test market value calculation."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=150.0,
            volatility=0.02,
            trend=0.0,
            quantity=50,
        )
        
        assert asset.market_value() == 7500.0  # 150 * 50
    
    def test_unrealized_pnl_profit(self):
        """Test unrealized P/L with profit."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=150.0,
            volatility=0.02,
            trend=0.0,
            purchase_price=100.0,
            quantity=50,
        )
        
        assert asset.unrealized_pnl() == 2500.0  # (150 - 100) * 50
    
    def test_unrealized_pnl_loss(self):
        """Test unrealized P/L with loss."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=80.0,
            volatility=0.02,
            trend=0.0,
            purchase_price=100.0,
            quantity=50,
        )
        
        assert asset.unrealized_pnl() == -1000.0  # (80 - 100) * 50
    
    def test_unrealized_pnl_no_holdings(self):
        """Test unrealized P/L with no holdings."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=150.0,
            volatility=0.02,
            trend=0.0,
            quantity=0,
        )
        
        assert asset.unrealized_pnl() == 0.0
    
    def test_add_to_history(self):
        """Test price history tracking."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=100.0,
            volatility=0.02,
            trend=0.0,
        )
        
        # Add prices
        for i in range(10):
            asset.add_to_history(100 + i)
        
        assert len(asset.history) == 10
        assert asset.history[0] == 100
        assert asset.history[-1] == 109
    
    def test_add_to_history_max_length(self):
        """Test price history max length."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=100.0,
            volatility=0.02,
            trend=0.0,
        )
        
        # Add more than max history
        for i in range(250):
            asset.add_to_history(100 + i, max_history=200)
        
        assert len(asset.history) == 200
        assert asset.history[0] == 150  # First 50 were dropped
    
    def test_update_price(self):
        """Test price update."""
        asset = MarketAsset(
            symbol="TEST",
            name="Test Asset",
            asset_type=AssetType.STOCK,
            base_price=100.0,
            current_price=100.0,
            volatility=0.02,
            trend=0.0,
        )
        
        asset.update_price(120.0)
        
        assert asset.current_price == 120.0
        assert len(asset.history) == 1
        assert asset.history[0] == 120.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
