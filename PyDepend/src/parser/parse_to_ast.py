from antlr4 import InputStream, CommonTokenStream
from antlr4.error.ErrorListener import ErrorListener

from PyDepend.gen.PyDependLexer import PyDependLexer
from PyDepend.gen.PyDependParser import PyDependParser
from PyDepend.gen.PyDependVisitor import PyDependVisitor

from PyDepend.src.ast.program import Program
from PyDepend.src.ast.statements import (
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
from PyDepend.src.ast.values import (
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


def _strip_quotes(s: str) -> str:
    # Remove surrounding quotes from a string token.
    if s and len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return s[1:-1]
    return s


class ASTBuildingVisitor(PyDependVisitor):

    def visitProgram(self, ctx: PyDependParser.ProgramContext) -> Program:
        statements = []
        for stmt_ctx in ctx.statement():
            stmt = self.visit(stmt_ctx)
            if stmt is not None:
                statements.append(stmt)
        return Program(statements=statements)

    # ---- Statement visitors ----

    def visitSetStmt(self, ctx: PyDependParser.SetStmtContext) -> SetStmt:
        name = ctx.name.text
        expr = self.visit(ctx.expr())
        return SetStmt(name=name, expr=expr)

    def visitAugAssignStmt(self, ctx: PyDependParser.AugAssignStmtContext) -> AugAssignStmt:
        name = ctx.name.text
        expr = self.visit(ctx.expr())
        return AugAssignStmt(name=name, expr=expr)

    def visitIfStmt(self, ctx: PyDependParser.IfStmtContext) -> IfStmt:
        condition = self.visit(ctx.cond)
        then_block = self._visit_block(ctx.thenBlock)
        else_block = None
        if ctx.elseBlock is not None:
            else_block = self._visit_block(ctx.elseBlock)
        return IfStmt(condition=condition, then_block=then_block, else_block=else_block)

    def visitForStmt(self, ctx: PyDependParser.ForStmtContext) -> ForStmt:
        var_name = ctx.var.text
        iterable = self.visit(ctx.iter_)
        block = self._visit_block(ctx.block())
        return ForStmt(var_name=var_name, iterable=iterable, block=block)

    def visitShowStmt(self, ctx: PyDependParser.ShowStmtContext) -> ShowStmt:
        expr = self.visit(ctx.expr())
        return ShowStmt(expr=expr)

    def visitResolveStmt(self, ctx: PyDependParser.ResolveStmtContext) -> ResolveStmt:
        env_name = ctx.env.text
        conflicts = self.visit(ctx.conflicts)
        strat = None
        if ctx.strat is not None:
            strat = _strip_quotes(ctx.strat.text)
        return ResolveStmt(env_name=env_name, conflicts=conflicts, strat=strat)

    def visitDeleteStmt(self, ctx: PyDependParser.DeleteStmtContext) -> DeleteStmt:
        env_name = ctx.env.text
        list_expr = self.visit(ctx.list_)
        return DeleteStmt(env_name=env_name, list_expr=list_expr)

    def visitOutputStmt(self, ctx: PyDependParser.OutputStmtContext) -> OutputStmt:
        env_name = ctx.env.text
        return OutputStmt(env_name=env_name)

    def visitOutputTreeStmt(self, ctx: PyDependParser.OutputTreeStmtContext) -> OutputTreeStmt:
        env_name = ctx.env.text
        return OutputTreeStmt(env_name=env_name)

    def _visit_block(self, ctx: PyDependParser.BlockContext) -> list:
        # Helper to visit a block of statements.
        statements = []
        for stmt_ctx in ctx.statement():
            stmt = self.visit(stmt_ctx)
            if stmt is not None:
                statements.append(stmt)
        return statements

    # expr

    def visitAndExpr(self, ctx: PyDependParser.AndExprContext) -> AndExpr:
        left = self.visit(ctx.expr(0))
        right = self.visit(ctx.expr(1))
        return AndExpr(left=left, right=right)

    def visitNotExpr(self, ctx: PyDependParser.NotExprContext) -> NotExpr:
        expr = self.visit(ctx.expr())
        return NotExpr(expr=expr)

    def visitCompareExpr(self, ctx: PyDependParser.CompareExprContext) -> CompareExpr:
        left = self.visit(ctx.expr(0))
        right = self.visit(ctx.expr(1))
        return CompareExpr(left=left, right=right)

    def visitAddExpr(self, ctx: PyDependParser.AddExprContext) -> AddExpr:
        left = self.visit(ctx.expr(0))
        right = self.visit(ctx.expr(1))
        return AddExpr(left=left, right=right)

    def visitParenExpr(self, ctx: PyDependParser.ParenExprContext):
        return self.visit(ctx.expr())

    def visitStringExpr(self, ctx: PyDependParser.StringExprContext) -> StringLit:
        value = _strip_quotes(ctx.str_.text)
        return StringLit(value=value)

    def visitAttrExpr(self, ctx: PyDependParser.AttrExprContext) -> AttrRef:
        var_name = ctx.var.text
        attr_name = ctx.attr.text
        return AttrRef(var_name=var_name, attr_name=attr_name)

    def visitVarExpr(self, ctx: PyDependParser.VarExprContext) -> VarRef:
        name = ctx.var.text
        return VarRef(name=name)

    def visitListExpr(self, ctx: PyDependParser.ListExprContext) -> ListLit:
        return self.visit(ctx.listLiteral())

    def visitListLiteral(self, ctx: PyDependParser.ListLiteralContext) -> ListLit:
        items = []
        for token in ctx.STRING():
            items.append(_strip_quotes(token.getText()))
        return ListLit(items=items)

    def visitEnvCallExpr(self, ctx: PyDependParser.EnvCallExprContext) -> EnvCall:
        return self.visit(ctx.envCall())

    def visitEnvCall(self, ctx: PyDependParser.EnvCallContext) -> EnvCall:
        version_token = ctx.version
        if version_token.type == PyDependLexer.STRING:
            python_version = _strip_quotes(version_token.text)
        else:
            python_version = VarRef(name=version_token.text)
        return EnvCall(python_version=python_version)

    def visitRequireCallExpr(self, ctx: PyDependParser.RequireCallExprContext) -> RequireCall:
        return self.visit(ctx.requireCall())

    def visitRequireCall(self, ctx: PyDependParser.RequireCallContext) -> RequireCall:
        package = _strip_quotes(ctx.pkg.text)
        constraint_token = ctx.constraint
        if constraint_token.type == PyDependLexer.STRING:
            constraint = _strip_quotes(constraint_token.text)
        else:
            constraint = VarRef(name=constraint_token.text)
        return RequireCall(package=package, constraint=constraint)

    def visitAnalyzeCallExpr(self, ctx: PyDependParser.AnalyzeCallExprContext) -> AnalyzeCall:
        return self.visit(ctx.analyzeCall())

    def visitAnalyzeCall(self, ctx: PyDependParser.AnalyzeCallContext) -> AnalyzeCall:
        env_name = ctx.envName.text
        return AnalyzeCall(env_name=env_name)

    def visitVersionCallExpr(self, ctx: PyDependParser.VersionCallExprContext) -> VersionCall:
        return self.visit(ctx.versionCall())

    def visitVersionCall(self, ctx: PyDependParser.VersionCallContext) -> VersionCall:
        env_name = ctx.env.text
        package = _strip_quotes(ctx.pkg.text)
        return VersionCall(env_name=env_name, package=package)

    def visitHasCallExpr(self, ctx: PyDependParser.HasCallExprContext) -> HasCall:
        return self.visit(ctx.hasCall())

    def visitHasCall(self, ctx: PyDependParser.HasCallContext) -> HasCall:
        env_name = ctx.env.text
        package = _strip_quotes(ctx.pkg.text)
        return HasCall(env_name=env_name, package=package)

    def visit(self, ctx):
        if ctx is None:
            return None
        return ctx.accept(self)


class _CollectingErrorListener(ErrorListener):
    # Collects ANTLR parse errors instead of printing to stderr.

    def __init__(self):
        super().__init__()
        self.errors: list[str] = []

    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        self.errors.append(f"line {line}:{column} {msg}")


class PyDependSyntaxError(Exception):
    """Raised when the DSL source contains syntax errors."""

    def __init__(self, errors: list[str]):
        self.errors = errors
        summary = "; ".join(errors) if len(errors) <= 3 else "; ".join(errors[:3]) + f" (+{len(errors)-3} more)"
        super().__init__(f"Syntax error: {summary}")


def parse(source: str) -> Program:
    input_stream = InputStream(source)

    # Lexer
    lexer = PyDependLexer(input_stream)
    lexer.removeErrorListeners()
    lexer_errors = _CollectingErrorListener()
    lexer.addErrorListener(lexer_errors)

    # Token stream
    token_stream = CommonTokenStream(lexer)

    # Parser
    parser = PyDependParser(token_stream)
    parser.removeErrorListeners()
    parser_errors = _CollectingErrorListener()
    parser.addErrorListener(parser_errors)

    # Parse to get parse tree
    tree = parser.program()

    all_errors = lexer_errors.errors + parser_errors.errors
    if all_errors:
        raise PyDependSyntaxError(all_errors)

    # Parse tree to AST using visitor
    visitor = ASTBuildingVisitor()
    program = visitor.visit(tree)

    return program
