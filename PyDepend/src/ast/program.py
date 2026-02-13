from dataclasses import dataclass, field
from typing import Any
from PyDepend.src.libs import Node


@dataclass
class Env:
    # Python environment with version and package constraints
    name: str
    python_version: str
    """
    User defined dependencies added from require()
    keys: package names e.g. "numpy"
    values: list of constraints e.g.[">=3.11", "=3.21"]
    """
    user_def_dep: dict[str, list[str]] = field(default_factory=dict)

    """
    Dependencies of user defined packages fetched from PyPi
    keys: package names e.g. "pipdeptree" NOTE: keys must also be keys in user_def_dep
    values: dict of dependencies e.g. {
        "packaging": [>=25]
        "pip": [>=25.2]
    }
    
    e.g. If we have one user defined package "pipdeptree" with these dependencies
     pipdeptree==2.30.0
    ├── packaging [required: >=25, installed: 26.0]
    └── pip [required: >=25.2, installed: 25.3]
    
    then we have one key and value pair:
    {
        "pipdeptree": {
            "packaging": [>=25]
            "pip": [>=25.2]
        }
    }
    """
    fetched_dep: dict[str, dict[str, list[str]]] = field(default_factory=dict)
    resolved_versions: dict[str,str] = field(default_factory=dict)

    def __repr__(self) -> str:
        return f"Env({self.name!r}, python={self.python_version!r}, constraints={self.user_def_dep})"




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
    _fetcher: Any = field(default=None, repr=False)

    def get_fetcher(self):
        if self._fetcher is None:
            from PyDepend.src.libs.pypi_fetcher import PyPIFetcher
            self._fetcher = PyPIFetcher()
        return self._fetcher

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

    def accept(self, visitor, param) -> None:
        visitor.visit(self, param)

    def __repr__(self) -> str:
        return f"AnalyzeObj({self.ok, self.conflicts})"