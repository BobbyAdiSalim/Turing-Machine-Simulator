# Turing Machine Simulator — Architecture & Implementation

## Overview

This document describes the internal design of the Turing machine simulator, including the core data structures, algorithms, and design decisions.

## Formal Definition

The simulator implements the formal definition of a Turing machine from the README:

**M = (Q, Σ, Γ, δ, q₀, qₐccₑₚₜ, qᵣₑⱼₑcₜ)**

Where:
- **Q**: Set of states
- **Σ**: Input alphabet (does not contain blank symbol)
- **Γ**: Tape alphabet (contains blank symbol and Σ as a subset)
- **δ**: Transition function `Q × Γ → Q × Γ × {L, R}`
- **q₀**: Start state
- **qₐccₑₚₜ**: Accept state
- **qᵣₑⱼₑcₜ**: Reject state (must differ from qₐccₑₚₜ)

## Architecture Components

### 1. **Tape Class**

Represents the semi-infinite tape with:

#### Data Structure
```python
cells: Dict[int, str]  # Sparse storage: only non-blank cells
head: int              # Current head position (0 = leftmost)
blank: str             # Blank symbol (conventionally "_")
```

#### Design Rationale: Sparse Representation

We use a dictionary instead of a list/array because:
- The tape is semi-infinite; an array would be impractical
- Most cells remain blank; sparse storage saves memory
- Dictionary access is O(1) amortized
- We only store explicitly-written symbols; reading an unset cell returns the blank symbol

#### Key Operations

| Operation | Time | Description |
|-----------|------|-------------|
| `read()` | O(1) | Get symbol at head position; returns blank if not stored |
| `write(symbol)` | O(1) | Write symbol at head; omit if blank (keep sparse) |
| `move_left()` | O(1) | Move head left; blocked at position 0 |
| `move_right()` | O(1) | Move head right (unbounded) |
| `initialize_with_input(string)` | O(n) | Load input string onto tape from position 0 |
| `get_snapshot()` | O(1) | Return visual representation for debugging |

#### Left Boundary Protection

```python
def move_left(self) -> None:
    if self.head > 0:
        self.head -= 1
    # Head stays at 0 if already at leftmost position
```

This implements the formal rule: "If M ever tries to move its head to the left off the left-hand end of the tape, the head stays in the same place for that move."

---

### 2. **TransitionRule Class**

A simple dataclass representing a single transition:

```python
@dataclass
class TransitionRule:
    from_state: str       # Starting state q
    read_symbol: str      # Symbol σ ∈ Γ
    to_state: str         # Destination state q'
    write_symbol: str     # Symbol to write σ' ∈ Γ
    move: str             # Direction: 'L' or 'R'
```

**Purpose**: Encapsulates δ(q, σ) = (q', σ', d)

**Design**: Immutable dataclass for clarity; stored in transition table indexed by `(from_state, read_symbol)` tuple.

---

### 3. **TuringMachine Class**

Core machine definition; validates and stores the 7-tuple.

#### Initialization and Validation

```python
def __init__(self, config: Dict):
    # Parse configuration
    self.states = set(config["states"])
    self.sigma = set(config["input_alphabet"])
    self.gamma = set(config["tape_alphabet"])
    self.q0 = config["start_state"]
    self.qaccept = config["accept_state"]
    self.qreject = config["reject_state"]
    
    # Validate
    self._validate_config()
    
    # Build transition table
    self._build_transition_table(config["transitions"])
```

#### Validation Checks

The `_validate_config()` method verifies:
1. All special states (q₀, qₐccₑₚₜ, qᵣₑⱼₑcₜ) exist in Q
2. q₀ ≠ qₐccₑₚₜ ≠ qᵣₑⱼₑcₜ (distinct states)
3. Blank symbol `_` is in Γ
4. Σ ⊆ Γ (input alphabet is subset of tape alphabet)

Errors are collected and reported together for easier debugging.

#### Transition Table

```python
delta: Dict[Tuple[str, str], TransitionRule]
```

Maps `(state, symbol)` pairs to transition rules. Lookup is O(1):

```python
def get_transition(self, state: str, symbol: str) -> Optional[TransitionRule]:
    return self.delta.get((state, symbol))
```

If no transition exists, the machine implicitly rejects (per formal definition).

#### Input Validation

```python
def validate_input(self, input_string: str) -> bool:
    return all(symbol in self.sigma for symbol in input_string)
```

Ensures input alphabet constraint is satisfied.

---

### 4. **ExecutionTrace Class**

Optional tracing system for debugging and visualization.

#### Data Structure

```python
steps: List[Dict]  # Each step records state, symbol, tape snapshot, transition
```

#### Trace Entry Format

```python
{
    "step": 0,
    "state": "q0",
    "read_symbol": "1",
    "tape_head_pos": 0,
    "transition": "δ(q0, 1) → (q1, X, R)",
    "tape_snapshot": "{0:1, 1:0, 2:1}"
}
```

#### Tape Snapshot Representation

For clarity, non-blank tape cells are shown as `{position: symbol}`:
- `{0:1, 1:0}` means position 0 has '1', position 1 has '0'
- `[empty]` means tape is all blanks
- This avoids printing huge blank arrays

#### Performance

Tracing adds O(steps) space and O(steps) time. Disabled by default; only enabled with `--trace` flag.

---

### 5. **Simulator Class**

Main execution engine; orchestrates simulation.

#### Execution Loop

```python
def run(self, input_string: str, record_trace: bool = False) -> Tuple[bool, str]:
    # Initialize
    tape.initialize_with_input(input_string)
    current_state = machine.q0
    step = 0
    
    while step < MAX_STEPS:
        # Read current symbol
        symbol = tape.read()
        
        # Record trace (before halting check)
        if record_trace:
            trace.record_step(step, current_state, symbol, tape)
        
        # Check halt conditions
        if current_state == machine.qaccept:
            return (True, "ACCEPT")
        if current_state == machine.qreject:
            return (False, "REJECT")
        
        # Look up and apply transition
        transition = machine.get_transition(current_state, symbol)
        if transition is None:
            # No transition: implicitly reject
            return (False, "REJECT")
        
        # Execute transition: write, move, update state
        tape.write(transition.write_symbol)
        if transition.move == 'L':
            tape.move_left()
        else:
            tape.move_right()
        current_state = transition.to_state
        step += 1
```

#### Halting Semantics

The machine halts immediately upon entering qₐccₑₚₜ or qᵣₑⱼₑcₜ. The halt check occurs **before** looking up the next transition, ensuring the machine doesn't execute transitions from accepting/rejecting states.

#### Safety Limits

A step counter (`MAX_STEPS = 100,000`) prevents infinite loops. If exceeded, the machine rejects and reports infinite loop detection.

#### Time Complexity

For input of length n:
- Tape initialization: O(n)
- Simulation: O(steps), typically O(n) to O(n²) depending on machine logic
- Overall: O(steps)

---

## Data Flow

### Initialization Phase

```
JSON Config File
      ↓
load_machine_config()
      ↓
TuringMachine.__init__()
      ├→ _validate_config()
      └→ _build_transition_table()
      ↓
Simulator.__init__()
```

### Execution Phase

```
Input String
      ↓
validate_input()
      ↓
Tape.initialize_with_input()
      ↓
Simulator.run()
      ├→ record_trace()  [optional]
      ├→ read()
      ├→ get_transition()
      ├→ apply(write, move, state)
      └→ repeat until halt
      ↓
Result: (accepted, message)
      ↓
print results + trace
```

---

## Design Decisions

### 1. Sparse Tape Representation

**Choice**: Dictionary instead of array

**Rationale**:
- Tape is semi-infinite; array size is unpredictable
- Most cells remain blank; sparse storage is efficient
- Lazy initialization avoids overhead for machines that don't use full tape

**Trade-off**: Slightly slower random access than arrays, but negligible for typical machines

### 2. Transition Table as Dictionary

**Choice**: `Dict[(state, symbol) → TransitionRule]` instead of 2D array

**Rationale**:
- Number of states and symbols varies; array size unclear
- Most transitions undefined (implicitly reject); sparse storage is efficient
- O(1) lookup is still fast

### 3. Step-by-Step Tracing

**Choice**: Optional tracing disabled by default

**Rationale**:
- Tracing adds overhead; not needed for all runs
- `--trace` flag enables when needed for debugging
- Decouples tracing from core simulation logic

### 4. Immediate Halt on Accept/Reject

**Choice**: Check for halt states before executing transitions from them

**Rationale**:
- Matches formal definition: computation halts upon entering qₐccₑₚₜ or qᵣₑⱼₑcₜ
- Prevents undefined behavior if transitions are accidentally defined from halt states

### 5. Implicit Rejection on Undefined Transitions

**Choice**: If `δ(q, σ)` is undefined, reject (not error out)

**Rationale**:
- Formal definition: if δ is partial, undefined transitions lead to rejection
- Common convention in Turing machine theory
- Allows machines to reject large input classes with minimal transitions

### 6. JSON Configuration

**Choice**: JSON instead of custom DSL or text format

**Rationale**:
- Widely supported, easy to parse (built-in `json` module)
- Human-readable but machine-parseable
- Extensible for future features (comments, metadata)
- Schema is clear and simple

---

## Error Handling

### Configuration Errors

**Detection**: During `TuringMachine.__init__()`

**Examples**:
- Undefined states in transitions
- Symbols not in alphabet
- Missing required fields

**Handling**: Raise `ValueError` with clear message listing all errors

### Input Errors

**Detection**: In `Simulator.run()`

**Example**: Input symbol not in Σ

**Handling**: Raise `ValueError`; caught in CLI and reported to user

### Runtime Errors

**Detection**: During execution loop

**Examples**:
- No transition defined (handled implicitly as rejection)
- Infinite loop (detected via step counter)

**Handling**: Infinite loops return special reject message; undefined transitions implicitly reject

---

## Code Structure

```
tm.py
├── TransitionRule (dataclass)
├── Tape (class)
├── TuringMachine (class)
├── ExecutionTrace (class)
├── Simulator (class)
├── load_machine_config() (function)
├── main() (function)
└── __main__ (entry point)
```

### Separation of Concerns

- **Tape**: Manages tape state and head operations
- **TuringMachine**: Stores definition (7-tuple) and validates it
- **Simulator**: Orchestrates execution
- **ExecutionTrace**: Handles optional tracing
- **CLI functions**: Interface between user and simulation

### Testability

Each class is independently testable:
```python
# Test tape operations
tape = Tape()
tape.write("0")
assert tape.read() == "0"

# Test machine validation
config = {...}
machine = TuringMachine(config)  # Validates config

# Test simulation
sim = Simulator(machine)
accepted, result = sim.run("101")
```

---

## Performance Characteristics

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Load config | O(t) | t = number of transitions |
| Initialize tape | O(n) | n = input length |
| Simulate | O(s) | s = number of steps; bounded by step limit |
| Record trace | O(s) | Optional; only when --trace enabled |
| **Overall** | **O(s)** | Dominated by simulation steps |

### Typical Performance

For a machine processing input of length n:
- Simple machines (e.g., single pass): O(n)
- Complex machines (e.g., nested loops): O(n²) or worse
- Maximum: Capped at 100,000 steps to prevent hangs

---

## Future Extensions

These design choices enable future enhancements:

1. **Multi-tape machines**: Add multiple Tape instances; adjust transition rules
2. **Nondeterministic machines**: Track multiple execution branches; modify Simulator
3. **Visualization**: Export trace to HTML/SVG; generate animation
4. **Machine composition**: Combine simple machines into larger ones
5. **Metrics**: Count transitions, measure coverage, analyze state graph
6. **Optimization**: Compile machine to native code; memoize repeated states

---

## Testing & Validation

### Manual Testing

See [USAGE.md](USAGE.md) for examples:

```bash
python tm.py machines/palindrome.json "101" --trace
python tm.py machines/successor.json "11" --trace
```

### Verification Checklist

- [ ] Empty input handled correctly
- [ ] Single-symbol input processed
- [ ] Long inputs execute efficiently
- [ ] Invalid input alphabet rejected
- [ ] Undefined transitions implicitly reject
- [ ] Halt states prevent further transitions
- [ ] Left boundary blocks head movement
- [ ] Trace output is accurate

---

## References

- **Formal definition**: See README.md for 7-tuple definition and computational model
- **JSON Schema**: See [JSON_SCHEMA.md](JSON_SCHEMA.md) for configuration format
- **Usage examples**: See [USAGE.md](USAGE.md) for practical examples
