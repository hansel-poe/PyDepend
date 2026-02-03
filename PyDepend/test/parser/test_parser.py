import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.parser.parse_to_ast import parse
from src.ast.statements import (
    SetStmt,
    AugAssignStmt,
    IfStmt,
    ForStmt,
    ShowStmt,
    ResolveStmt,
    DeleteStmt,
    OutputStmt,
    OutputTreeStmt,
)
from src.ast.values import (
    AddExpr,
    NotExpr,
    AndExpr,
    CompareExpr,
    StringLit,
    VarRef,
    AttrRef,
    ListLit,
    EnvCall,
    RequireCall,
    AnalyzeCall,
    VersionCall,
    HasCall,
)


class TestParser(unittest.TestCase):

    # ---- Set statements ----

    def test_parse_set_env(self):
        source = 'set ctx = env(python="3.11")'
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, SetStmt)
        self.assertEqual(stmt.name, "ctx")
        self.assertIsInstance(stmt.expr, EnvCall)
        self.assertEqual(stmt.expr.python_version, "3.11")

    def test_parse_set_env_with_var(self):
        source = 'set ctx = env(python=v)'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, SetStmt)
        self.assertIsInstance(stmt.expr, EnvCall)
        self.assertIsInstance(stmt.expr.python_version, VarRef)
        self.assertEqual(stmt.expr.python_version.name, "v")

    def test_parse_set_analyze(self):
        source = "set r = analyze(ctx)"
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, SetStmt)
        self.assertEqual(stmt.name, "r")
        self.assertIsInstance(stmt.expr, AnalyzeCall)
        self.assertEqual(stmt.expr.env_name, "ctx")

    def test_parse_set_list(self):
        source = 'set versions = ["3.9", "3.10", "3.11"]'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, SetStmt)
        self.assertEqual(stmt.name, "versions")
        self.assertIsInstance(stmt.expr, ListLit)
        self.assertEqual(stmt.expr.items, ["3.9", "3.10", "3.11"])

    def test_parse_empty_list(self):
        source = 'set empty = []'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, ListLit)
        self.assertEqual(stmt.expr.items, [])

    # ---- Augmented assignment ----

    def test_parse_aug_assign_require(self):
        source = 'ctx += require("numpy", ">=1.26,<2.0")'
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, AugAssignStmt)
        self.assertEqual(stmt.name, "ctx")
        self.assertIsInstance(stmt.expr, RequireCall)
        self.assertEqual(stmt.expr.package, "numpy")
        self.assertEqual(stmt.expr.constraint, ">=1.26,<2.0")

    def test_parse_aug_assign_require_with_var(self):
        source = 'ctx += require("numpy", pv)'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, AugAssignStmt)
        self.assertIsInstance(stmt.expr, RequireCall)
        self.assertEqual(stmt.expr.package, "numpy")
        self.assertIsInstance(stmt.expr.constraint, VarRef)
        self.assertEqual(stmt.expr.constraint.name, "pv")

    # ---- If statements ----

    def test_parse_if_stmt(self):
        source = """if r.ok {
            show "success"
        }"""
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, AttrRef)
        self.assertEqual(stmt.condition.var_name, "r")
        self.assertEqual(stmt.condition.attr_name, "ok")
        self.assertEqual(len(stmt.then_block), 1)
        self.assertIsNone(stmt.else_block)

    def test_parse_if_else_stmt(self):
        source = """if r.ok {
            show "ok"
        } else {
            show "conflict"
        }"""
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsNotNone(stmt.else_block)
        self.assertEqual(len(stmt.else_block), 1)

    def test_parse_if_not(self):
        source = """if not r.ok {
            show "conflict"
        }"""
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, NotExpr)
        self.assertIsInstance(stmt.condition.expr, AttrRef)
        self.assertEqual(stmt.condition.expr.var_name, "r")
        self.assertEqual(stmt.condition.expr.attr_name, "ok")

    def test_parse_if_paren(self):
        source = """if (r.ok) {
            show "ok"
        }"""
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        # Parens are just grouping, condition is the inner expr
        self.assertIsInstance(stmt.condition, AttrRef)
        self.assertEqual(stmt.condition.var_name, "r")

    def test_parse_if_and(self):
        source = """if r.ok and r.conflicts {
            show "both"
        }"""
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, AndExpr)
        self.assertIsInstance(stmt.condition.left, AttrRef)
        self.assertIsInstance(stmt.condition.right, AttrRef)

    def test_parse_if_compare(self):
        source = 'if version(ctx, "numpy") = ">3.17" { show "new" }'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, CompareExpr)
        self.assertIsInstance(stmt.condition.left, VersionCall)
        self.assertEqual(stmt.condition.left.env_name, "ctx")
        self.assertEqual(stmt.condition.left.package, "numpy")
        self.assertIsInstance(stmt.condition.right, StringLit)
        self.assertEqual(stmt.condition.right.value, ">3.17")

    def test_parse_if_has(self):
        source = 'if has(ctx, "numpy") { show "yes" }'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, HasCall)
        self.assertEqual(stmt.condition.env_name, "ctx")
        self.assertEqual(stmt.condition.package, "numpy")

    def test_parse_if_paren_compare(self):
        source = 'if (version(ctx, "numpy") = ">3.17") { show "new" }'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, CompareExpr)
        self.assertIsInstance(stmt.condition.left, VersionCall)

    def test_parse_if_and_with_not(self):
        source = 'if (has(e, "numpy") and not has(e, "pandas")) { show "only numpy" }'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, AndExpr)
        self.assertIsInstance(stmt.condition.left, HasCall)
        self.assertIsInstance(stmt.condition.right, NotExpr)
        self.assertIsInstance(stmt.condition.right.expr, HasCall)

    def test_parse_if_three_way_and(self):
        source = 'if (not r.ok and has(e, "numpy") and has(e, "pandas")) { show "all" }'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        # Left-associative: ((not r.ok) and has(e, "numpy")) and has(e, "pandas")
        self.assertIsInstance(stmt.condition, AndExpr)
        self.assertIsInstance(stmt.condition.right, HasCall)
        self.assertIsInstance(stmt.condition.left, AndExpr)
        self.assertIsInstance(stmt.condition.left.left, NotExpr)
        self.assertIsInstance(stmt.condition.left.right, HasCall)

    def test_parse_if_version_compare_var(self):
        source = 'if (version(e, "numpy") = pv) { show "match" }'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, IfStmt)
        self.assertIsInstance(stmt.condition, CompareExpr)
        self.assertIsInstance(stmt.condition.left, VersionCall)
        self.assertIsInstance(stmt.condition.right, VarRef)
        self.assertEqual(stmt.condition.right.name, "pv")

    # ---- For statements ----

    def test_parse_for_stmt(self):
        source = """for v in versions {
            show v
        }"""
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, ForStmt)
        self.assertEqual(stmt.var_name, "v")
        self.assertIsInstance(stmt.iterable, VarRef)
        self.assertEqual(stmt.iterable.name, "versions")
        self.assertEqual(len(stmt.block), 1)

    def test_parse_for_stmt_with_list(self):
        source = """for v in ["3.9", "3.10"] {
            show v
        }"""
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, ForStmt)
        self.assertIsInstance(stmt.iterable, ListLit)
        self.assertEqual(stmt.iterable.items, ["3.9", "3.10"])

    # ---- Show statements ----

    def test_parse_show_string(self):
        source = 'show "Hello, world!"'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, ShowStmt)
        self.assertIsInstance(stmt.expr, StringLit)
        self.assertEqual(stmt.expr.value, "Hello, world!")

    def test_parse_show_var_ref(self):
        source = "show myvar"
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, VarRef)
        self.assertEqual(stmt.expr.name, "myvar")

    def test_parse_show_attr_ref(self):
        source = "show r.conflicts"
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, AttrRef)
        self.assertEqual(stmt.expr.var_name, "r")
        self.assertEqual(stmt.expr.attr_name, "conflicts")

    # ---- Resolve statement ----

    def test_parse_resolve(self):
        source = "resolve(ctx, r.conflicts)"
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, ResolveStmt)
        self.assertEqual(stmt.env_name, "ctx")
        self.assertIsInstance(stmt.conflicts, AttrRef)
        self.assertEqual(stmt.conflicts.var_name, "r")
        self.assertEqual(stmt.conflicts.attr_name, "conflicts")
        self.assertIsNone(stmt.strat)

    def test_parse_resolve_with_strat(self):
        source = 'resolve(ctx, r.conflicts, "soft")'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, ResolveStmt)
        self.assertEqual(stmt.env_name, "ctx")
        self.assertEqual(stmt.strat, "soft")

    # ---- Delete statement ----

    def test_parse_delete(self):
        source = "delete(e, r2.conflicts)"
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, DeleteStmt)
        self.assertEqual(stmt.env_name, "e")
        self.assertIsInstance(stmt.list_expr, AttrRef)
        self.assertEqual(stmt.list_expr.var_name, "r2")
        self.assertEqual(stmt.list_expr.attr_name, "conflicts")

    # ---- Output statements ----

    def test_parse_output(self):
        source = "output(ctx)"
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, OutputStmt)
        self.assertEqual(stmt.env_name, "ctx")

    def test_parse_output_tree(self):
        source = "outputTree(ctx)"
        program = parse(source)

        self.assertEqual(len(program.statements), 1)
        stmt = program.statements[0]
        self.assertIsInstance(stmt, OutputTreeStmt)
        self.assertEqual(stmt.env_name, "ctx")

    # ---- Expression tests ----

    def test_parse_version_call(self):
        source = 'show version(ctx, "numpy")'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt, ShowStmt)
        self.assertIsInstance(stmt.expr, VersionCall)
        self.assertEqual(stmt.expr.env_name, "ctx")
        self.assertEqual(stmt.expr.package, "numpy")

    def test_parse_has_call(self):
        source = 'show has(ctx, "numpy")'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, HasCall)
        self.assertEqual(stmt.expr.env_name, "ctx")
        self.assertEqual(stmt.expr.package, "numpy")

    def test_plus_expression(self):
        source = 'show "Version: " + v'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, AddExpr)
        self.assertIsInstance(stmt.expr.left, StringLit)
        self.assertEqual(stmt.expr.left.value, "Version: ")
        self.assertIsInstance(stmt.expr.right, VarRef)
        self.assertEqual(stmt.expr.right.name, "v")

    def test_plus_expression_multiple(self):
        source = 'show "Done!" + "it" + "yay"'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, AddExpr)
        self.assertIsInstance(stmt.expr.left, AddExpr)
        self.assertEqual(stmt.expr.left.left.value, "Done!")
        self.assertEqual(stmt.expr.left.right.value, "it")
        self.assertEqual(stmt.expr.right.value, "yay")

    def test_not_expression(self):
        source = 'show not r.ok'
        program = parse(source)

        stmt = program.statements[0]
        self.assertIsInstance(stmt.expr, NotExpr)
        self.assertIsInstance(stmt.expr.expr, AttrRef)

    # ---- Comments ----

    def test_parse_with_comments(self):
        source = """
        # comment
        set ctx = env(python="3.11")  # inline comment
        # another comment
        ctx += require("numpy", ">=1.26")
        """
        program = parse(source)

        self.assertEqual(len(program.statements), 2)
        self.assertIsInstance(program.statements[0], SetStmt)
        self.assertIsInstance(program.statements[1], AugAssignStmt)

    # ---- Multi-statement / nesting ----

    def test_parse_multi_statement_program(self):
        source = """
        set ctx = env(python="3.11")
        ctx += require("numpy", ">=1.26")
        set r = analyze(ctx)
        if r.ok {
            show "success"
        }
        """
        program = parse(source)

        self.assertEqual(len(program.statements), 4)
        self.assertIsInstance(program.statements[0], SetStmt)
        self.assertIsInstance(program.statements[1], AugAssignStmt)
        self.assertIsInstance(program.statements[2], SetStmt)
        self.assertIsInstance(program.statements[3], IfStmt)

    def test_nested_for_in_if(self):
        source = """
        if r.ok {
            for v in versions {
                show v
            }
        }
        """
        program = parse(source)

        if_stmt = program.statements[0]
        self.assertIsInstance(if_stmt, IfStmt)
        self.assertEqual(len(if_stmt.then_block), 1)
        self.assertIsInstance(if_stmt.then_block[0], ForStmt)

    def test_full_example(self):
        source = """
        set ctx = env(python="3.11")
        ctx += require("numpy", ">=1.26,<2.0")
        ctx += require("pandas", ">=2.0")
        set r = analyze(ctx)
        if r.ok {
            show "initial analyze: ok"
            show r.conflicts
            output(ctx)
            outputTree(ctx)
        } else {
            show "initial analyze: conflict"
        }
        ctx += require("torch", "2.5")
        set r = analyze(ctx)
        if not r.ok {
            resolve(ctx, r.conflicts)
            set r = analyze(ctx)
            show "after resolve:"
            show r.ok
        }
        show "Testing across Python versions:"
        set versions = ["3.9", "3.10", "3.11", "3.12"]
        for v in versions {
            set e = env(python=v)
            e += require("numpy", ">=1.26,<2.0")
            set r2 = analyze(e)
            show v + " " + r2.ok
            if not r2.ok {
                delete(e, r2.conflicts)
            } else {
                output(e)
                outputTree(e)
            }
        }
        show "Done!" + "it" + "yay"
        """
        program = parse(source)

        # Verify we parsed all top-level statements
        self.assertEqual(len(program.statements), 12)
        self.assertIsInstance(program.statements[0], SetStmt)     # set ctx = env(...)
        self.assertIsInstance(program.statements[1], AugAssignStmt)  # ctx += require(...)
        self.assertIsInstance(program.statements[2], AugAssignStmt)  # ctx += require(...)
        self.assertIsInstance(program.statements[3], SetStmt)     # set r = analyze(ctx)
        self.assertIsInstance(program.statements[4], IfStmt)      # if r.ok { ... } else { ... }
        self.assertIsInstance(program.statements[5], AugAssignStmt)  # ctx += require("torch", ...)
        self.assertIsInstance(program.statements[6], SetStmt)     # set r = analyze(ctx)
        self.assertIsInstance(program.statements[7], IfStmt)      # if not r.ok { ... }
        self.assertIsInstance(program.statements[8], ShowStmt)    # show "Testing..."
        self.assertIsInstance(program.statements[9], SetStmt)     # set versions = [...]
        self.assertIsInstance(program.statements[10], ForStmt)    # for v in versions { ... }
        self.assertIsInstance(program.statements[11], ShowStmt)   # show "Done!" + ...

        # Verify the if-not condition
        if_not_stmt = program.statements[7]
        self.assertIsInstance(if_not_stmt.condition, NotExpr)
        self.assertIsInstance(if_not_stmt.condition.expr, AttrRef)

        # Verify the for loop body
        for_stmt = program.statements[10]
        self.assertEqual(len(for_stmt.block), 5)
        self.assertIsInstance(for_stmt.block[0], SetStmt)       # set e = env(...)
        self.assertIsInstance(for_stmt.block[1], AugAssignStmt) # e += require(...)
        self.assertIsInstance(for_stmt.block[2], SetStmt)       # set r2 = analyze(e)
        self.assertIsInstance(for_stmt.block[3], ShowStmt)      # show v + " " + r2.ok
        self.assertIsInstance(for_stmt.block[4], IfStmt)        # if not r2.ok { ... }


if __name__ == "__main__":
    unittest.main()
