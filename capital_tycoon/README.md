# Capital Tycoon 🏭💰

An economic simulation game built with Python and Flet. Build your industrial empire, trade on the stock market, manage finances, and compete against AI rivals!

## Features

### Core Systems
- **🏭 Production Chains** - Multi-stage manufacturing with resource dependencies
- **📈 Dynamic Market** - Real-time price fluctuations based on supply/demand
- **💳 Financial Instruments** - Stocks, bonds, crypto, real estate
- **🤖 AI Competitors** - Smart rivals that adapt to your strategy
- **🌍 Macroeconomy** - Economic cycles (boom, recession, crisis)
- **🔄 Prestige System** - Rebirth for permanent bonuses

### Management
- Factory upgrades and worker assignment
- Research & Development tree
- Marketing campaigns
- Government lobbying
- Loan management

## Installation

### Prerequisites
- Python 3.9+
- pip

### Setup

```bash
cd capital_tycoon

# Install dependencies
pip install -r requirements.txt

# Run the game
python main.py
```

## Project Structure

```
capital_tycoon/
├── main.py                 # Entry point (Flet app)
├── requirements.txt        # Python dependencies
├── config/                 # Game configuration
│   ├── settings.yaml       # Global settings
│   ├── recipes.json        # Production recipes
│   ├── assets.json         # Market assets
│   └── events.json         # Random events
├── src/
│   ├── core/               # Data models & state
│   │   ├── state.py        # GameState classes
│   │   ├── models.py       # Entity models
│   │   └── modifiers.py    # Bonus/malus system
│   ├── engine/             # Simulation logic
│   │   ├── ticker.py       # Game loop
│   │   ├── production.py   # Factory system
│   │   ├── economy.py      # Market dynamics
│   │   ├── finance.py      # Loans & banking
│   │   ├── ai_competitors.py # AI logic
│   │   ├── event_manager.py  # Events
│   │   └── prestige.py     # Rebirth system
│   ├── ui/                 # Flet UI components (TODO)
│   ├── utils/              # Helper functions
│   └── services/           # Cross-cutting concerns
│       └── save_manager.py # Save/load system
├── saves/                  # Auto-generated save files
└── tests/                  # Unit tests (TODO)
```

## Architecture

The game follows a strict layered architecture:

```
┌─────────────────┐
│   Flet UI       │  ← Only displays data, handles input
├─────────────────┤
│   GameTicker    │  ← Coordinates all systems
├─────────────────┤
│  Engine Layer   │  ← Pure simulation logic
│  (Production,   │
│   Economy, etc) │
├─────────────────┤
│   Core State    │  ← Single source of truth
└─────────────────┘
```

**Golden Rule:** UI never calculates game logic. It only reads State and sends commands to Engine.

## Gameplay Basics

1. **Start** - Click "▶️ Start" to begin the simulation
2. **Build Factories** - Create production facilities (coming soon)
3. **Manage Resources** - Balance input/output chains
4. **Trade** - Buy/sell assets on the market
5. **Expand** - Take loans, upgrade factories, research tech
6. **Prestige** - Reset progress for permanent bonuses

## Configuration

Edit files in `config/` to customize:
- `settings.yaml` - Game speed, starting cash, balance values
- `recipes.json` - Add/modify production chains
- `assets.json` - Add new tradable assets
- `events.json` - Create custom random events

## Saving

- **Auto-save** - Every session creates `saves/autosave.json`
- **Manual save** - Click "💾 Save" button
- **Load** - Click "📂 Load" to restore last save
- **Backups** - Last 3 saves are kept as backups

## Development Status

### Completed ✅
- Core state management
- Production system foundation
- Economy/market simulation
- Finance/loans system
- AI competitors framework
- Event system
- Prestige mechanics
- Save/load system
- Basic Flet UI shell

### In Progress 🚧
- Full UI implementation
- Research tree
- Employee management
- Marketing system

### Planned 📋
- Achievements system
- Tutorial mode
- Advanced graphics/charts
- Multiplayer (future)

## License

MIT License - See LICENSE file for details.

## Contributing

Contributions welcome! Please follow the architecture guidelines:
1. Keep simulation logic pure (no UI code in engine)
2. Use dataclasses for state objects
3. Add tests for new systems
4. Document formulas and mechanics
