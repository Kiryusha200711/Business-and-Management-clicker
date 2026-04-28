"""Unit tests for production system."""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.core.models import Factory, Resource
from src.core.state import GameState, RunState, PermanentState


class TestFactory:
    """Test Factory model."""
    
    def test_factory_creation(self):
        """Test factory is created with default values."""
        factory = Factory(id="test_1", recipe_id="components")
        
        assert factory.id == "test_1"
        assert factory.recipe_id == "components"
        assert factory.level == 1
        assert factory.efficiency == 1.0
        assert factory.workers == 0
        assert factory.is_active == False
        assert factory.progress == 0.0
    
    def test_factory_production_rate_inactive(self):
        """Test inactive factory has zero production rate."""
        factory = Factory(id="test_1", recipe_id="test", is_active=False)
        assert factory.production_rate() == 0.0
    
    def test_factory_production_rate_no_workers(self):
        """Test factory with no workers has zero production rate."""
        factory = Factory(id="test_1", recipe_id="test", is_active=True, workers=0)
        assert factory.production_rate() == 0.0
    
    def test_factory_production_rate_with_workers(self):
        """Test factory production rate calculation."""
        factory = Factory(
            id="test_1",
            recipe_id="test",
            is_active=True,
            level=2,
            workers=10,
            efficiency=1.5,
            cycle_time=10.0,
        )
        # worker_efficiency = min(1.0, 10 / (2 * 10)) = 0.5
        # rate = (1.0 / 10.0) * 1.5 * 0.5 = 0.075
        expected_rate = 0.075
        assert abs(factory.production_rate() - expected_rate) < 0.001


class TestResource:
    """Test Resource model."""
    
    def test_resource_creation(self):
        """Test resource is created with default values."""
        resource = Resource(name="steel")
        
        assert resource.name == "steel"
        assert resource.amount == 0.0
        assert resource.capacity == 1000.0
    
    def test_resource_fill_ratio(self):
        """Test resource fill ratio calculation."""
        resource = Resource(name="steel", amount=500, capacity=1000)
        assert resource.fill_ratio == 0.5
    
    def test_resource_fill_ratio_over_capacity(self):
        """Test fill ratio caps at 1.0."""
        resource = Resource(name="steel", amount=1500, capacity=1000)
        assert resource.fill_ratio == 1.0
    
    def test_resource_can_store(self):
        """Test can_store method."""
        resource = Resource(name="steel", amount=500, capacity=1000)
        
        assert resource.can_store(400) == True
        assert resource.can_store(500) == True
        assert resource.can_store(600) == False
    
    def test_resource_store(self):
        """Test storing resources."""
        resource = Resource(name="steel", amount=500, capacity=1000)
        
        stored = resource.store(300)
        assert stored == 300
        assert resource.amount == 800
        
        stored = resource.store(300)  # Only 200 space left
        assert stored == 200
        assert resource.amount == 1000
    
    def test_resource_consume(self):
        """Test consuming resources."""
        resource = Resource(name="steel", amount=500, capacity=1000)
        
        consumed = resource.consume(300)
        assert consumed == 300
        assert resource.amount == 200
        
        consumed = resource.consume(300)  # Only 200 left
        assert consumed == 200
        assert resource.amount == 0


class TestProductionChain:
    """Test production chain logic."""
    
    def test_basic_chain(self):
        """Test basic production chain: raw -> components."""
        state = GameState()
        state.run = RunState()
        state.permanent = PermanentState()
        
        # Add raw materials
        state.run.get_resource("raw_materials").store(100)
        
        # Create factories
        raw_factory = Factory(id="raw_1", recipe_id="raw_materials", is_active=True, workers=10)
        component_factory = Factory(id="comp_1", recipe_id="components", is_active=True, workers=10)
        
        state.run.add_factory(raw_factory)
        state.run.add_factory(component_factory)
        
        # Verify factories are added
        assert len(state.run.factories) == 2
        assert state.run.get_factory("raw_1") is not None
        assert state.run.get_factory("comp_1") is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
