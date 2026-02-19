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


def run_source(source: str) -> dict:
    """Parse, evaluate, and return structured output for a PyDepend source string.

    Returns dict with keys: debug, toml, tree, show
    """
    debug_lines = []

    # Parse
    debug_lines.append("Parsing...")
    program = parse(source)
    debug_lines.append(f"AST: {program}")
    debug_lines.append(f"Statements: {len(program.statements)}")
    debug_lines.extend(_format_stmts(program.statements))
    debug_lines.append("Done parsing.")
    debug_lines.append("-" * 50)

    # Evaluate
    debug_lines.append("Evaluating...")
    runtime = RuntimeContext()
    evaluator = Evaluator()
    program.accept(evaluator, runtime)

    # Fetched dependencies
    debug_lines.append("-" * 50)
    debug_lines.append("Fetched dependencies from PyPI:")
    for env_name, env in runtime.envs.items():
        debug_lines.append(f"\nEnvironment: {env_name} (python={env.python_version})")
        debug_lines.append(f"  User packages: {list(env.user_def_dep.keys())}")
        for pkg, deps in env.fetched_dep.items():
            if deps:
                debug_lines.append(f"  {pkg} subdependencies:")
                for dep, specs in deps.items():
                    spec_str = ",".join(specs) if specs else "(any)"
                    debug_lines.append(f"    {dep} {spec_str}")
            else:
                debug_lines.append(f"  {pkg}: no subdependencies")
    debug_lines.append("-" * 50)

    return {
        "debug": "\n".join(debug_lines),
        "toml": runtime.toml_results,
        "tree": runtime.tree_results,
        "show": "\n".join(runtime.show_output),
    }


def main() -> None:
    input_path = os.path.join(PROJECT_ROOT, "input.pydep")

    if not os.path.exists(input_path):
        print(f"Error: Input file not found: {input_path}")
        return

    with open(input_path, "r", encoding="utf-8") as f:
        source = f.read()

    result = run_source(source)

    print(result["debug"])

    if result["toml"]:
        print("\n=== TOML Output ===")
        for label, toml in result["toml"]:
            print(f"\n--- {label} ---")
            print(toml)

    if result["tree"]:
        print("\n=== Dependency Trees ===")
        for label, tree in result["tree"]:
            print(f"\n--- {label} ---")
            print(tree)

    if result["show"]:
        print("\n=== Show Output ===")
        print(result["show"])


if __name__ == "__main__":
    main()
