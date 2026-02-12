from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from PyDepend.src.ast.program import RuntimeContext


class Node(ABC):
    """
    Abstract class for AST Nodes,
    this class defines the accept method for accepting Visitor object
    """

    @abstractmethod
    def accept(self, visitor, param) -> None:
        """
        :param param: Additional Parameter
        :param visitor: NodeVisitor that visits this Node
        :return: None
        """
        pass