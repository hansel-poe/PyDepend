import ast
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from PyDepend.src.ast.program import RuntimeContext


class Visitor(ABC):
    """
    Abstract class for node visitor
    """

    """
    Methods for handling dispatch based on Node type
    """
    def visit(self, node, param) -> None:
        """
        Generic visit dispatcher
        :param node: Node to visit
        :param param: additional parameters
        :return: res of visit
        """
        method_name = f"visit_{node.__class__.__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node, param)

    def generic_visit(self, node):
        """
        Fallback for when Node is of unrecognized type
    `   Generic
        :param node:
        :return: None
        """
        raise NotImplementedError(
            f"No visit_{node.__class__.__name__} method defined"
        )

    """
    Abstract methods for each Node type
    """
    @abstractmethod
    def visit_Program(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_SetStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_AugAssignStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_IfStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_ForStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_ShowStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_ResolveStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_DeleteStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_OutputStmt(self, node, param) -> None:
        pass

    @abstractmethod
    def visit_OutputTreeStmt(self, node, param) -> None:
        pass












