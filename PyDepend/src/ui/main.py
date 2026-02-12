import os

from PyDepend.src.parser.parse_to_ast import parse
from PyDepend.src.ast.program import RuntimeContext
from PyDepend.src.ast.evaluator import Evaluator

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _format_stmts(stmts, indent=0):
    lines = []
    prefix = "  " * indent
    for i, stmt in enumerate(stmts):
        if hasattr(stmt, "then_block"):
            lines.append(f"{prefix}Stmt {i}: {stmt}")
            lines.append(f"{prefix}  then block:")
            lines.extend(_format_stmts(stmt.then_block, indent + 2))
            if stmt.else_block:
                lines.append(f"{prefix}  else block:")
                lines.extend(_format_stmts(stmt.else_block, indent + 2))
        elif hasattr(stmt, "block"):
            lines.append(f"{prefix}Stmt {i}: {stmt}")
            lines.append(f"{prefix}  body:")
            lines.extend(_format_stmts(stmt.block, indent + 2))
        else:
            lines.append(f"{prefix}Stmt {i}: {stmt}")
    return lines


def run_source(source: str) -> str:
    """Parse, evaluate, and format output for a PyDepend source string."""
    lines = []

    # Parse
    lines.append("Parsing...")
    program = parse(source)
    lines.append(f"AST: {program}")
    lines.append(f"Statements: {len(program.statements)}")
    lines.extend(_format_stmts(program.statements))
    lines.append("Done parsing.")
    lines.append("-" * 50)

    # Evaluate
    lines.append("Evaluating...")
    runtime = RuntimeContext()
    evaluator = Evaluator()
    program.accept(evaluator, runtime)

    # Fetched dependencies
    lines.append("-" * 50)
    lines.append("Fetched dependencies from PyPI:")
    for env_name, env in runtime.envs.items():
        lines.append(f"\nEnvironment: {env_name} (python={env.python_version})")
        lines.append(f"  User packages: {list(env.user_def_dep.keys())}")
        for pkg, deps in env.fetched_dep.items():
            if deps:
                lines.append(f"  {pkg} subdependencies:")
                for dep, specs in deps.items():
                    spec_str = ",".join(specs) if specs else "(any)"
                    lines.append(f"    {dep} {spec_str}")
            else:
                lines.append(f"  {pkg}: no subdependencies")
    lines.append("-" * 50)

    # Program output
    if runtime.output:
        lines.append("Program output:")
        for line in runtime.output:
            lines.append(f"  {line}")

    return "\n".join(lines)


def main() -> None:
    input_path = os.path.join(PROJECT_ROOT, "input.pydep")

    if not os.path.exists(input_path):
        print(f"Error: Input file not found: {input_path}")
        return

    with open(input_path, "r", encoding="utf-8") as f:
        source = f.read()

    print(run_source(source))


if __name__ == "__main__":
    main()
