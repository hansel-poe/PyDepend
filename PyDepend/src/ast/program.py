from dataclasses import dataclass, field
from typing import Any
from PyDepend.src.libs import Node


@dataclass
class Env:
    # Python environment with version and package constraints
    name: str
    python_version: str
    constraints: dict[str, str] = field(default_factory=dict)

    def __repr__(self) -> str:
        return f"Env({self.name!r}, python={self.python_version!r}, constraints={self.constraints})"




@dataclass
class RuntimeContext:
    # Runtime context for program evaluation.

    # attributes:
    #     envs: objct of environment name -> Env object
    #     vars: object of varible name -> value
    #     output: List of output lines producd by printing statements
    envs: dict[str, Env] = field(default_factory=dict)
    vars: dict[str, Any] = field(default_factory=dict)
    output: list[str] = field(default_factory=list)

    def add_output(self, line: str) -> None:
        self.output.append(line)


@dataclass
class Program(Node):
    # Root AST node representing a complete PyDepend program.
    statements: list[Any]  # List of statement nodes

    def accept(self, visitor, ctx: RuntimeContext) -> None:
        visitor.visit(self, ctx)

    def __repr__(self) -> str:
        return f"Program({len(self.statements)} statements)"

@dataclass()
class AnalyzeObj(Node):
    """
    Object returned by AnalyzeCall.evaluate
    i.e. r = analyze(ctx) in the DSL
    """
    ctx: Env
    conflicts: list[tuple] = field(default_factory=list) #(numpy, "2.17" etc.)
    ok:bool = field(default=True)

    def __repr__(self) -> str:
        return f"AnalyzeObj({self.ok, self.conflicts})"