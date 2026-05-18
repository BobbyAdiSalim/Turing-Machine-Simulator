# Turing Machine Simulator — Usage Guide

## Overview

This is a minimalist Turing machine simulator written in Python. It reads machine definitions from JSON files and executes them on input strings, reporting whether the machine accepts or rejects the input.

## Installation

No external dependencies required. Requires Python 3.6+.

```bash
# Optional: make the script executable
chmod +x tm.py
```

## Quick Start

### Basic Usage

```bash
python tm.py <machine_config.json> <input_string> [--trace]
```

### Examples

**Example 1: Check if "101" is a binary palindrome**
```bash
python tm.py machines/palindrome.json "101"
```

Expected output:
```
==================================================
Input: '101'
Machine: Binary Palindrome Checker
Result: ACCEPT
==================================================
```

**Example 2: Same with execution trace (shows each step)**
```bash
python tm.py machines/palindrome.json "101" --trace
```

Expected output includes detailed trace with state transitions, tape state, and head position at each step.

**Example 3: Increment a binary number**
```bash
python tm.py machines/successor.json "11"
```

This accepts any binary input and leaves the successor (n+1) on the tape.

### Non-palindrome example

```bash
python tm.py machines/palindrome.json "100" --trace
```

This will reject ("100" is not a palindrome) and show the trace.

## Input Format

### Machine Configuration (JSON)

Machine definitions are specified as JSON files with the following structure:

```json
{
  "name": "Machine Name",
  "description": "What this machine does",
  "states": ["q0", "q1", "q2", "qaccept", "qreject"],
  "input_alphabet": ["0", "1"],
  "tape_alphabet": ["0", "1", "_"],
  "start_state": "q0",
  "accept_state": "qaccept",
  "reject_state": "qreject",
  "transitions": [
    {
      "from": "q0",
      "symbol": "0",
      "to": "q1",
      "write": "0",
      "move": "R"
    }
  ]
}
```

For detailed JSON schema documentation, see [JSON_SCHEMA.md](JSON_SCHEMA.md).

### Input String

The input string provided on the command line can contain any symbols from the machine's **input alphabet**. For example:
- `"101"` for a machine with `input_alphabet: ["0", "1"]`
- `"aab"` for a machine with `input_alphabet: ["a", "b"]`

**Note:** The blank symbol (`_`) cannot appear in the input string—it's reserved for the tape.

## Output Format

### Result

The simulator outputs a simple result:
- **ACCEPT**: Machine entered the accept state
- **REJECT**: Machine entered the reject state or no transition was defined

Example:
```
==================================================
Input: '101'
Machine: Binary Palindrome Checker
Result: ACCEPT
==================================================
```

### Execution Trace (with --trace flag)

When you add `--trace` to your command, the simulator prints detailed step-by-step execution:

```
Step 0: State = q0, Read = '1'
  Head position: 0
  Tape contents: {0:1, 1:0, 2:1}
  Action: δ(q0, 1) → (q2, X, R)

Step 1: State = q2, Read = '0'
  Head position: 1
  Tape contents: {0:X, 1:0, 2:1}
  Action: δ(q2, 0) → (q2, 0, R)

[... more steps ...]
```

Each trace entry shows:
- **Step number**: Starting from 0
- **Current state**: Which state the machine is in
- **Read symbol**: What symbol was read from the tape at this position
- **Head position**: Position of the tape head
- **Tape contents**: Non-blank cells on the tape (e.g., `{0:1, 1:0}` means position 0 has '1', position 1 has '0')
- **Action**: The transition rule applied (or "HALT" if no transition found)

## Creating Custom Machines

### Step 1: Start with the template

Copy `machines/template.json`:
```bash
cp machines/template.json machines/my_machine.json
```

### Step 2: Define your machine

Edit the JSON file to define:
1. **States**: List all state names (must include start, accept, and reject states)
2. **Alphabets**:
   - `input_alphabet`: Symbols that can appear in input strings
   - `tape_alphabet`: Symbols that can appear on the tape (must include input alphabet + blank symbol `_`)
3. **Special states**: `start_state`, `accept_state`, `reject_state`
4. **Transitions**: List each transition rule with source state, read symbol, target state, write symbol, and move direction

### Step 3: Test it

```bash
python tm.py machines/my_machine.json "test_input" --trace
```

### Example: Simple machine that accepts "0" only

```json
{
  "name": "Accept Only Zero",
  "states": ["q0", "qaccept", "qreject"],
  "input_alphabet": ["0"],
  "tape_alphabet": ["0", "_"],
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
      "symbol": "_",
      "to": "qreject",
      "write": "_",
      "move": "R"
    }
  ]
}
```

Test:
```bash
python tm.py machines/simple.json "0"          # Should ACCEPT
python tm.py machines/simple.json ""           # Should REJECT
```

## Common Patterns

### Blank Symbol Convention

The blank symbol is always `_` (underscore). It represents an empty cell on the tape.

### Undefined Transitions

If there is no transition defined for `(current_state, current_symbol)`, the machine implicitly **rejects** (enters reject state).

### Left Boundary

If the machine tries to move left when the head is at position 0 (leftmost), the head **stays in place** (blocking the movement). The transition still happens, but the head doesn't move.

### Tape Initialization

The input string is placed on the tape starting at position 0 (leftmost), followed by blank symbols to the right. For example, input `"101"` creates:

```
Position:  0 1 2 3 4 5 ...
Symbol:    1 0 1 _ _ _ ...
           ^
         Head starts here
```

## Troubleshooting

### "Input contains symbols not in input alphabet"

The input string you provided has symbols that aren't in the machine's `input_alphabet`. Check:
1. The machine's `input_alphabet` in the JSON file
2. The input string you're passing

### "Configuration file not found"

The path to your JSON file is wrong. Use the correct relative or absolute path.

### "Malformed JSON"

Your JSON file has syntax errors. Check:
- All strings are quoted with double quotes
- All commas and braces are balanced
- No trailing commas in arrays

Use a JSON validator (e.g., `jq`, online validators) to debug.

### Machine rejects everything

Check your transition rules:
1. Are you defining transitions for all expected `(state, symbol)` pairs?
2. Is the path from `start_state` to `accept_state` reachable?
3. Does the input string match your `input_alphabet`?

Use `--trace` to see what states are visited and where the machine gets stuck.

### Infinite loop (steps exceed 100,000)

The machine is running without reaching accept/reject. This could mean:
- A state is unreachable from start
- A transition loop doesn't move toward accepting/rejecting
- The machine is stuck in a cycle

Use `--trace` to see where the loop is.

## Exit Codes

- **0**: Accepted (machine entered accept state)
- **1**: Rejected (machine entered reject state or ran out of transitions)

Useful for scripting:
```bash
python tm.py machines/palindrome.json "101" && echo "Accepted!" || echo "Rejected!"
```

## Tips & Tricks

### Rename input_symbol

In your trace output, you'll see what symbol is read. If you want clearer names, just use multi-character symbols in your alphabet (though the simulator treats each entry as a single "symbol" in the formal sense).

### Test with simple inputs first

When building a new machine, test with the simplest inputs first:
- Empty string: `""`
- Single symbol: `"0"` or `"1"`
- Then gradually increase complexity

### Use meaningful state names

State names are arbitrary but should reflect purpose:
- Good: `q_read_left`, `q_scan_right`, `q_check_match`
- Less helpful: `q0`, `q1`, `q2`

### Document your transitions

Use `"comment"` fields in transitions (ignored by simulator) to explain logic:
```json
{
  "from": "q0",
  "symbol": "0",
  "to": "q1",
  "write": "0",
  "move": "R",
  "comment": "Read 0, move right to scan for 1"
}
```

## Example Machines Included

### 1. Binary Palindrome Checker (`machines/palindrome.json`)

Checks if a binary string reads the same forwards and backwards.

**Input**: Binary string (0s and 1s)

**Accepts**: `"101"`, `"1"`, `"0"`, `""` (empty string)

**Rejects**: `"100"`, `"01"`, `"10"`

**Algorithm**: Compare first and last symbols, mark as processed, repeat for interior.

### 2. Binary Successor (`machines/successor.json`)

Computes n+1 for a binary number.

**Input**: Binary string representing a number

**Accepts**: Any binary input

**Output**: Leaves n+1 on the tape

**Algorithm**: Move to rightmost bit, flip 1→0 (propagating carry) or 0→1 (done).

---

For more technical details, see [ARCHITECTURE.md](ARCHITECTURE.md).
