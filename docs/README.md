# Turing Machine Simulator — Documentation

This directory contains comprehensive documentation for the Turing machine simulator.

## Quick Navigation

### For Users

- **[USAGE.md](USAGE.md)** — Start here!
  - How to run the simulator
  - Command-line examples
  - How to create custom machines
  - Troubleshooting tips

- **[JSON_SCHEMA.md](JSON_SCHEMA.md)** — Configuration reference
  - JSON format specification
  - Field descriptions and constraints
  - Common patterns and edge cases
  - Validation rules

### For Developers

- **[ARCHITECTURE.md](ARCHITECTURE.md)** — Internal design
  - Data structures and algorithms
  - Design decisions and rationale
  - Performance characteristics
  - Future extension possibilities

## Quick Start

1. **Run a built-in example**:
   ```bash
   python3 tm.py machines/palindrome.json "101" --trace
   ```

2. **Create a new machine**:
   - Copy `machines/template.json`
   - Edit states and transitions
   - Run with your input

3. **Read the docs**:
   - Usage guide: [USAGE.md](USAGE.md)
   - JSON format: [JSON_SCHEMA.md](JSON_SCHEMA.md)
   - Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

## Example Machines

The `machines/` directory includes:

- **palindrome.json** — Binary palindrome checker
- **successor.json** — Binary number increment
- **template.json** — Blank template for new machines

## File Organization

```
/home/bobby/cscc63/TM/
├── README.md              # Formal Turing machine definition
├── tm.py                  # Main simulator (core code)
├── docs/
│   ├── README.md          # This file
│   ├── USAGE.md           # User guide
│   ├── ARCHITECTURE.md    # Implementation details
│   └── JSON_SCHEMA.md     # Configuration reference
└── machines/
    ├── template.json      # Blank template
    ├── palindrome.json    # Example: palindrome checker
    └── successor.json     # Example: binary increment
```

## Support

### Questions?

- **How do I use it?** → See [USAGE.md](USAGE.md)
- **What's the JSON format?** → See [JSON_SCHEMA.md](JSON_SCHEMA.md)
- **How does it work internally?** → See [ARCHITECTURE.md](ARCHITECTURE.md)

### Found a bug?

Check [USAGE.md#Troubleshooting](USAGE.md#troubleshooting) for common issues.

---

**Last updated**: May 18, 2026
