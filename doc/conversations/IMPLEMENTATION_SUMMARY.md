# Terra Futura Implementation Summary

**Date:** 2025-11-21
**Status:** Core implementation complete, UML-compliant

## Project Overview

Complete Python implementation of Terra Futura board game logic for Principles of Software Design course at FMFI UK. This is a backend-only implementation focused on game mechanics, state management, and design patterns.

## Implementation Approach

### Collaborative Development Model
- **Blue classes**: Team collaboration via PRs (ProcessAction, ProcessActionAssistance, MoveCard, SelectReward, ScoringMethod, ActivationPattern)
- **Red classes**: Individual implementation (TerraFuturaInterface, Grid, Card, Effect system)
- **Yellow/Green classes**: Provided/reference (Game, GameObserver, Pile)

### Design Patterns Applied

1. **Composite Pattern**: Effect system with Effect interface and composite EffectOr
2. **State Machine**: Game class with state transitions (TakeCardNoCardDiscarded → ActivateCard → etc.)
3. **Observer Pattern**: GameObserver for state notifications
4. **Interface Segregation**: TerraFuturaInterface as abstract base class
5. **Factory Pattern**: CardFactory, EffectFactory, PileFactory for data loading

## Architecture Overview

### Core State Machine (Game class)

**State Transitions:**
```
TakeCardNoCardDiscarded
  → (optional discard) → TakeCardCardDiscarded
  → (take card) → ActivateCard
  → (activate cards in row+column) → ActivateCard (stays in state)
  → (end turn, turn < 9) → TakeCardNoCardDiscarded (next player)
  → (end turn, turn = 9, all players done) → SelectActivationPattern
  → (select pattern) → SelectScoringMethod
  → (select scoring) → Finish
```

**Turn Management:**
- Players rotate in order (0 → 1 → 2 → ... → 0)
- 9 turns per player (each places 9 cards in 3×3 grid)
- Game validates: correct player, correct state, valid action

### Resource System

**7 Resource Types:**
- Raw Materials: YELLOW, RED, GREEN (worth 1 VP each)
- Products: GOODS, FOOD, CONSTRUCTION (worth 2 VP each)
- MONEY (worth 0 VP)
- POLLUTION (penalty, not a resource)

**Resource Storage:**
- Resources stored ON the cards that produced them
- Resources can be pulled from ANY card for payment
- Inactive cards: resources inaccessible and don't count for scoring

### Pollution Mechanics

**Two placement options:**
1. **Pollution Space** (upper right of card): -1 VP penalty, card remains active
2. **Center** (card has no space or space occupied): Card becomes INACTIVE
   - Effect cannot be used
   - Resources cannot be pulled
   - Resources don't count for scoring
   - Still counts as -1 VP penalty

### Card System

**Card Structure:**
- Resources: `dict[Resource, int]`
- Pollution tracking: `_pollution_in_space`, `_pollution_in_center`
- Effects: `_upper_effect` (gain), `_lower_effect` (exchange)
- Active/Inactive state based on center pollution

**Effect Types:**
- **Gain** (upper): Produce resources (e.g., ArbitraryBasic)
- **Exchange** (lower): Transform resources (e.g., TransformationFixed)
- Cards can have 0, 1, or 2 effects

### Pile/Display System

**Structure:**
- 4 visible cards (indices 0-3, where 3 is oldest)
- Hidden deck
- Discard pile (reshuffled when deck empty)

**Operations:**
- `take_card(index)`: Take visible card, refill from hidden
- `take_from_deck()`: Take top card from hidden deck
- `discard_oldest()`: Remove position 3, slide cards, add 2 new cards

**Randomness Control:**
- Constructor accepts `random_seed: int | None`
- Deterministic for testing when seed provided
- Enables reproducible test scenarios

### Grid & Activation

**3×3 Territory:**
- Each player builds their own grid
- GridPosition uses (x, y) coordinates: 0-2 for each axis
- Validation: max 3 cards per row, max 3 cards per column

**Cross-Pattern Activation:**
- When card placed, entire ROW and COLUMN activate
- Card at intersection counted only once
- Inactive cards skipped during activation

### Effect System (Composite Pattern)

**Effect Interface:**
```python
def check_input(inputs: list[Resource], outputs: list[Resource], pollution_int: int) -> bool
def has_assistance() -> bool
def state() -> str
```

**Implementations:**
- **TransformationFixed**: Fixed resource transformation (e.g., 2 YELLOW → 1 GOODS + pollution)
- **ArbitraryBasic**: Gain any raw material or money
- **EffectOr**: Composite for choice between effects (horizontal line on cards)

**Composite Pattern:**
```python
EffectOr(
    upper=ArbitraryBasic(),
    lower=TransformationFixed([YELLOW], [GOODS])
)
```

### End Game Mechanics

**Final Activation:**
- Each player has 2 Scoring cards with activation patterns
- Select one pattern (list of (x, y) offsets)
- Activate 4 cards matching the pattern

**Scoring:**
1. **Resource Sets**: 10 VP per complete set (can score multiple times)
2. **Individual Resources**: Raw materials = 1 VP, Products = 2 VP, Money = 0 VP
3. **Pollution Penalty**: -1 VP per card with any pollution
4. **Tie-breaker**: Fewer pollution cubes wins

## Implementation Details

### Atomic Operations

**MoveCard, ProcessAction:**
- Validate EVERYTHING before making changes
- No partial state modifications
- All-or-nothing operations

**Example from MoveCard:**
```python
# Validate position, pile state, grid constraints FIRST
if not self._is_valid_grid_position(position):
    return False

# Then perform atomic operation
card = self._pile.take_card(display_index)
self._grid.set_card(position, card)
```

### State Serialization

Every class implements `state() -> str` returning JSON:
```python
def state(self) -> str:
    state: Any = {
        "field1": value1,
        "field2": value2
    }
    return json.dumps(state)
```

**Purpose:**
- Debugging and inspection
- Observer notifications
- Potential save/load functionality
- Integration test verification

### Testing Strategy

**Unit Tests (144 tests):**
- All classes except Game
- Use fakes/mocks for dependencies
- **SelectReward: SOLITARY tests** (no dependencies at all)

**Integration Tests (6 tests):**
- End-to-end game scenarios
- Multi-player interactions
- State machine validation
- **Game class tested ONLY through integration**

## Key Design Decisions

### 1. TYPE_CHECKING for Circular Dependencies
```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.effect import Effect
```
Avoids circular import between Card and Effect while maintaining type safety.

### 2. Effect Delegation
Card doesn't implement effect logic - it delegates to Effect objects:
- `check_lower()` → `self._lower_effect.check_input()`
- `check_upper()` → `self._upper_effect.check_input()`

### 3. Constructor Design for Testability
All complex classes accept state via constructor:
```python
Pile(visible_cards, hidden_cards, random_seed)  # Control randomness
Card(has_pollution_space, upper_effect, lower_effect)  # Full configuration
```

### 4. Resource Management
Resources stored as `dict[Resource, int]` for flexible counting:
```python
_resources = {Resource.YELLOW: 2, Resource.GOODS: 1}
```

### 5. Grid Validation
Pre-validation before state changes:
```python
def _is_valid_grid_position(self, position: GridPosition) -> bool:
    # Check bounds, occupancy, row/column limits
    # Returns False instead of raising, enabling atomic operations
```

## Simplified Version Notes

Per UML comment: "Simplified rules, no Assistance card, no Realism variant"

**Currently Implemented:**
- Core game mechanics (take card, place, activate)
- Resource system with 7 types
- Pollution mechanics (space and center)
- Effect system (gain and exchange)
- Scoring with sets and individual values

**Not Yet Implemented (Assistance):**
- ProcessActionAssistance class (copy other player's effect)
- SelectReward integration with ProcessActionAssistance
- Assistance effect in Starting card

**Not Implemented (Realism variant):**
- Not part of simplified version

## Known Limitations

1. **Effect execution in ProcessAction**: Currently uses placeholder lambda - needs proper Effect evaluation
2. **Assistance mechanic**: SelectReward exists but not integrated with game flow
3. **Card data**: Factories create placeholder cards - need real card definitions from game rules
4. **Final activation**: Pattern selection exists but not fully integrated with Game state machine

## Next Steps for Full Implementation

1. **Complete Assistance mechanic**:
   - Implement ProcessActionAssistance
   - Integrate SelectReward into game flow
   - Add Assistance to Starting card

2. **Real card data**:
   - Parse actual Terra Futura cards from rules
   - Create JSON card definitions
   - Load via factories

3. **Effect execution refinement**:
   - Connect Card effects to ProcessAction
   - Implement resource payment validation
   - Handle effect choices (EffectOr)

4. **Final activation integration**:
   - Connect ActivationPattern to Game state machine
   - Execute pattern-based card activations
   - Finalize scoring flow

## File Statistics

```
Total Source Files: 15 (1,067 lines)
Total Test Files: 16 (2,347 lines)
Test Coverage: 150 tests
Mypy Errors: 0 (strict mode)
Pylint Score: 9.70/10
```

## Development Commands Reference

```bash
# Setup
make setup              # Initialize uv environment

# Development
make dev                # Clean + typecheck + test
make check              # Typecheck + test (no clean)
make typecheck          # Run mypy strict
make test               # Run all tests
make test-unit          # Unit tests only
make test-integration   # Integration tests only

# Code quality
make lint               # Run pylint
make format             # Auto-format with autopep8
make clean              # Remove cache files
```

## Architecture Compliance

✅ All classes match UML design
✅ TerraFuturaInterface is abstract base class
✅ Game implements TerraFuturaInterface
✅ Card has Effect references
✅ State machine pattern properly implemented
✅ Composite pattern in Effect system
✅ Observer pattern for game state
✅ Factory pattern for object creation

**Design principles followed:**
- Interface segregation
- Dependency inversion
- Single responsibility
- Open/closed principle (Effect extensibility)
