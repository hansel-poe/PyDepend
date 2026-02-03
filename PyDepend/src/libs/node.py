from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.ast.program import RuntimeContext


class Node(ABC):
    # abstract for AST nodes

    @abstractmethod
    def evaluate(self, ctx: "RuntimeContext") -> None:
        pass
