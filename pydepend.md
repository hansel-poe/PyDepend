# PyDepend

PyDepend is a domain-specific language (DSL) for managing and analyzing Python package dependencies. It lets you declare environments, add package requirements with version constraints, detect conflicts via PyPI, and resolve or remove problematic packages — all from a simple scripting syntax.

## Table of Contents

- [How to Run](#how-to-run)
- [DSL Reference](#dsl-reference)
  - [Statements](#statements)
  - [Expressions](#expressions)
  - [Control Flow](#control-flow)
- [GUI](#gui)
- [CLI](#cli)
- [Architecture](#architecture)
- [Testing](#testing)
- [Known Limitations](#known-limitations)

---

## How to Run

### Setup

```bash
# From the repo root (Project1Group6/):

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install the project in editable mode
pip install -e .
```

### Run the GUI

```bash
python3 -m PyDepend.src.ui.gui
```

### Run the CLI

The CLI reads from `PyDepend/input.pydep` by default:

```bash
python3 -m PyDepend.src.ui.main
```

### Run Tests

```bash
python3 -m unittest -v
```

or

```bash
python3 -m unittest PyDepend.test.ast.test_ast PyDepend.test.libs.test_pypi_fetcher PyDepend.test.parser.test_parser PyDepend.test.test_integration -v
```

### Regenerate the Parser (only if the grammar changes)

```bash
antlr4 -Dlanguage=Python3 PyDepend/PyDepend.g4 -o gen -visitor -no-listener
```

---

## DSL Reference

### Statements

#### `set` — Variable / Environment Assignment

Create a new environment or assign a value to a variable.

```
set ctx = env(python="3.11")       # create an environment
set r = analyze(ctx)               # assign analyze result
set versions = ["3.10", "3.11"]    # assign a list
```

#### `+=` — Add Package Requirement

Add a package with version constraints to an environment.

```
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
ctx += require("torch", "2.5")       # shorthand for ==2.5
```

Constraints follow PEP 440 syntax: `>=`, `<=`, `==`, `!=`, `~=`, `<`, `>`. Bare version numbers (e.g. `"2.5"`) are normalized to `==2.5`. Multiple constraints can be comma-separated: `">=1.26,<2.0"`.

#### `show` — Display Output

Print a value to the Show output panel.

```
show "hello"
show r.ok
show "status: " + r.ok
```

#### `output(env)` — Generate TOML

Produce a `pyproject.toml`-style dependency listing for the given environment.

```
output(ctx)
```

Example output:

```toml
[project]
name = "ctx"
requires-python = "3.11"

[project.dependencies]
numpy = ">=1.26,<2.0"
pandas = ">=2.0"
```

#### `outputTree(env)` — Generate Dependency Tree

Produce a visual dependency tree showing each user package, its resolved version, and its subdependencies fetched from PyPI.

```
outputTree(ctx)
```

Example output:

```
ctx (python=3.11)
├── numpy >=1.26,<2.0 (resolved: 2.2.3)
│   └── ...subdependencies...
└── pandas >=2.0 (resolved: 2.2.3)
    └── ...subdependencies...
```

#### `resolve(env, conflicts)` / `resolve(env, conflicts, strategy)` — Resolve Conflicts

Attempt to fix conflicts detected by `analyze()`.

```
resolve(ctx, r.conflicts)            # default "hard" strategy
resolve(ctx, r.conflicts, "soft")    # soft strategy
```

- **Hard** (default): Relaxes constraints on conflicting packages, re-fetches from PyPI, and removes packages that still conflict.
- **Soft**: Relaxes constraints on conflicting packages (sets them to unconstrained) but keeps all packages.

#### `delete(env, list)` — Remove Packages

Remove one or more packages from an environment.

```
delete(ctx, ["torch", "pandas"])     # delete specific packages
delete(ctx, r.conflicts)             # delete all conflicting packages
```

### Expressions

- `"string"` represents a string literal and returns a `str`.
- `varname` represents a variable reference and can return any type.
- `var.attr` represents attribute access (for example, `r.ok` or `r.conflicts`) and can return any type.
- `expr + expr` represents string concatenation and returns a `str`.
- `expr = expr` represents an equality comparison and returns a `bool`.
- `not expr` represents logical negation and returns a `bool`.
- `expr and expr` represents logical AND and returns a `bool`.
- `(expr)` represents a parenthesized expression and can return any type.
- `["a", "b"]` represents a list literal and returns a `list[str]`.
- `env(python="3.11")` creates an environment and returns an `Env`.
- `require("pkg", ">=1.0")` represents a package requirement and returns a tuple of `(str, str)`.
- `analyze(env)` analyzes an environment and returns an `AnalyzeObj`.
- `version(env, "pkg")` retrieves package constraints and returns a `list[str]`.
- `has(env, "pkg")` checks whether a package exists and returns a `bool`.

#### `analyze(env)`

Fetches subdependencies from PyPI for all packages in the environment and detects version conflicts. Returns an `AnalyzeObj` with:

- `r.ok` — `True` if no conflicts, `False` otherwise
- `r.conflicts` — list of conflicting package names (empty if ok)

```
set r = analyze(ctx)
show r.ok          # "True" or "False"
show r.conflicts   # e.g. "['torch']"
```

#### `has(env, "pkg")`

Returns `True` if the package exists in the environment, `False` otherwise. Useful for checking package state after resolve or delete operations.

```
if has(ctx, "numpy") {
    show "numpy is present"
}
```

#### `version(env, "pkg")`

Returns the list of user-defined constraints for a package. Returns an empty list if the package has no constraints.

```
show version(ctx, "numpy")    # e.g. "['>=1.26', '<2.0']"
```

### Control Flow

#### `if` / `else`

Conditional branching based on boolean expressions.

```
if r.ok {
    show "All good"
} else {
    show "Problems found"
}
```

Conditions can use `not`, `and`, `=`, `has()`, and parenthesized expressions:

```
if (has(ctx, "numpy") and not has(ctx, "flask")) {
    show "numpy present, flask absent"
}
```

#### `for` Loop

Iterate over a list of strings.

```
set versions = ["3.10", "3.11", "3.12"]
for v in versions {
    set e = env(python=v)
    e += require("numpy", ">=1.26")
    output(e)
}
```

The loop variable can be used as a `require()` constraint or `env()` python version:

```
set constraints = [">=1.0", ">=2.0"]
for c in constraints {
    set e = env(python="3.11")
    e += require("numpy", c)
    set r = analyze(e)
    show "numpy " + c + ": " + r.ok
}
```

---

## GUI

Launch with `python3 -m PyDepend.src.ui.gui`.

### Panels

- **Input** (left): Code editor for PyDepend scripts. Supports undo/redo.
- **Debug** (top-right): Shows the parsed AST, evaluation timing, environment summaries, fetched subdependencies, and any errors encountered during parsing or execution.
- **TOML Output** (middle-right): Displays `pyproject.toml`-format output from `output()` calls. A dropdown selects between environments when there are multiple (e.g. from for loops).
- **Dep Tree** (middle-right): Displays the dependency tree from `outputTree()` calls. Also has an environment selector dropdown.
- **Show** (bottom-right): Displays all output from `show` statements.

### Examples

The Examples dropdown in the toolbar contains 8 pre-built scripts:

Basic Analysis - Environment creation, require, analyze, output, outputTree |
Conflict Detection - Conflict detection and resolution with `resolve()` |
Multi-Version Loop - `for` loop iterating over Python versions |
Conditional Logic - `if`/`else`, `has()`, `version()`, `delete()` |
Resolve Strategies - Soft vs hard resolve strategies |
Delete Packages - Removing packages with `delete()` |
Complex Conflicts - Multi-step conflict resolution with fallback to delete |
Full Showcase Uses - every DSL construct: all 9 statements, all expression types, nested loops, nested conditionals, and/not/compare expressions

### Keyboard Shortcuts

- **Cmd+Enter** (macOS) or **Ctrl+Enter**: Run the current script

### Error Display

- Parse errors (syntax errors) appear in the Debug panel with line/column information.
- Runtime errors (undefined variables, missing environments, missing attributes) appear in the Debug panel with suggestions for how to fix them.
- The status label in the toolbar shows "Done" (green) on success or "N error(s)" (red) when errors occur.
- On error, partial results (any TOML/tree/show output produced before the error) are still displayed.

---

## CLI

Launch with `python3 -m PyDepend.src.ui.main`.

Reads from `PyDepend/input.pydep` and prints all output sections:

1. **Debug output**: AST dump, timing, environment summaries, fetched dependencies
2. **TOML Output**: All `output()` results, labeled by environment
3. **Dependency Trees**: All `outputTree()` results, labeled by environment
4. **Show Output**: All `show` statement output

---

## Architecture

### Two-Phase Pipeline

```
Source (.pydep) -> Parsing -> Evaluation -> Structured Output (debug, toml, tree, show, errors)
```

### Key Design Patterns

- **Visitor Pattern**: The Evaluator implements the Visitor interface to traverse the AST. Each statement and expression node has an `accept(visitor, param)` method. The `Evaluator` class provides concrete `visit_*` methods for all node types.

- **Node Hierarchy**:
  - `Node` (abstract base) → `Program`, `AnalyzeObj`, all statement classes
  - `Expr` (expression base) → `StringLit`, `VarRef`, `AttrRef`, `AddExpr`, `NotExpr`, `AndExpr`, `CompareExpr`, `ListLit`, `EnvCall`, `RequireCall`, `AnalyzeCall`, `VersionCall`, `HasCall`, `BooleanExpr`

### PyPI Integration

`PyPIFetcher` in `pypi_fetcher.py` handles all interaction with the PyPI JSON API:

- **`fetch_for_env(env)`**: For each package in the environment, resolves the best matching version from PyPI and fetches its subdependencies. Results are cached to avoid redundant API calls.
- **`detect_conflicts(env)`**: Collects all version constraints from both user-defined packages and their subdependencies. When a package is constrained from multiple sources, checks whether any PyPI version satisfies all combined constraints. Returns `(ok, conflicts)` where `conflicts` lists the user packages involved in incompatibilities.
- **Caching**: Package metadata and version data are cached in memory for the lifetime of the fetcher instance.

### Error Handling

The system provides three layers of error handling:

1. **Parse errors** (`PyDependSyntaxError`): Custom ANTLR error listeners capture lexer and parser errors with line/column information. Errors are collected rather than printed to stderr.

2. **Runtime errors** (`PyDependRuntimeError`): Clear error messages with suggestions for common mistakes:
   - Undefined variables: `"Undefined variable 'x'. Did you forget a 'set x = ...' statement?"`
   - Missing environments: `"environment 'ctx' not found. Available environments: [...]. Create one with: set ctx = env(python=\"3.11\")"`
   - Missing attributes: `"'r' has no attribute 'foo'. Available attributes: [...]"`

3. **Unexpected errors**: Caught at the top level with full context, including partial results collected before the error.

---

## Testing

`test_ast.py`
`test_parser.py`
`test_pypi_fetcher.py`
`test_integration.py`

Integration tests use mocked PyPI data for deterministic, offline execution. They cover:

- Basic analysis with no conflicts
- Conflict detection
- TOML and tree output formatting
- Output stream separation (show vs toml vs tree)
- Soft and hard resolve strategies
- Delete operations
- If/else branching
- For loops with multiple environments
- Nested conditionals after analysis
- `not` and `and` expressions in conditions
- `has()` and `version()` function calls
- String concatenation in show statements
- Empty environments
- The `run_source()` API return format

---

## Known Limitations

- **Network dependency**: `analyze()` requires an internet connection to fetch package data from PyPI. There is no offline mode or local package index support.
- **Caching scope**: PyPI responses are cached in memory per `PyPIFetcher` instance only. Restarting the program or running a new script in the GUI clears the cache.
- **No pip resolution**: Version resolution uses a simple "best match" approach rather than a full dependency solver like pip's. Complex transitive dependency chains may not resolve the same way pip would.
- **Subdependency depth**: Only one level of subdependencies is fetched. Transitive dependencies of subdependencies are not analyzed.
- **No numeric types**: The DSL only supports strings, booleans, and lists of strings. There are no integers or floating-point numbers.
- **No user-defined functions**: The DSL does not support defining custom functions or procedures.
- **Single `=` for comparison**: The DSL uses `=` for both assignment (in `set` statements) and equality comparison (in expressions). Context determines which is used.
- **List literals are string-only**: List literals like `["a", "b"]` can only contain string elements, not variables or expressions.
- **No `or` operator**: Only `and` and `not` are supported for boolean logic. To express `A or B`, use `not (not A and not B)`.
- **Conflict detection heuristics**: Conflict detection checks whether any single PyPI version satisfies all constraints on a package from multiple sources. It does not perform global constraint satisfaction across the entire dependency graph.
- **GUI threading**: The GUI runs PyPI fetches in a background thread. If a fetch hangs (e.g. network timeout), the GUI status will remain on "Running..." until the thread completes.
- **Platform extras**: PyPI dependency metadata with environment markers (e.g. `; sys_platform == "win32"`) is partially supported — only `extra` markers are filtered out, while platform-specific markers are included regardless of the current platform.
