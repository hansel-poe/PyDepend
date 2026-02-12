import os
import sys

# Add project root to path for imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.parser.parse_to_ast import parse


def main() -> None:
    input_path = os.path.join(PROJECT_ROOT, "input.pydep")

    if not os.path.exists(input_path):
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)

    # Read source
    print(f"Reading: {input_path}")
    with open(input_path, "r", encoding="utf-8") as f:
        source = f.read()

    print("-" * 50)

    # Parse
    print("Parsing...")
    program = parse(source)
    print(f"AST: {program}")
    print(f"Statements: {len(program.statements)}")

    def print_stmts(stmts, indent=0):
        prefix = "  " * indent
        for i, stmt in enumerate(stmts):
            if hasattr(stmt, "then_block"):
                print(f"{prefix}Stmt {i}: {stmt}")
                print(f"{prefix}  then block:")
                print_stmts(stmt.then_block, indent + 2)
                if stmt.else_block:
                    print(f"{prefix}  else block:")
                    print_stmts(stmt.else_block, indent + 2)
            elif hasattr(stmt, "block"):
                print(f"{prefix}Stmt {i}: {stmt}")
                print(f"{prefix}  body:")
                print_stmts(stmt.block, indent + 2)
            else:
                print(f"{prefix}Stmt {i}: {stmt}")

    print_stmts(program.statements)

    print("Done parsing.")
    print("-" * 50)


if __name__ == "__main__":
    main()
