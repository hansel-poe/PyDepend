from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .program import RuntimeContext


class PyDependRuntimeError(Exception):
    """Raised when a runtime error occurs during DSL evaluation."""
    pass


class Expr:
    # base expr

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        raise NotImplementedError("Evaluation not implemented")


@dataclass
class StringLit(Expr):
    # string literal: "3.11"
    value: str

    def evaluate(self, ctx: "RuntimeContext") -> str:
        return self.value

    def __repr__(self) -> str:
        return f"StringLit({self.value!r})"


@dataclass
class VarRef(Expr):
    # variable reference: ctx, r, v
    name: str

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        if self.name not in ctx.vars:
            raise PyDependRuntimeError(
                f"Undefined variable '{self.name}'. "
                f"Did you forget a 'set {self.name} = ...' statement?"
            )
        return ctx.vars[self.name]

    def __repr__(self) -> str:
        return f"VarRef({self.name!r})"


@dataclass
class AttrRef(Expr):
    # attribute reference: r.conflicts
    var_name: str
    attr_name: str

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        if self.var_name not in ctx.vars:
            raise PyDependRuntimeError(
                f"Undefined variable '{self.var_name}' in '{self.var_name}.{self.attr_name}'. "
                f"Did you forget a 'set {self.var_name} = ...' statement?"
            )
        obj = ctx.vars[self.var_name]
        if not hasattr(obj, self.attr_name):
            raise PyDependRuntimeError(
                f"'{self.var_name}' has no attribute '{self.attr_name}'. "
                f"Available attributes: {[a for a in dir(obj) if not a.startswith('_')]}"
            )
        return getattr(obj, self.attr_name)

    def __repr__(self) -> str:
        return f"AttrRef({self.var_name}.{self.attr_name})"


@dataclass
class AddExpr(Expr):
    # String concatenation: expr + expr
    left: Expr
    right: Expr

    def evaluate(self, ctx: "RuntimeContext") -> str:
        return str(self.left.evaluate(ctx)) + str(self.right.evaluate(ctx))

    def __repr__(self) -> str:
        return f"AddExpr({self.left!r} + {self.right!r})"


@dataclass
class NotExpr(Expr):
    """
    expr.evalute() must return bool
    """
    # Logical NOT: not expr
    expr: Expr

    def __post_init__(self):
        _NON_BOOL_TYPES = (EnvCall, RequireCall, AnalyzeCall, VersionCall, StringLit, ListLit, AddExpr)
        if isinstance(self.expr, _NON_BOOL_TYPES):
            raise ValueError(f"NotExpr requires a boolean expression, got {type(self.expr).__name__}")

    def evaluate(self, ctx: "RuntimeContext") -> bool:
        return not self.expr.evaluate(ctx)

    def __repr__(self) -> str:
        return f"NotExpr({self.expr!r})"


@dataclass
class AndExpr(Expr):
    """
      left.evalute() and right.evaluate() must return bool
    """
    # Logical AND: expr and expr
    left: Expr
    right: Expr

    def __post_init__(self):
        _NON_BOOL_TYPES = (EnvCall, RequireCall, AnalyzeCall, VersionCall, StringLit, ListLit, AddExpr)
        if isinstance(self.left, _NON_BOOL_TYPES):
            raise ValueError(f"AndExpr requires boolean expressions, got {type(self.left).__name__}")
        if isinstance(self.right, _NON_BOOL_TYPES):
            raise ValueError(f"AndExpr requires boolean expressions, got {type(self.right).__name__}")

    def evaluate(self, ctx: "RuntimeContext") -> bool:
        return self.left.evaluate(ctx) and self.right.evaluate(ctx)

    def __repr__(self) -> str:
        return f"AndExpr({self.left!r} and {self.right!r})"


@dataclass
class CompareExpr(Expr):
    # Equality comparison: expr = expr
    left: Expr
    right: Expr

    @staticmethod
    def _to_set(val):
        """Normalize value for comparison: strings with commas become sets, lists become sets."""
        if isinstance(val, list):
            return set(val)
        if isinstance(val, str) and "," in val:
            return {s.strip() for s in val.split(",")}
        return val

    def evaluate(self, ctx: "RuntimeContext") -> bool:
        left = self._to_set(self.left.evaluate(ctx))
        right = self._to_set(self.right.evaluate(ctx))
        return left == right

    def __repr__(self) -> str:
        return f"CompareExpr({self.left!r} = {self.right!r})"


@dataclass
class ListLit(Expr):
    # List literal: ["3.9", "3.10", "3.11"]
    items: list[str]

    def evaluate(self, ctx: "RuntimeContext") -> list[str]:
        return self.items

    def __repr__(self) -> str:
        return f"ListLit({self.items!r})"


@dataclass
class EnvCall(Expr):
    # env function call: env(python="3.11")
    python_version: Any  # str or VarRef

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        if isinstance(self.python_version, Expr):
            return self.python_version.evaluate(ctx)
        return self.python_version

    def __repr__(self) -> str:
        return f"EnvCall(python={self.python_version!r})"


@dataclass
class RequireCall(Expr):
    # require("numpy", ">=1.26") or require("numpy", v)
    package: str
    constraint: Any  # str or VarRef

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        constraint = self.constraint
        if isinstance(constraint, Expr):
            constraint = constraint.evaluate(ctx)
        return (self.package, constraint)

    def __repr__(self) -> str:
        return f"RequireCall({self.package!r}, {self.constraint!r})"


@dataclass
class AnalyzeCall(Expr):
    # analyze(ctx)
    env_name: str

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        from .program import AnalyzeObj
        env = ctx.envs.get(self.env_name)
        if env is None:
            available = list(ctx.envs.keys()) or ["(none)"]
            raise PyDependRuntimeError(
                f"analyze({self.env_name}): environment '{self.env_name}' not found. "
                f"Available environments: {available}. "
                f"Create one with: set {self.env_name} = env(python=\"3.11\")"
            )
        fetcher = ctx.get_fetcher()
        fetcher.fetch_for_env(env)
        ok, conflicts = fetcher.detect_conflicts(env)
        return AnalyzeObj(ctx=env, ok=ok, conflicts=conflicts)

    def __repr__(self) -> str:
        return f"AnalyzeCall({self.env_name!r})"


def _require_env(ctx, env_name: str, func_name: str):
    """Helper: look up an environment or raise a clear error."""
    if env_name not in ctx.envs:
        available = list(ctx.envs.keys()) or ["(none)"]
        raise PyDependRuntimeError(
            f"{func_name}: environment '{env_name}' not found. "
            f"Available environments: {available}. "
            f"Create one with: set {env_name} = env(python=\"3.11\")"
        )
    return ctx.envs[env_name]


@dataclass
class VersionCall(Expr):
    # version(ctx, "numpy")
    env_name: str
    package: str

    def evaluate(self, ctx: "RuntimeContext") -> Any:
        env = _require_env(ctx, self.env_name, f'version({self.env_name}, "{self.package}")')
        return env.user_def_dep.get(self.package, [])

    def __repr__(self) -> str:
        return f"VersionCall({self.env_name!r}, {self.package!r})"


@dataclass
class HasCall(Expr):
    # has(ctx, "numpy")
    env_name: str
    package: str

    def evaluate(self, ctx: "RuntimeContext") -> bool:
        env = _require_env(ctx, self.env_name, f'has({self.env_name}, "{self.package}")')
        return self.package in env.user_def_dep

    def __repr__(self) -> str:
        return f"HasCall({self.env_name!r}, {self.package!r})"

@dataclass
class BooleanExpr(Expr):
    """
    Class representing a boolean expression, used mainly for testing
    """
    value: bool

    def evaluate(self, ctx: "RuntimeContext") -> bool:
        return self.value

    def __repr__(self) -> str:
        return f"Boolean Expr:({self.value!r})"