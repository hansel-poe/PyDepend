import os

from PyDepend.src.parser.parse_to_ast import parse
from PyDepend.src.ast.program import RuntimeContext
from PyDepend.src.ast.evaluator import Evaluator

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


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

    # Evaluate
    print("Evaluating...")
    runtime = RuntimeContext()
    evaluator = Evaluator()
    program.accept(evaluator, runtime)

    # Print fetched dependencies
    print("-" * 50)
    print("Fetched dependencies from PyPI:")
    for env_name, env in runtime.envs.items():
        print(f"\nEnvironment: {env_name} (python={env.python_version})")
        print(f"  User packages: {list(env.user_def_dep.keys())}")
        for pkg, deps in env.fetched_dep.items():
            if deps:
                print(f"  {pkg} subdependencies:")
                for dep, specs in deps.items():
                    spec_str = ",".join(specs) if specs else "(any)"
                    print(f"    {dep} {spec_str}")
            else:
                print(f"  {pkg}: no subdependencies")
    print("-" * 50)

    # Print evaluator output
    if runtime.output:
        print("Program output:")
        for line in runtime.output:
            print(f"  {line}")


if __name__ == "__main__":
    main()
