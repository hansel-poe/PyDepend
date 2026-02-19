
import unittest
from pdb import runctx

from PyDepend.src.ast import AnalyzeCall, RequireCall, StringLit
from PyDepend.src.ast.statements import *
from PyDepend.src.ast.evaluator import Evaluator
from PyDepend.src.ast.program import RuntimeContext, Program, AnalyzeObj, Env
from PyDepend.src.ast.values import Expr, EnvCall, ListLit, CompareExpr, HasCall, BooleanExpr, NotExpr, AndExpr, VarRef, \
    VersionCall

"""
---------------------------------- Stmt Test Cases -------------------------------------------
"""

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
        user_dep = ctx.user_def_dep
        self.assertEqual(len(user_dep), 0)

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
        user_dep = ctx.user_def_dep
        self.assertEqual(len(user_dep), 0)

        ctx2 = self.runctx.envs["ctx2"]
        self.assertEqual(ctx2.name, "ctx2")
        self.assertEqual(ctx2.python_version, "3.14")
        user_dep = ctx2.user_def_dep
        self.assertEqual(len(user_dep), 0)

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
            "numpy": [">=1.26","<2.0"],
            "pandas": [">=2.0"],
            "requests": [] #no version constraints
        })
        #add one envs

    def test_delete_stmt(self):
        delete = DeleteStmt("ctx", ListLit(["numpy", "pandas"]))
        delete.accept(self.eval, self.runctx)
        ctx = self.runctx.envs["ctx"]
        user_dep = ctx.user_def_dep

        self.assertEqual(len(user_dep), 1)
        self.assertTrue("requests" in user_dep)

    def test_delete_nonexistent(self):
        delete = DeleteStmt("ctx", ListLit(["idna"]))
        delete.accept(self.eval, self.runctx)
        ctx = self.runctx.envs["ctx"]
        user_dep = ctx.user_def_dep

        self.assertEqual(len(user_dep), 3)
        self.assertTrue("requests" in user_dep)
        self.assertTrue("numpy" in user_dep)
        self.assertTrue("pandas" in user_dep)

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
        assign = AugAssignStmt("ctx", RequireCall("numpy", ">=1.26"))
        assign.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.user_def_dep

        self.assertEqual(len(constraints), 1)
        self.assertTrue("numpy" in constraints)
        self.assertEqual(constraints['numpy'], [">=1.26"])


    def testAugAssignStmt2(self):
        assign = AugAssignStmt("ctx", RequireCall("numpy", ">=1.26"))
        assign.accept(self.eval, self.runctx)

        assign2 = AugAssignStmt("ctx", RequireCall("pandas", ">=2.0"))
        assign2.accept(self.eval, self.runctx)

        assign3 = AugAssignStmt("ctx", RequireCall("pandas", ">=2.0")) #Repeated statements should not be added
        assign3.accept(self.eval, self.runctx)

        assign4 = AugAssignStmt("ctx", RequireCall("numpy", "<2.0"))  # Repeated statements should not be added
        assign4.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.user_def_dep

        self.assertEqual(len(constraints), 2)
        self.assertTrue("numpy" in constraints)
        self.assertTrue("pandas" in constraints)
        self.assertEqual(constraints['pandas'], [">=2.0"])
        self.assertEqual(constraints['numpy'], [">=1.26", "<2.0"])

    def testAugAssignStmt3(self):
        assign = AugAssignStmt("ctx", RequireCall("numpy", ">=1.26,<2.0"))
        assign.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.user_def_dep

        self.assertEqual(len(constraints), 1)
        self.assertTrue("numpy" in constraints)

        self.assertEqual([">=1.26", "<2.0"],constraints['numpy'])

    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')

class testControlFlow(unittest.TestCase):
    def setUp(self):
        self.runctx = RuntimeContext()
        self.eval = Evaluator()
        self.runctx.envs["ctx"] = Env("ctx", "3.11", { })

    def test_if(self):
        then_block= AugAssignStmt("ctx", RequireCall("numpy", ">=1.26"))
        else_block = AugAssignStmt("ctx", RequireCall("pandas", ">=2.0"))

        if_stmt = IfStmt(BooleanExpr(True), [then_block], [else_block])
        if_stmt.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.user_def_dep
        self.assertEqual(len(constraints), 1)
        self.assertTrue("numpy" in constraints)
        self.assertEqual(constraints['numpy'], [">=1.26"])

        if_stmt2 = IfStmt(BooleanExpr(False), [then_block], [else_block])
        if_stmt2.accept(self.eval, self.runctx)

        self.assertEqual(len(constraints), 2)
        self.assertTrue("numpy" in constraints)
        self.assertEqual(constraints['numpy'], [">=1.26"])
        self.assertTrue("pandas" in constraints)
        self.assertEqual(constraints['pandas'], [">=2.0"])

    def test_for(self):
        varname = "pv"
        iterable = ListLit(["2.4", "3.5", "4.6"])
        block = AugAssignStmt("ctx", RequireCall("numpy", VarRef("pv")))

        for_stmt = ForStmt(varname, iterable, [block])
        for_stmt.accept(self.eval, self.runctx)

        ctx = self.runctx.envs["ctx"]
        constraints = ctx.user_def_dep
        self.assertEqual(len(constraints), 1)
        self.assertTrue("numpy" in constraints)
        self.assertEqual(constraints['numpy'], ["==2.4", "==3.5", "==4.6"])

    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')

class testAnalyze(unittest.TestCase):
    def setUp(self):
        self.runctx = RuntimeContext()
        self.eval = Evaluator()
        self.runctx.envs["ctx"] = Env("ctx", "3.14", {

        })

    def test_fetch_pipdeptree(self):
        assign = AugAssignStmt("ctx", RequireCall("pipdeptree", "")) #no version constraints
        assign.accept(self.eval, self.runctx)

        analyze = AnalyzeCall("ctx")
        analyzeObj = analyze.evaluate(self.runctx)

        env = self.runctx.envs["ctx"]

        fetched_dep = env.fetched_dep

        print(f"test_fetch_pipdeptree: {fetched_dep}")
        self.assertEqual(fetched_dep, {'pipdeptree': {'packaging': ['>=25'], 'pip': ['>=25.2']}})

    def test_fetch_pipdeptree2(self):
        assign = AugAssignStmt("ctx", RequireCall("pipdeptree", "==2.30.0"))  # exact version constraints
        assign.accept(self.eval, self.runctx)

        analyze = AnalyzeCall("ctx")
        analyzeObj = analyze.evaluate(self.runctx)

        env = self.runctx.envs["ctx"]
        fetched_dep = env.fetched_dep

        print(f"test_fetch_pipdeptree2: {fetched_dep}")
        self.assertEqual( {'pipdeptree': {'packaging': ['>=25'], 'pip': ['>=25.2']}}, fetched_dep)

    def test_fetch_pipdeptree3(self):
        """
        Causes bugs, pypi_fetcher do not support one =
        Suggested solution: alter our DSL to follow PyPi's standard for version constraints
        see: https://packaging.python.org/en/latest/specifications/version-specifiers/#id5
        """
        assign = AugAssignStmt("ctx", RequireCall("pipdeptree", "=2.30.0"))  # just one =
        assign.accept(self.eval, self.runctx)

        analyze = AnalyzeCall("ctx")
        analyzeObj = analyze.evaluate(self.runctx)

        env = self.runctx.envs["ctx"]
        fetched_dep = env.fetched_dep

        print(f"test_fetch_pipdeptree3: {fetched_dep}")
        self.assertEqual( {'pipdeptree': {'packaging': ['>=25'], 'pip': ['>=25.2']}}, fetched_dep)

    def test_fetch_pipdeptree4(self):
        assign = AugAssignStmt("ctx", RequireCall("pipdeptree", "<2.30.0"))  # should fetch ver 2.29.0
        assign.accept(self.eval, self.runctx)

        analyze = AnalyzeCall("ctx")
        analyzeObj = analyze.evaluate(self.runctx)

        env = self.runctx.envs["ctx"]
        fetched_dep = env.fetched_dep
        resolved_versions = env.resolved_versions

        self.assertEqual('2.29.0', resolved_versions['pipdeptree'])
        self.assertEqual({'pipdeptree': {'packaging': ['>=25'], 'pip': ['>=25.2']}}, fetched_dep)

        print(f"Env's fetched_dep: {fetched_dep}")
        print(f"Env's resolved_versions: {resolved_versions}")

    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')


"""
---------------------------------- Expr Test Cases -------------------------------------------
"""

class testLogicExpr(unittest.TestCase):
    def setUp(self):
        self.runctx = RuntimeContext()
        self.eval = Evaluator()
        self.runctx.envs["ctx"] = Env("ctx", "3.11", {
            "pandas": [">=2.0"],
        })
        self.runctx.vars["var1"] = ">3.17"
        self.runctx.vars["var2"] = "=3.21"


    def test_not_expr(self):
        #Test for BoolExpr
        true = BooleanExpr(True)
        false = BooleanExpr(False)
        self.assertTrue(NotExpr(false).evaluate(self.runctx))
        self.assertFalse(NotExpr(true).evaluate(self.runctx))

        #Test for NotExpr
        not1 = NotExpr(true)
        not2 = NotExpr(not1)
        self.assertTrue(not2.evaluate(self.runctx))

        #Test for AndExpr
        and1 = AndExpr(true, true)
        notand = NotExpr(and1)
        self.assertFalse(notand.evaluate(self.runctx))

        #Test for CompareExpr
        comp = CompareExpr(true, true)
        notcomp = NotExpr(comp)
        self.assertFalse(notcomp.evaluate(self.runctx))

        #Test HasCall
        has = HasCall("ctx", "numpy")
        nothas = NotExpr(has)
        self.assertTrue(nothas.evaluate(self.runctx))

    def test_not_expr_invalid(self):
        envcall = EnvCall("3.11")
        with self.assertRaises(ValueError):
              NotExpr(envcall)


    def test_and_expr(self):
        #Test for BoolExpr
        true = BooleanExpr(True)
        false = BooleanExpr(False)

        self.assertTrue(AndExpr(true, true).evaluate(self.runctx))
        self.assertFalse(AndExpr(false, true).evaluate(self.runctx))
        self.assertFalse(AndExpr(true, false).evaluate(self.runctx))
        self.assertFalse(AndExpr(false, false).evaluate(self.runctx))

    def test_and_expr_invalid(self):
        envcall = EnvCall("3.11")
        true = BooleanExpr(True)
        with self.assertRaises(ValueError):
            AndExpr(envcall, true)

    def test_has_expr(self):
        has = HasCall("ctx", "pandas")
        has2 = HasCall("ctx", "numpy")

        self.assertTrue(has.evaluate(self.runctx))
        self.assertFalse(has2.evaluate(self.runctx))

    def test_compare_expr_str(self):
        s1 = StringLit(">3.17")
        s2 = StringLit(">3.17")
        s3 = StringLit("=3.21")

        comp = CompareExpr(s1, s2)
        comp2 = CompareExpr(s1, s3)

        self.assertTrue(comp.evaluate(self.runctx))
        self.assertFalse(comp2.evaluate(self.runctx))

    def test_compare_expr_varRef(self):
        s1 = StringLit(">3.17")
        varref = VarRef("var1")
        varref2 = VarRef("var2")

        comp = CompareExpr(s1, varref)
        comp2 = CompareExpr(s1, varref2)

        self.assertTrue(comp.evaluate(self.runctx))
        self.assertFalse(comp2.evaluate(self.runctx))

    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')


class testEnvState(unittest.TestCase):
    def setUp(self):
        self.runctx = RuntimeContext()
        self.eval = Evaluator()
        self.runctx.envs["ctx"] = Env("ctx", "3.11", {
            "numpy": [">=1.26", "<2.0"],
            "pandas": [">=2.0"],
            "requests": []  # no version constraints
        })

    def test_has_call(self):
        has = HasCall("ctx", "pandas")
        has2 =HasCall("ctx", "numpy")
        has3 = HasCall("ctx", "requests")
        has4 = HasCall("ctx", "pipdeptree")

        self.assertTrue(has.evaluate(self.runctx))
        self.assertTrue(has2.evaluate(self.runctx))
        self.assertTrue(has3.evaluate(self.runctx))
        self.assertFalse(has4.evaluate(self.runctx))

    def test_version_call(self):
        version_numpy = VersionCall("ctx", "numpy")
        version_pandas = VersionCall("ctx", "pandas")
        version_requests = VersionCall("ctx", "requests")
        version_pipdeptree = VersionCall("ctx", "pipdeptree") # Not in our env, should return an empty list

        self.assertEqual(version_numpy.evaluate(self.runctx), [">=1.26", "<2.0"])
        self.assertEqual(version_pandas.evaluate(self.runctx), [">=2.0"])
        self.assertEqual(version_requests.evaluate(self.runctx), [])
        self.assertEqual(version_pipdeptree.evaluate(self.runctx), [])

    def test_compare_version_call(self):
        """
        CompareExpr normalizes both sides to sets:
        VersionCall returns a list, StringLit with commas is split into a set.
        """
        version_numpy = VersionCall("ctx", "numpy")
        strLit = StringLit(">=1.26,<2.0")
        compare = CompareExpr(version_numpy, strLit)
        self.assertTrue(compare.evaluate(self.runctx))
        # Raw types differ: VersionCall returns list, StringLit returns str
        self.assertIsInstance(version_numpy.evaluate(self.runctx), list)
        self.assertIsInstance(strLit.evaluate(self.runctx), str)

    def test_compare_version_call_order_independent(self):
        """
        Order does not matter: "<2.0,>=1.26" should equal [">=1.26", "<2.0"]
        """
        version_numpy = VersionCall("ctx", "numpy")
        # Reversed order from how they were added
        reversed_str = StringLit("<2.0,>=1.26")
        compare = CompareExpr(version_numpy, reversed_str)
        self.assertTrue(compare.evaluate(self.runctx))

    def test_compare_version_call_mismatch(self):
        """
        Different constraints should not be equal
        """
        version_numpy = VersionCall("ctx", "numpy")
        wrong = StringLit(">=1.26,<3.0")
        compare = CompareExpr(version_numpy, wrong)
        self.assertFalse(compare.evaluate(self.runctx))

    def tearDown(self):
        delattr(self, 'runctx')
        delattr(self, 'eval')

if __name__ == "__main__":
    unittest.main()