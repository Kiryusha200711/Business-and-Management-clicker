"""Unit tests for save/load and migration system."""

import pytest
import sys
import os
import json
import tempfile

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.state import GameState, RunState, PermanentState


class TestSaveManager:
    """Test save manager functionality."""
    
    def test_state_serialization(self):
        """Test state can be serialized to dict."""
        state = GameState()
        state.run.cash = 50000.0
        state.permanent.prestige_points = 10.0
        
        data = state.to_dict()
        
        assert data["run"]["cash"] == 50000.0
        assert data["permanent"]["prestige_points"] == 10.0
        assert "version" in data
    
    def test_state_deserialization(self):
        """Test state can be deserialized from dict."""
        data = {
            "version": 1,
            "save_version": "1.0.0",
            "run": {
                "cash": 75000.0,
                "resources": {},
                "factories": {},
                "portfolio": {},
                "loans": {},
                "employees": {},
                "total_workers": 0,
                "average_morale": 100.0,
                "research_projects": {},
                "active_research": None,
                "research_level": 0,
                "marketing_campaigns": [],
                "brand_awareness": 0.0,
                "lobbying_level": 0,
                "corruption_level": 0.0,
                "tax_rate_override": None,
                "market_share": 0.0,
                "reputation": 50.0,
                "total_production": 0.0,
                "total_sales": 0.0,
                "ticks_played": 0,
                "start_time": "2024-01-01T00:00:00",
                "active_effects": {},
            },
            "permanent": {
                "prestige_points": 25.0,
                "prestige_level": 2,
                "total_wealth_earned": 1000000.0,
                "unlocked_recipes": ["raw_materials"],
                "unlocked_assets": [],
                "completed_research": [],
                "achievements": [],
                "permanent_multipliers": {},
            },
            "competitors": {},
            "event_log": [],
            "notifications": [],
        }
        
        state = GameState.from_dict(data)
        
        assert state.run.cash == 75000.0
        assert state.permanent.prestige_points == 25.0
        assert state.permanent.prestige_level == 2
    
    def test_state_roundtrip(self):
        """Test state survives serialization roundtrip."""
        original = GameState()
        original.run.cash = 12345.67
        original.permanent.prestige_points = 99.99
        original.run.total_workers = 50
        
        data = original.to_dict()
        restored = GameState.from_dict(data)
        
        assert restored.run.cash == original.run.cash
        assert restored.permanent.prestige_points == original.permanent.prestige_points
        assert restored.run.total_workers == original.run.total_workers


class TestSaveMigration:
    """Test save file migration between versions."""
    
    def test_migration_v1_to_v2(self):
        """Test migration from version 1 to version 2."""
        # Old format without new fields
        old_data = {
            "version": 1,
            "save_version": "0.9.0",
            "run": {
                "cash": 10000.0,
                # Missing many fields that should have defaults
            },
            "permanent": {},
        }
        
        # Should not raise, should use defaults
        state = GameState.from_dict(old_data)
        assert state.run.cash == 10000.0
        assert state.run.total_workers == 0  # Default
        assert state.permanent.prestige_points == 0.0  # Default
    
    def test_backward_compatibility(self):
        """Test that current saves remain compatible."""
        current = GameState()
        current.run.cash = 50000.0
        current.run.ticks_played = 1000
        current.permanent.prestige_level = 5
        
        # Serialize and deserialize
        data = current.to_dict()
        restored = GameState.from_dict(data)
        
        assert restored.run.cash == current.run.cash
        assert restored.run.ticks_played == current.run.ticks_played
        assert restored.permanent.prestige_level == current.permanent.prestige_level


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
