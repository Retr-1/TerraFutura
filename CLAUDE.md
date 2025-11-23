# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Recent Updates (2025-11-23)

**Testing Framework:** Migrated from unittest to **pytest** (all 154 tests now use pytest)
**Bug Fixes:** Fixed pile.py index convention (index 0 = newest card, 3 = oldest)
**New Features:** Implemented end-game state transitions (SelectActivationPattern → SelectScoringMethod → Finish)
**Coverage:** 92% code coverage, 154 tests passing

**See:** `doc/coversations/2025-11-23-session-summary.md` for complete session details.

## Project Overview

Python implementation of Terra Futura board game for Principles of Software Design course at FMFI UK. The project follows a collaborative development model where team members implement shared components (blue/white classes) via PRs, and individual components (red classes) independently.

## Project Structure

```
terra_futura/     # Reference implementation (DO NOT MODIFY)
src/              # New implementation goes here
test/             # Unit tests
test/test_integration/  # Integration tests
```

## Environment Setup

This project uses **uv** for fast Python environment management.

### Initial Setup
```bash
make setup    # Creates venv and installs dependencies
```

## Development Commands

### Type Checking and Testing
```bash
make dev           # Full dev workflow: clean + typecheck + test
make check         # Type check + run tests
make typecheck     # Run mypy strict on src/ and test/
make test          # Run all tests (pytest with color)
make test-unit     # Run only unit tests
make test-integration  # Run only integration tests
make test-cov      # Run tests with coverage report
```

### Code Quality
```bash
make lint      # Run pylint on src/ and test/
make format    # Auto-format code with autopep8
make clean     # Remove cache files
```

### Legacy Compatibility
```bash
make check_and_test    # Alias for 'make check'
```

### Help
```bash
make help      # Show all available commands (default target)
make           # Same as 'make help'
```

## Architecture

### Core Design Pattern
The codebase uses interface-based design with the following key patterns:

1. **State Management**: Classes expose their state via `state() -> str` methods that return JSON-serialized representations
2. **Interface Segregation**: Interfaces like `InterfaceActivateGrid` separate concerns between components
3. **Composite Pattern**: Effect system uses composite pattern for card activation logic
4. **State Machine**: Game class implements a state machine managing turn transitions:
   - Core: TakeCardNoCardDiscarded → TakeCardCardDiscarded → ActivateCard → (next player)
   - End-game: ActivateCard → SelectActivationPattern → SelectScoringMethod → Finish
   - Assistance (not implemented): ActivateCard → SelectReward → ActivateCard

### Key Components

**Game State Classes**:
- `Game`: Central state machine managing turn order and valid actions per state
- `ActivationPattern`: Manages end-game activation pattern selection
- `ScoringMethod`: Calculates final scores based on chosen scoring method

**Action Processors** (complex multi-step operations):
- `MoveCard`: Atomically moves cards from Pile to Grid
- `ProcessAction`: Handles standard card actions
- `ProcessActionAssistance`: Handles assistance card actions
- `SelectReward`: Manages reward selection mechanics

**Core Game Elements**:
- `Card`: Manages resources and pollution per game rules
- `Pile`: Card deck with visible/hidden cards, handles randomness (must be controllable in tests)
- `GridPosition`: Immutable (x, y) coordinate wrapper

**Effect System**:
- `Effect` interface and implementations use composite pattern
- `EffectOr` and various leaf effect classes for card activation logic

### Testing Philosophy

**Test Framework**: Uses **pytest** (migrated from unittest on 2025-11-23)
- Simpler assertions: `assert x == y` instead of `self.assertEqual(x, y)`
- Colorized output with green PASSED / red FAILED markers
- Setup method: `setup_method(self)` runs before each test (ensures test isolation)
- Coverage reporting: `make test-cov` shows line-by-line coverage

**Unit Tests**:
- Most classes have solitary unit tests using test doubles/fakes
- `SelectReward` tests MUST be solitary (no dependencies)
- Game class is NOT unit tested (covered by integration tests)
- Test pattern: Create fake implementations of interfaces (see `ActivateGridFake` in test_activaton_pattern.py)
- Total: 147 unit tests

**Integration Tests**:
- Located in test/test_integration/
- Used for end-to-end scenario validation
- `test_complete_game_to_finish_state` tests full game flow including end-game transitions
- Total: 7 integration tests

**Controlling Randomness**:
- Pile class and similar components must expose constructor parameters to control randomness
- Use `random_seed` parameter: `Pile(visible, hidden, random_seed=42)`
- Same seed → deterministic behavior (for testing)
- Different seeds → different shuffle results (verified in tests)

## Code Standards

### Type Annotations
- **Strict mypy compliance required** (`mypy --strict` must pass with no errors)
- Type annotate all functions, methods, and variables
- Exception: `Any` is permitted ONLY when handling JSON data
- Use `from __future__ import annotations` for forward references

### Assertions
- Use assertions for preconditions and invariants (e.g., `assert self._selected is False`)
- Follow existing assertion patterns in the codebase

### Pylint Configuration
The project disables:
- missing-module-docstring
- missing-class-docstring
- missing-function-docstring
- too-few-public-methods

Similarity checking is configured with 6-line minimum.

## Implementation Architecture

### Class Hierarchy

**TerraFuturaInterface** (abstract base class):
- Defines public API as ABC with @abstractmethod decorators
- Game class implements this interface
- Usage: `class Game(TerraFuturaInterface)`

**Card-Effect Integration**:
- Card has optional `_upper_effect` and `_lower_effect` (Effect | None)
- `check_lower()` delegates to `_lower_effect.check_input()`
- `check_upper()` delegates to `_upper_effect.check_input()`
- `has_assistance()` checks both effects
- Use TYPE_CHECKING to avoid circular imports

**Grid System**:
- Each player has their own Grid (stored in Game as `dict[int, Grid]`)
- GridPosition: immutable (x, y) with 0-2 range
- Supports row/column retrieval for cross-pattern activation

### State Management

**Game State Machine:**
```
TakeCardNoCardDiscarded → TakeCardCardDiscarded → ActivateCard
→ SelectReward → SelectActivationPattern → SelectScoringMethod → Finish
```

**State Serialization:**
Every class implements `state() -> str` returning JSON. Used for:
- Observer notifications
- Debugging and inspection
- Integration test verification

### Resource & Pollution System

**Resource Storage:**
- Stored ON cards that produced them: `Card._resources: dict[Resource, int]`
- Can be pulled from ANY active card for payment
- 7 types: YELLOW, RED, GREEN (raw), GOODS, FOOD, CONSTRUCTION (products), MONEY

**Pollution Mechanics:**
- Two placement options: pollution_space (safe, -1 VP) or center (deactivates card)
- Inactive cards: effects disabled, resources inaccessible, don't count for scoring
- Check with `card.is_active()` before using card

### Effect System (Composite Pattern)

**Effect Interface:**
```python
def check_input(inputs: list[Resource], outputs: list[Resource], pollution_int: int) -> bool
def has_assistance() -> bool
```

**Implementations:**
- TransformationFixed: Fixed transformations (e.g., 2 YELLOW → 1 GOODS)
- ArbitraryBasic: Flexible gain (any raw material or money)
- EffectOr: Composite for choices (horizontal line on cards)

**Usage:**
```python
card = Card(
    lower_effect=TransformationFixed([Resource.YELLOW], [Resource.GOODS]),
    upper_effect=ArbitraryBasic()
)
```

### Testing Patterns

**Solitary Tests (SelectReward):**
- No external dependencies
- Tests class in complete isolation
- Example: test/test_select_reward.py

**Sociable Tests (Most other classes):**
- Use real dependencies where appropriate
- Use test doubles for complex dependencies
- Example: ProcessAction uses lambda for effect execution

**Integration Tests (Game flow):**
- End-to-end scenarios in test/test_integration/
- Test complete game playthroughs
- Game class ONLY tested here (no unit tests)

### Factory Pattern

**CardFactory:**
- `create_card_from_dict(data)`: Create from dict with optional effects
- `create_card_from_json(json_str)`: Parse JSON and create card
- `create_level_i_card(id)`, `create_level_ii_card(id)`: Card generators

**EffectFactory:**
- `create_effect_from_dict(data)`: Recursive effect creation
- Supports nested EffectOr compositions

**PileFactory:**
- `create_level_i_pile()`, `create_level_ii_pile()`: Full deck creation
- Default sizes: Level I = 4 visible + 23 hidden, Level II = 4 visible + 24 hidden

## Implementation Notes

**Atomic Operations**:
Complex action classes (MoveCard, ProcessAction) validate ALL constraints before making ANY state changes. Pre-validate, then execute atomically.

**Circular Import Handling**:
Use TYPE_CHECKING for forward references:
```python
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.effect import Effect
```

**Constructors for Testability**:
All classes accept full configuration via constructor (e.g., Pile accepts visible/hidden cards and random_seed).

**Player Identification**:
Players are represented as integer IDs (0, 1, 2, ...). No Player class - use int throughout.

**Card Position Indexing**:
In Pile visible cards: index 0 = newest, index 3 = oldest (farthest from deck).

**Grid Coordinates**:
GridPosition(x, y) where both x and y are in range [0, 2] for 3×3 grid.

## Implementation Status (as of 2025-11-23)

### ✅ Fully Implemented:

**Core Gameplay:**
- Card placement and movement (MoveCard)
- Cross-pattern activation (ProcessAction)
- Resource management (7 types)
- Pollution mechanics (space and center)
- Player rotation and turn management
- Grid validation (3×3 constraints)

**End-Game Flow:**
- SelectActivationPattern state and transitions
- Pattern application logic (Grid.get_pattern_positions)
- Multi-player coordination (all players must complete phases)
- SelectScoringMethod state and transitions
- Finish state
- Final score calculation using selected methods

**Testing:**
- 154 tests (147 unit + 7 integration)
- pytest framework with colorized output
- 92% code coverage
- Complete game flow tested end-to-end

### ⚠️ Partially Implemented:

**Effect System:**
- ✅ Effect classes exist (TransformationFixed, ArbitraryBasic, EffectOr)
- ✅ Cards reference effects
- ❌ ProcessAction uses placeholder lambda, not real effects
- **Impact:** Effects don't actually execute during activation

**Activation Pattern:**
- ✅ Pattern selection works
- ✅ Pattern application logic implemented
- ⚠️ Uses fixed anchor GridPosition(1,1)
- **Future:** Player should choose anchor position

### ❌ Not Implemented (Intentional - Simplified Version):

**Assistance Mechanic:**
- ProcessActionAssistance class (doesn't exist)
- EffectAssistance class (doesn't exist)
- SelectReward integration with Game (orphan class)
- Assistance in Starting card
- ActivateCard → SelectReward → ActivateCard transitions

**Note:** SelectReward class EXISTS with 12 solitary unit tests, but is not integrated.

**Reason:** Per UML comment: "Simplified rules, no Assistance card"

### 🔮 Future Implementation Needs:

1. Real card data from game rules (currently placeholders)
2. Effect execution in ProcessAction (replace lambda)
3. Player-selectable pattern anchor
4. Assistance mechanic (if required)
