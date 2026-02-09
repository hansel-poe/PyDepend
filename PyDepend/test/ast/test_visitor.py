import os
import sys
import unittest

from PyDepend.src.ast import AnalyzeCall, RequireCall
from PyDepend.src.ast.statements import *
from PyDepend.src.ast.evaluator import Evaluator
from PyDepend.src.ast.program import RuntimeContext, Program, AnalyzeObj, Env
from PyDepend.src.ast.values import Expr, EnvCall, ListLit

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


class TestEvaluator(unittest.TestCase):
    """
    To check method dispatching for Our Evaluator works
    Should raise NotImplementedError(), with msg: visit_Node where Node matches the test case
    """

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

class TestSetStmt(unittest.TestCase):
    """
    Tests for SetStmt
    """
    def setUp(self):
        self.runctx = RuntimeContext()
        self.assertEqual(len(self.runctx.envs), 0)
        self.assertEqual(len(self.runctx.vars), 0)
        self.eval = Evaluator()

    def test_set_envs(self):
        """
        test adding one env
        """
        set = SetStmt("ctx", EnvCall("3.11"))
        set.accept(self.eval, self.runctx)

        self.assertEqual(len(self.runctx.envs),1)

        ctx = self.runctx.envs["ctx"]
        self.assertEqual(ctx.name, "ctx")
        self.assertEqual(ctx.python_version, "3.11")
        constraints = ctx.constraints
        self.assertEqual(len(constraints), 1)
        self.assertEqual(constraints['python'], "3.11")

    def test_set_envs_2(self):
        """
        Test adding two envs
        """
        set = SetStmt("ctx", EnvCall("3.11"))
        set.accept(self.eval, self.runctx)

        set2 = SetStmt("ctx2", EnvCall("3.14"))
        set2.accept(self.eval, self.runctx)

        self.assertEqual(len(self.runctx.envs), 2)
        ctx = self.runctx.envs["ctx"]
        self.assertEqual(ctx.name, "ctx")
        self.assertEqual(ctx.python_version, "3.11")
        constraints = ctx.constraints
        self.assertEqual(len(constraints), 0)

        ctx2 = self.runctx.envs["ctx2"]
        self.assertEqual(ctx2.name, "ctx2")
        self.assertEqual(ctx2.python_version, "3.14")
        constraints = ctx2.constraints
        self.assertEqual(len(constraints), 0)

    def test_var_verlist(self):
        """
        Test adding list literal
        """
        set = SetStmt("ver_list", ListLit(["3.9", "3.10", "3.11"]))
        set.accept(self.eval, self.runctx)

        self.assertEqual(len(self.runctx.vars), 1)
        ver_list = self.runctx.vars["ver_list"]
        self.assertIsInstance(ver_list, list)
        self.assertEqual(ver_list, ["3.9", "3.10", "3.11"])


    def test_set_analyze(self):
        """
        Tests that AnalyzeCall returns an AnalyzeObj,
        actual mechanics of AnalyzeObj is not tested
        """
        set = SetStmt("r", AnalyzeCall("ctx"))
        set.accept(self.eval, self.runctx)
        r = self.runctx.vars["r"]
        self.assertIsInstance(r, AnalyzeObj)

    def test_set_boolean(self):

        pass


    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')


class testDeleteStmt(unittest.TestCase):
    """
    Tests for DeleteStmt
    """
    def setUp(self):
        self.runctx = RuntimeContext()
        self.eval = Evaluator()
        self.runctx.envs["ctx"] = Env("ctx", "3.11", {
            "numpy": ">=1.26,<2.0",
            "pandas": ">=2.0",
            "requests": "" #no version constraints
        })
        #add one envs


    def test_delete_stmt(self):
        delete = DeleteStmt("ctx", ListLit(["numpy", "pandas"]))
        delete.accept(self.eval, self.runctx)
        ctx = self.runctx.envs["ctx"]
        constraints = ctx.constraints

        self.assertEquals(len(constraints), 1)
        self.assertTrue("requests" in constraints)

    def test_delete_nonexistent(self):
        delete = DeleteStmt("ctx", ListLit(["idna"]))
        delete.accept(self.eval, self.runctx)
        ctx = self.runctx.envs["ctx"]
        constraints = ctx.constraints

        self.assertEquals(len(constraints), 3)
        self.assertTrue("requests" in constraints)
        self.assertTrue("numpy" in constraints)
        self.assertTrue("pandas" in constraints)

    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')


class TestAugAssignStmt(unittest.TestCase):
    """
    Tests for AugAssignStmt
    """
    def setUp(self):
        self.runctx = RuntimeContext()
        self.eval = Evaluator()
        self.runctx.envs["ctx"] = Env("ctx", "3.11", { })
        self.assertEqual(len(self.runctx.envs), 1)

    def testAugAssignStmt(self):
        assign = AugAssignStmt("ctx", RequireCall(["numpy", ">=1.26"]))
        assign.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.constraints

        self.assertEqual(len(constraints), 1)
        self.assertTrue("numpy" in constraints)
        self.assertEqual(constraints['numpy'], ">=1.26")


    def testAugAssignStmt2(self):
        assign = AugAssignStmt("ctx", RequireCall(["numpy", ">=1.26"]))
        assign.accept(self.eval, self.runctx)

        assign2 = AugAssignStmt("ctx", RequireCall(["pandas", ">=2.0"]))
        assign2.accept(self.eval, self.runctx)

        assign3 = AugAssignStmt("ctx", RequireCall(["pandas", ">=2.0"])) #Repeated statements should not be added
        assign3.accept(self.eval, self.runctx)

        assign4 = AugAssignStmt("ctx", RequireCall(["numpy", "<2.0"]))  # Repeated statements should not be added
        assign4.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.constraints

        self.assertEqual(len(constraints), 2)
        self.assertTrue("numpy" in constraints)
        self.assertTrue("pandas" in constraints)
        self.assertEqual(constraints['pandas'], ">=2.0")
        self.assertEqual(constraints['numpy'], ">=1.26, <2.0")


    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')

if __name__ == "__main__":
    unittest.main()