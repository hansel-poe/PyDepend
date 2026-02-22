import os
import time
import traceback

from PyDepend.src.parser.parse_to_ast import parse, PyDependSyntaxError
from PyDepend.src.ast.program import RuntimeContext
from PyDepend.src.ast.evaluator import Evaluator
from PyDepend.src.ast.values import PyDependRuntimeError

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


def _format_env_summary(runtime):
    """Format a summary of all environments after evaluation."""
    lines = []
    if not runtime.envs:
        lines.append("  (no environments created)")
        return lines
    for env_name, env in runtime.envs.items():
        lines.append(f"  {env_name} (python={env.python_version})")
        if env.user_def_dep:
            for pkg, constraints in env.user_def_dep.items():
                spec = ",".join(constraints) if constraints else "*"
                ver = env.resolved_versions.get(pkg, "")
                ver_str = f" -> {ver}" if ver else ""
                lines.append(f"    {pkg} {spec}{ver_str}")
        else:
            lines.append("    (no packages)")
    return lines


def run_source(source: str) -> dict:
    """Parse, evaluate, and return structured output for a PyDepend source string.

    Returns dict with keys: debug, toml, tree, show, errors
    """
    debug_lines = []
    errors = []

    # ── Parse ──
    t0 = time.time()
    debug_lines.append("Parsing...")
    try:
        program = parse(source)
    except PyDependSyntaxError as e:
        debug_lines.append("")
        debug_lines.append("PARSE ERROR:")
        for err in e.errors:
            debug_lines.append(f"  {err}")
            errors.append(err)
        debug_lines.append("")
        debug_lines.append("Hint: Check for missing quotes, brackets, or braces.")
        return {
            "debug": "\n".join(debug_lines),
            "toml": [],
            "tree": [],
            "show": "",
            "errors": errors,
        }

    parse_ms = (time.time() - t0) * 1000
    debug_lines.append(f"AST: {program}")
    debug_lines.append(f"Statements: {len(program.statements)}")
    debug_lines.extend(_format_stmts(program.statements))
    debug_lines.append(f"Done parsing. ({parse_ms:.0f}ms)")
    debug_lines.append("-" * 50)

    # ── Evaluate ──
    debug_lines.append("Evaluating...")
    t1 = time.time()
    runtime = RuntimeContext()
    evaluator = Evaluator()
    try:
        program.accept(evaluator, runtime)
    except PyDependRuntimeError as e:
        eval_ms = (time.time() - t1) * 1000
        debug_lines.append("")
        debug_lines.append(f"RUNTIME ERROR ({eval_ms:.0f}ms):")
        debug_lines.append(f"  {e}")
        errors.append(str(e))
        # Still show partial results collected before the error
        debug_lines.append("")
        debug_lines.append("Partial environment state at time of error:")
        debug_lines.extend(_format_env_summary(runtime))
        debug_lines.append("-" * 50)
        return {
            "debug": "\n".join(debug_lines),
            "toml": runtime.toml_results,
            "tree": runtime.tree_results,
            "show": "\n".join(runtime.show_output),
            "errors": errors,
        }
    except Exception as e:
        eval_ms = (time.time() - t1) * 1000
        debug_lines.append("")
        debug_lines.append(f"UNEXPECTED ERROR ({eval_ms:.0f}ms):")
        debug_lines.append(f"  {type(e).__name__}: {e}")
        errors.append(f"{type(e).__name__}: {e}")
        debug_lines.append("")
        debug_lines.append("Partial environment state at time of error:")
        debug_lines.extend(_format_env_summary(runtime))
        debug_lines.append("-" * 50)
        return {
            "debug": "\n".join(debug_lines),
            "toml": runtime.toml_results,
            "tree": runtime.tree_results,
            "show": "\n".join(runtime.show_output),
            "errors": errors,
        }

    eval_ms = (time.time() - t1) * 1000
    total_ms = (time.time() - t0) * 1000
    debug_lines.append(f"Done evaluating. ({eval_ms:.0f}ms)")

    # ── Environment summary ──
    debug_lines.append("-" * 50)
    debug_lines.append("Environments:")
    debug_lines.extend(_format_env_summary(runtime))

    # ── Fetched dependencies ──
    debug_lines.append("-" * 50)
    debug_lines.append("Fetched dependencies from PyPI:")
    for env_name, env in runtime.envs.items():
        debug_lines.append(f"\n  Environment: {env_name} (python={env.python_version})")
        debug_lines.append(f"    User packages: {list(env.user_def_dep.keys())}")
        for pkg, deps in env.fetched_dep.items():
            if deps:
                debug_lines.append(f"    {pkg} subdependencies:")
                for dep, specs in deps.items():
                    spec_str = ",".join(specs) if specs else "(any)"
                    debug_lines.append(f"      {dep} {spec_str}")
            else:
                debug_lines.append(f"    {pkg}: no subdependencies")

    # ── Summary ──
    debug_lines.append("-" * 50)
    n_envs = len(runtime.envs)
    n_show = len(runtime.show_output)
    n_toml = len(runtime.toml_results)
    n_tree = len(runtime.tree_results)
    debug_lines.append(
        f"Completed in {total_ms:.0f}ms | "
        f"{n_envs} env(s), {n_show} show, {n_toml} toml, {n_tree} tree"
    )

    return {
        "debug": "\n".join(debug_lines),
        "toml": runtime.toml_results,
        "tree": runtime.tree_results,
        "show": "\n".join(runtime.show_output),
        "errors": errors,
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
