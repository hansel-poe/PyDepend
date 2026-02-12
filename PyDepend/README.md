### How to Setup

```bash
# From the repo root (Project1Group6/):

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install the project in editable mode
pip install -e .

# Install ANTLR4 tools (needed to regenerate the parser)
pip install antlr4-tools
```

### Regenerate Parser (only needed if you change the grammar)

```bash
antlr4 -Dlanguage=Python3 PyDepend/PyDepend.g4 -o gen -visitor -no-listener
```

### Run the Program

```bash
python3 -m PyDepend.src.ui.main
```

### Run Tests

```bash
python3 -m unittest -v
```
