from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Optional

from ..libs.node import Node
from ..libs.visitor import Visitor

if TYPE_CHECKING:
    from .program import RuntimeContext
    from .values import Expr


@dataclass
class SetStmt(Node):
    # Set statement: set <name> = <expr>

    # Examples:
    #     set ctx = env(python="3.11")
    #     set r = solve(ctx)
    #     set versions = ["3.9", "3.10"]
    name: str
    expr: "Expr"

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"SetStmt({self.name!r} = {self.expr!r})"


@dataclass
class AugAssignStmt(Node):
    # Augmented assignment: <name> += <expr>

    # Examples:
    #    ctx += require("numpy", ">=1.26")
    #    ctx += relax("torch", "*")
    name: str
    expr: "Expr"

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"AugAssignStmt({self.name!r} += {self.expr!r})"


@dataclass
class IfStmt(Node):
    # If statement: if <bool chain> { ... } else { ... }
    condition: "Expr"
    then_block: list[Any]
    else_block: Optional[list[Any]] = None

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        else_part = f", else={len(self.else_block)} stmts" if self.else_block else ""
        return f"IfStmt({self.condition}, then={len(self.then_block)} stmts{else_part})"


@dataclass
class ForStmt(Node):
    # For loop: for variable in array { ... }
    var_name: str
    iterable: "Expr"
    block: list[Any]

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"ForStmt({self.var_name!r} in {self.iterable!r}, {len(self.block)} stmts)"


@dataclass
class ShowStmt(Node):
    # Show statement: show expr
    expr: "Expr"

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"ShowStmt({self.expr!r})"


@dataclass
class ResolveStmt(Node):
    # Resolve statement: resolve(env, conflicts, strategy?)
    env_name: str
    conflicts: "Expr"
    strat: Optional[str] = None

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        strat_part = f", strat={self.strat!r}" if self.strat else ""
        return f"ResolveStmt({self.env_name!r}, {self.conflicts!r}{strat_part})"


@dataclass
class DeleteStmt(Node):
    # Delete statement: delete(env, list)
    env_name: str
    list_expr: "Expr"

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"DeleteStmt({self.env_name!r}, {self.list_expr!r})"


@dataclass
class OutputStmt(Node):
    # Output statement: output(env)
    env_name: str

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"OutputStmt({self.env_name!r})"


@dataclass
class OutputTreeStmt(Node):
    # Output tree statement: outputTree(env)
    env_name: str

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"OutputTreeStmt({self.env_name!r})"
