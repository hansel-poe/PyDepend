### How to Setup

```bash
# Install ANTLR4 tool
pip install antlr4-tools

cd pydepend

# Generate Python parser from grammar
antlr4 -Dlanguage=Python3 PyDepend.g4 -o gen -visitor -no-listener

# Run the main program
python3 -m src.ui.main

# Or directly
python3 src/ui/main.py
```

### Run Tests

```
cd pydepend

python3 -m unittest -v
```
