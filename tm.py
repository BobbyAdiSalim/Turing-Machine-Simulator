#!/usr/bin/env python3
"""
Minimalist Turing Machine Simulator

A Python implementation of a single-tape Turing machine as defined by the 7-tuple:
(Q, Σ, Γ, δ, q0, qaccept, qreject)

This simulator reads machine definitions from JSON files and executes them on input strings.
The tape is semi-infinite (blocked on the left edge) with blank symbols represented as '_'.
"""

import json
import sys
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class TransitionRule:
    """Encapsulates a single transition rule: δ(state, symbol) → (new_state, write_symbol, move)"""

    from_state: str
    read_symbol: str
    to_state: str
    write_symbol: str
    move: str  # 'L' or 'R'

    def __repr__(self) -> str:
        return (
            f"δ({self.from_state}, {self.read_symbol}) → "
            f"({self.to_state}, {self.write_symbol}, {self.move})"
        )


class Tape:
    """
    Semi-infinite tape implementation with sparse storage (dictionary-based).

    The tape extends infinitely to the right but is blocked on the left edge.
    Position 0 is the leftmost position and cannot move further left.
    All positions are initialized to blank symbol '_' unless explicitly written.
    """

    def __init__(self, blank_symbol: str = "_"):
        """
        Initialize the tape.

        Args:
            blank_symbol: Symbol used for unwritten cells (conventionally '_')
        """
        self.blank = blank_symbol
        self.cells: Dict[int, str] = {}  # Sparse storage: only non-blank cells stored
        self.head = 0  # Head position; starts at position 0 (leftmost)

    def write(self, symbol: str) -> None:
        """Write a symbol at the current head position."""
        if symbol == self.blank:
            # Don't store blank symbols to keep tape sparse
            self.cells.pop(self.head, None)
        else:
            self.cells[self.head] = symbol

    def read(self) -> str:
        """Read the symbol at the current head position."""
        return self.cells.get(self.head, self.blank)

    def move_left(self) -> None:
        """Move head left, but stop at position 0 (left boundary protection)."""
        if self.head > 0:
            self.head -= 1
        # If head is already at 0, movement is blocked

    def move_right(self) -> None:
        """Move head right (no boundary on the right)."""
        self.head += 1

    def initialize_with_input(self, input_string: str) -> None:
        """Load an input string onto the tape starting at position 0."""
        self.cells.clear()
        self.head = 0
        for i, symbol in enumerate(input_string):
            if symbol != self.blank:
                self.cells[i] = symbol

    def get_snapshot(self, window_size: int = 15) -> str:
        """
        Return a visual snapshot of the tape around the head for debugging.

        Args:
            window_size: Number of cells to display on each side of the head

        Returns:
            String representation of tape with head marker (^)
        """
        left = max(0, self.head - window_size)
        right = self.head + window_size + 1

        tape_str = ""
        head_marker_pos = 0

        for i in range(left, right):
            symbol = self.cells.get(i, self.blank)
            tape_str += symbol
            if i == self.head:
                head_marker_pos = len(tape_str) - 1

        # Build the marker line
        marker_line = " " * head_marker_pos + "^"
        return f"Tape: {tape_str}\n       {marker_line}"

    def __repr__(self) -> str:
        """String representation of non-blank cells for inspection."""
        return f"Tape(head={self.head}, cells={dict(sorted(self.cells.items()))})"


class TuringMachine:
    """
    A Turing machine implementation following the formal definition:
    M = (Q, Σ, Γ, δ, q0, qaccept, qreject)

    Attributes:
        Q: Set of states
        sigma: Input alphabet (does not contain blank)
        gamma: Tape alphabet (contains blank and sigma as subset)
        delta: Transition function (represented as a dict of TransitionRule objects)
        q0: Start state
        qaccept: Accept state
        qreject: Reject state
    """

    def __init__(self, config: Dict):
        """
        Initialize Turing machine from configuration dictionary.

        Args:
            config: Dict with keys:
                - states: list of state names
                - input_alphabet: list of input symbols
                - tape_alphabet: list of tape symbols (must include blank '_')
                - start_state: starting state
                - accept_state: accepting state
                - reject_state: rejecting state
                - transitions: list of dicts with keys:
                    {from, symbol, to, write, move}

        Raises:
            ValueError: If configuration is invalid (missing states, symbols, etc.)
        """
        self.states: set = set(config.get("states", []))
        self.sigma: set = set(config.get("input_alphabet", []))
        self.gamma: set = set(config.get("tape_alphabet", ["_"]))
        self.q0: str = config.get("start_state")
        self.qaccept: str = config.get("accept_state")
        self.qreject: str = config.get("reject_state")
        self.blank: str = "_"

        # Validate configuration
        self._validate_config()

        # Build transition table from list of transition rules
        self.delta: Dict[Tuple[str, str], TransitionRule] = {}
        self._build_transition_table(config.get("transitions", []))

    def _validate_config(self) -> None:
        """Validate that configuration satisfies formal requirements."""
        errors = []

        if not self.q0:
            errors.append("Missing start_state")
        if not self.qaccept:
            errors.append("Missing accept_state")
        if not self.qreject:
            errors.append("Missing reject_state")
        if self.qaccept == self.qreject:
            errors.append("accept_state and reject_state must be different")

        if self.q0 not in self.states:
            errors.append(f"start_state '{self.q0}' not in states")
        if self.qaccept not in self.states:
            errors.append(f"accept_state '{self.qaccept}' not in states")
        if self.qreject not in self.states:
            errors.append(f"reject_state '{self.qreject}' not in states")

        if self.blank not in self.gamma:
            errors.append(f"Blank symbol '{self.blank}' not in tape_alphabet")
        if not self.sigma.issubset(self.gamma):
            errors.append("input_alphabet must be a subset of tape_alphabet")

        if errors:
            raise ValueError("Configuration errors:\n  " + "\n  ".join(errors))

    def _build_transition_table(self, transitions_list: List[Dict]) -> None:
        """
        Build the transition function from a list of transition rules.

        Args:
            transitions_list: List of dicts with keys {from, symbol, to, write, move}

        Raises:
            ValueError: If a transition references undefined states or symbols
        """
        for trans in transitions_list:
            from_state = trans.get("from")
            symbol = trans.get("symbol")
            to_state = trans.get("to")
            write_symbol = trans.get("write")
            move = trans.get("move")

            # Validation
            if from_state not in self.states:
                raise ValueError(
                    f"Transition references undefined state '{from_state}'"
                )
            if to_state not in self.states:
                raise ValueError(f"Transition references undefined state '{to_state}'")
            if symbol not in self.gamma:
                raise ValueError(f"Transition reads undefined symbol '{symbol}'")
            if write_symbol not in self.gamma:
                raise ValueError(f"Transition writes undefined symbol '{write_symbol}'")
            if move not in ("L", "R"):
                raise ValueError(
                    f"Invalid move direction '{move}' (must be 'L' or 'R')"
                )

            # Store transition indexed by (state, symbol) tuple
            key = (from_state, symbol)
            self.delta[key] = TransitionRule(
                from_state, symbol, to_state, write_symbol, move
            )

    def get_transition(self, state: str, symbol: str) -> Optional[TransitionRule]:
        """
        Look up a transition in the transition function.

        Args:
            state: Current state
            symbol: Symbol read from tape

        Returns:
            TransitionRule if defined, None if no transition (implicitly reject)
        """
        return self.delta.get((state, symbol))

    def validate_input(self, input_string: str) -> bool:
        """
        Check if input string contains only symbols from input alphabet.

        Args:
            input_string: String to validate

        Returns:
            True if valid, False otherwise
        """
        return all(symbol in self.sigma for symbol in input_string)


class ExecutionTrace:
    """Captures execution steps for debugging and visualization."""

    def __init__(self):
        """Initialize an empty trace."""
        self.steps: List[Dict] = []

    def record_step(
        self,
        step_num: int,
        state: str,
        symbol: str,
        tape: Tape,
        transition: Optional[TransitionRule] = None,
    ) -> None:
        """
        Record a single execution step.

        Args:
            step_num: Step number (0-indexed)
            state: Current state
            symbol: Symbol read at this step
            tape: Current tape state
            transition: Transition rule applied (if any)
        """
        self.steps.append(
            {
                "step": step_num,
                "state": state,
                "read_symbol": symbol,
                "tape_head_pos": tape.head,
                "transition": str(transition) if transition else "HALT (no transition)",
                "tape_snapshot": self._get_tape_repr(tape),
            }
        )

    def _get_tape_repr(self, tape: Tape) -> str:
        """Get a compact representation of non-blank tape contents."""
        if not tape.cells:
            return "[empty]"
        items = [f"{i}:{tape.cells[i]}" for i in sorted(tape.cells.keys())]
        return "{" + ", ".join(items) + "}"

    def print_trace(self) -> None:
        """Pretty-print the execution trace."""
        print("\n" + "=" * 70)
        print("EXECUTION TRACE")
        print("=" * 70)
        for step in self.steps:
            print(
                f"\nStep {step['step']}: State = {step['state']}, Read = '{step['read_symbol']}'"
            )
            print(f"  Head position: {step['tape_head_pos']}")
            print(f"  Tape contents: {step['tape_snapshot']}")
            print(f"  Action: {step['transition']}")
        print("\n" + "=" * 70)


class Simulator:
    """Main simulation engine that orchestrates machine execution."""

    def __init__(self, machine: TuringMachine):
        """
        Initialize the simulator.

        Args:
            machine: TuringMachine instance to simulate
        """
        self.machine = machine
        self.tape = Tape(blank_symbol=machine.blank)
        self.trace: Optional[ExecutionTrace] = None

    def run(self, input_string: str, record_trace: bool = False) -> Tuple[bool, str]:
        """
        Execute the Turing machine on the given input.

        Args:
            input_string: String to process (must contain only input alphabet symbols)
            record_trace: If True, record detailed execution steps

        Returns:
            Tuple (accepted: bool, result_str: str)
            - accepted is True if machine entered accept state, False if reject state
            - result_str is "ACCEPT" or "REJECT"
        """
        # Validate input
        if not self.machine.validate_input(input_string):
            raise ValueError(f"Input contains symbols not in input alphabet")

        # Initialize
        self.tape.initialize_with_input(input_string)
        current_state = self.machine.q0
        step_count = 0
        max_steps = 100000  # Safety limit to prevent infinite loops

        if record_trace:
            self.trace = ExecutionTrace()

        # Main execution loop
        while step_count < max_steps:
            # Read current symbol
            symbol = self.tape.read()

            # Look up transition
            transition = self.machine.get_transition(current_state, symbol)

            # Record trace before transition
            if self.trace:
                self.trace.record_step(step_count, current_state, symbol, self.tape, transition)

            # Check for halt conditions
            if current_state == self.machine.qaccept:
                return (True, "ACCEPT")
            if current_state == self.machine.qreject:
                return (False, "REJECT")

            if transition is None:
                # No transition defined: implicitly reject
                if self.trace:
                    self.trace.record_step(
                        step_count, current_state, symbol, self.tape, None
                    )
                return (False, "REJECT")

            # Apply transition: write, move, change state
            self.tape.write(transition.write_symbol)
            if transition.move == "L":
                self.tape.move_left()
            else:  # 'R'
                self.tape.move_right()
            current_state = transition.to_state

            step_count += 1

        # Safety: max steps exceeded (infinite loop detected)
        return (False, f"REJECT (infinite loop detected after {max_steps} steps)")


def load_machine_config(config_file: str) -> Dict:
    """
    Load Turing machine configuration from a JSON file.

    Args:
        config_file: Path to JSON configuration file

    Returns:
        Configuration dictionary

    Raises:
        FileNotFoundError: If config file does not exist
        json.JSONDecodeError: If JSON is malformed
    """
    try:
        with open(config_file, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Configuration file '{config_file}' not found.", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Malformed JSON in '{config_file}': {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Command-line interface for the Turing machine simulator."""
    if len(sys.argv) < 3:
        print("Usage: python tm.py <config.json> <input_string> [--trace]")
        print("\nExamples:")
        print("  python tm.py machines/palindrome.json '101'")
        print("  python tm.py machines/palindrome.json '101' --trace")
        sys.exit(1)

    config_file = sys.argv[1]
    input_string = sys.argv[2]
    record_trace = "--trace" in sys.argv

    try:
        # Load and validate configuration
        config = load_machine_config(config_file)
        machine = TuringMachine(config)

        # Run simulation
        simulator = Simulator(machine)
        accepted, result = simulator.run(input_string, record_trace=record_trace)

        # Output result
        print(f"\n{'='*50}")
        print(f"Input: '{input_string}'")
        print(f"Machine: {config.get('name', 'Unnamed')}")
        print(f"Result: {result}")
        print(f"{'='*50}\n")

        # Print trace if requested
        if record_trace and simulator.trace:
            simulator.trace.print_trace()

        sys.exit(0 if accepted else 1)

    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
