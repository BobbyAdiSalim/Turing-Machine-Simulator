# Turing Machine Simulator — JSON Configuration Schema

## Overview

Turing machines are defined using JSON configuration files. This document specifies the exact schema and provides detailed examples.

## JSON Schema Reference

### Root Object

```json
{
  "name": string,
  "description": string,
  "states": string[],
  "input_alphabet": string[],
  "tape_alphabet": string[],
  "start_state": string,
  "accept_state": string,
  "reject_state": string,
  "transitions": TransitionRule[]
}
```

### Field Descriptions

#### `name` (string, optional)

A human-readable name for the machine. Displayed in output.

**Example**: `"Binary Palindrome Checker"`

**Constraints**: None (purely informational)

---

#### `description` (string, optional)

A longer description of what the machine computes or recognizes.

**Example**: `"Accepts binary strings that read the same forwards and backwards"`

**Constraints**: None (purely informational)

---

#### `states` (string[], required)

List of all state names. Must include `start_state`, `accept_state`, and `reject_state`.

**Example**:
```json
"states": ["q0", "q1", "q2", "qaccept", "qreject"]
```

**Constraints**:
- At least 3 states (start, accept, reject)
- State names are arbitrary strings (no spaces; use underscores or camelCase)
- Each state name must be unique
- Must be non-empty

**Naming Convention**: Use descriptive names:
- Good: `"q_initial"`, `"q_read_left"`, `"q_check_match"`
- Acceptable: `"q0"`, `"q1"` (traditional numbering)
- Avoid: Spaces, special characters (except `_` and digits)

---

#### `input_alphabet` (string[], required)

Symbols that can appear in input strings (formal Σ). Does **not** include the blank symbol.

**Example**:
```json
"input_alphabet": ["0", "1"]
```

**Constraints**:
- Cannot be empty
- Cannot include the blank symbol (`_`)
- All symbols must be strings
- Symbol names can be multi-character strings (e.g., `"a"`, `"START"`, `"ε"`) but are treated as atomic symbols

**Common Examples**:
- Binary: `["0", "1"]`
- DNA: `["A", "C", "G", "T"]`
- Custom: `["0", "1", "x"]` or `["true", "false"]`

---

#### `tape_alphabet` (string[], required)

Symbols that can appear on the tape (formal Γ). **Must include**:
- All symbols from `input_alphabet`
- The blank symbol `"_"`
- Any auxiliary symbols used in transitions

**Example**:
```json
"tape_alphabet": ["0", "1", "_", "X", "#"]
```

**Constraints**:
- Must include blank symbol `"_"`
- Must include all symbols from `input_alphabet`
- Cannot be empty

**Rationale**: During computation, machines often write markers (like `"X"` or `"#"`) to remember positions or track progress. These symbols must be in the tape alphabet but typically not in the input alphabet.

---

#### `start_state` (string, required)

The initial state when computation begins (formal q₀).

**Example**: `"q0"` or `"q_initial"`

**Constraints**:
- Must be in `states`
- Cannot be the same as `accept_state` or `reject_state`

---

#### `accept_state` (string, required)

The accepting state (formal qₐccₑₚₜ). Machine halts upon entering this state with result **ACCEPT**.

**Example**: `"qaccept"` or `"q_yes"`

**Constraints**:
- Must be in `states`
- Must be different from `reject_state`
- Machine should be reachable from `start_state` for interesting machines

---

#### `reject_state` (string, required)

The rejecting state (formal qᵣₑⱼₑcₜ). Machine halts upon entering this state with result **REJECT**.

**Example**: `"qreject"` or `"q_no"`

**Constraints**:
- Must be in `states`
- Must be different from `accept_state`

---

#### `transitions` (TransitionRule[], required)

List of transition rules. Each rule specifies `δ(q, σ) = (q', σ', d)`.

**Constraints**:
- Can be empty (machine immediately rejects on any input)
- Each transition rule must have all required fields

### TransitionRule Object

```json
{
  "from": string,
  "symbol": string,
  "to": string,
  "write": string,
  "move": string,
  "comment": string
}
```

#### `from` (string, required)

Source state of the transition (q in δ(q, σ)).

**Example**: `"q0"`

**Constraints**:
- Must be in `states`

---

#### `symbol` (string, required)

Symbol to read from tape (σ in δ(q, σ)).

**Example**: `"0"` or `"1"` or `"_"`

**Constraints**:
- Must be in `tape_alphabet`
- Can be any tape symbol, including blank `"_"`

---

#### `to` (string, required)

Destination state (q' in the output).

**Example**: `"q1"` or `"qaccept"`

**Constraints**:
- Must be in `states`

---

#### `write` (string, required)

Symbol to write at current head position (σ' in the output).

**Example**: `"0"` or `"1"` or `"_"` or `"X"`

**Constraints**:
- Must be in `tape_alphabet`
- Can differ from the read symbol (allows overwriting)

---

#### `move` (string, required)

Direction to move the head after writing (d ∈ {L, R}).

**Example**: `"L"` or `"R"`

**Constraints**:
- Exactly `"L"` (left) or `"R"` (right)
- Case-sensitive (not `"l"` or `"r"`)

---

#### `comment` (string, optional)

Human-readable explanation of the transition. Ignored by simulator; useful for documentation.

**Example**: `"Read 0, move right to scan for 1"`

**Constraints**: None (purely informational)

---

## Complete Example

```json
{
  "name": "Accept Strings Starting with 0",
  "description": "Accepts binary strings that start with 0",
  "states": ["q_start", "q_check", "qaccept", "qreject"],
  "input_alphabet": ["0", "1"],
  "tape_alphabet": ["0", "1", "_"],
  "start_state": "q_start",
  "accept_state": "qaccept",
  "reject_state": "qreject",
  "transitions": [
    {
      "from": "q_start",
      "symbol": "0",
      "to": "q_check",
      "write": "0",
      "move": "R",
      "comment": "First symbol is 0; check if blank follows"
    },
    {
      "from": "q_start",
      "symbol": "1",
      "to": "qreject",
      "write": "1",
      "move": "R",
      "comment": "First symbol is 1; reject"
    },
    {
      "from": "q_start",
      "symbol": "_",
      "to": "qreject",
      "write": "_",
      "move": "R",
      "comment": "Empty input; reject"
    },
    {
      "from": "q_check",
      "symbol": "0",
      "to": "q_check",
      "write": "0",
      "move": "R",
      "comment": "Skip remaining symbols"
    },
    {
      "from": "q_check",
      "symbol": "1",
      "to": "q_check",
      "write": "1",
      "move": "R",
      "comment": "Skip remaining symbols"
    },
    {
      "from": "q_check",
      "symbol": "_",
      "to": "qaccept",
      "write": "_",
      "move": "R",
      "comment": "Reached end; accept"
    }
  ]
}
```

---

## Validation Rules

The simulator performs the following validation checks:

### Configuration-Level Validation

1. **States exist**: `start_state`, `accept_state`, `reject_state` must all be in `states`
2. **Distinct halt states**: `accept_state ≠ reject_state`
3. **Alphabet subsets**: `input_alphabet ⊆ tape_alphabet`
4. **Blank symbol**: `"_"` must be in `tape_alphabet`

### Transition-Level Validation

For each transition:
1. **States exist**: `from` and `to` must be in `states`
2. **Symbols exist**: `symbol` and `write` must be in `tape_alphabet`
3. **Valid move**: `move` is exactly `"L"` or `"R"`

### Input Validation

When executing:
1. **Input symbols**: Each character of input must be in `input_alphabet`
2. **No blank in input**: Blank symbol `"_"` cannot appear in input string

---

## Common Patterns

### Pattern 1: Simple Accept/Reject

Minimal machine that accepts only one specific input:

```json
{
  "states": ["q0", "qaccept", "qreject"],
  "input_alphabet": ["0", "1"],
  "tape_alphabet": ["0", "1", "_"],
  "start_state": "q0",
  "accept_state": "qaccept",
  "reject_state": "qreject",
  "transitions": [
    {
      "from": "q0",
      "symbol": "0",
      "to": "qaccept",
      "write": "0",
      "move": "R"
    },
    {
      "from": "q0",
      "symbol": "1",
      "to": "qreject",
      "write": "1",
      "move": "R"
    },
    {
      "from": "q0",
      "symbol": "_",
      "to": "qreject",
      "write": "_",
      "move": "R"
    }
  ]
}
```

### Pattern 2: Linear Scan

Machine that scans through all input symbols:

```json
{
  "transitions": [
    {
      "from": "q0",
      "symbol": "0",
      "to": "q0",
      "write": "0",
      "move": "R",
      "comment": "Skip 0s moving right"
    },
    {
      "from": "q0",
      "symbol": "1",
      "to": "q0",
      "write": "1",
      "move": "R",
      "comment": "Skip 1s moving right"
    },
    {
      "from": "q0",
      "symbol": "_",
      "to": "qaccept",
      "write": "_",
      "move": "R",
      "comment": "Reached end; accept"
    }
  ]
}
```

### Pattern 3: Two-Pass (Left Scan, Right Scan)

Machine that scans right, then left:

```json
{
  "transitions": [
    {
      "from": "q0",
      "symbol": "0",
      "to": "q0",
      "write": "0",
      "move": "R",
      "comment": "First pass: move right"
    },
    {
      "from": "q0",
      "symbol": "_",
      "to": "q1",
      "write": "_",
      "move": "L",
      "comment": "Reached end; switch to leftward scan"
    },
    {
      "from": "q1",
      "symbol": "0",
      "to": "q1",
      "write": "0",
      "move": "L",
      "comment": "Second pass: move left"
    }
  ]
}
```

---

## Edge Cases & Gotchas

### Gotcha 1: Blank Symbol Name

The blank symbol is **exactly** `"_"` (underscore). Not:
- `"blank"`
- `" "` (space)
- `""` (empty string)
- `"␣"` (Unicode blank symbol)

**Correct**:
```json
"tape_alphabet": ["0", "1", "_"]
```

**Incorrect**:
```json
"tape_alphabet": ["0", "1", "blank"]  // ERROR: not recognized
```

### Gotcha 2: Forgetting Auxiliary Symbols

If transitions write symbols not in `input_alphabet`, add them to `tape_alphabet`:

**Correct**:
```json
{
  "input_alphabet": ["0", "1"],
  "tape_alphabet": ["0", "1", "_", "X", "Y"]  // Include X, Y
}
```

**Incorrect**:
```json
{
  "input_alphabet": ["0", "1"],
  "tape_alphabet": ["0", "1", "_"]  // ERROR: X, Y missing
}
```

### Gotcha 3: Direction Case Sensitivity

Move direction must be uppercase:

**Correct**:
```json
{"move": "L"}  // Uppercase L
{"move": "R"}  // Uppercase R
```

**Incorrect**:
```json
{"move": "l"}  // ERROR: lowercase
{"move": "Left"}  // ERROR: spelled out
```

### Gotcha 4: Incomplete Transitions

If a transition is undefined for `(state, symbol)` pair, machine implicitly rejects:

```json
{
  "from": "q0",
  "symbol": "0",
  "to": "q1",
  ...
}
// No transition for (q0, "1") → implicitly reject if read in q0
```

This is sometimes desired (to simplify machine definition) but can cause unexpected rejections.

### Gotcha 5: Accidental State Names

State names are strings; ensure they match exactly:

**Correct**:
```json
{
  "states": ["q0", "q1", "qaccept"],
  "start_state": "q0",
  ...
  "transitions": [
    {"from": "q0", ...}
  ]
}
```

**Incorrect**:
```json
{
  "states": ["q0", "q1", "qaccept"],
  "start_state": "q_0",  // ERROR: doesn't match "q0"
  ...
}
```

---

## Optional Fields

These fields are parsed but not validated by the simulator:

- `name`
- `description`
- `comment` (in transitions)

They exist for documentation and are not required for the simulator to work. You can omit them, but they're useful for humans reading the JSON.

---

## Schema Validation Tools

To validate your JSON before running the simulator:

### Using `jq` (command-line JSON tool)

```bash
jq empty machines/my_machine.json  # Checks if JSON is valid
jq . machines/my_machine.json      # Pretty-print JSON
```

### Using Python

```python
import json
with open('machines/my_machine.json') as f:
    config = json.load(f)  # Raises error if invalid JSON
```

### Online Validators

- [jsonlint.com](https://www.jsonlint.com/)
- [json.parser.online](https://json.parser.online/)

---

## Further Reading

- **Usage Guide**: See [USAGE.md](USAGE.md) for practical examples and command-line usage
- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md) for implementation details
- **Formal Definition**: See README.md for the mathematical definition of Turing machines
