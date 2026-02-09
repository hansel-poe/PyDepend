import os
import sys
import unittest

from PyDepend.src.ast.statements import *
from PyDepend.src.ast.evaluator import Evaluator
from PyDepend.src.ast.program import RuntimeContext, Program
from PyDepend.src.ast.values import Expr

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


class TestEvaluator(unittest.TestCase):

    def test_Program(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        setStmt = Program([])
        setStmt.accept(evaluator, ctx)

    def test_SetStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        setStmt = SetStmt("name", Expr())
        setStmt.accept(evaluator, ctx)

    def test_AugAssignStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        augAssignStmt = AugAssignStmt("name", Expr())
        augAssignStmt.accept(evaluator, ctx)

    def test_IfStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        ifStmtStmt = IfStmt(Expr(), [])
        ifStmtStmt.accept(evaluator, ctx)

    def test_ForStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        forStmtStmt = ForStmt('name', Expr(), [])
        forStmtStmt.accept(evaluator, ctx),
        forStmtStmt.accept(evaluator, ctx)

    def test_ShowStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        showStmt = ShowStmt(Expr())
        showStmt.accept(evaluator, ctx)

    def test_ResolveStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        resolveStmt = ResolveStmt('name', Expr())
        resolveStmt.accept(evaluator, ctx)

    def test_DeleteStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        deleteStmt = DeleteStmt('name', Expr())
        deleteStmt.accept(evaluator, ctx)
        deleteStmt.accept(evaluator, ctx)

    def test_OutputStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        outputStmt = OutputStmt('name')
        outputStmt.accept(evaluator, ctx)

    def test_OutputTreeStmt(self):
        ctx = RuntimeContext()
        evaluator = Evaluator()

        outputTreeStmt = OutputTreeStmt('name')
        outputTreeStmt.accept(evaluator, ctx)


if __name__ == "__main__":
    unittest.main()