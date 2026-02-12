from typing import Any
from PyDepend.src.libs.visitor import Visitor


class Evaluator(Visitor):
    """
    Concrete class for Visitor
    """

    def visit_Program(self, node, param) -> None:
        """
       visit for Program
       :param param: Additional Parameter
       :param node: Program node
       :return: None
           """
        raise NotImplementedError(
            f"visit_Program not implemented"
        )


    def visit_SetStmt(self, node, param) -> None:
        """
       visit for SetStmt
       :param param: Additional Parameter
       :param node: SetStmt node
       :return: None
           """
        raise NotImplementedError(
            f"visit_SetStmt not implemented"
        )

    def visit_AugAssignStmt(self, node, param) -> None:
        """
        visit for AugAssignStmt
        :param param: Additional Parameter
        :param node: AugAssignStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_AugAssignStmt not implemented"
        )
    def visit_IfStmt(self, node, param) -> None:
        """
        visit for IfStmt
        :param param: Additional Parameter
        :param node: IfStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_IfStmt not implemented"
        )

    def visit_ForStmt(self, node, param) -> None:
        """
        visit for ForStmt
        :param param: Additional Parameter
        :param node: ForStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_ForStmt not implemented"
        )

    def visit_ShowStmt(self, node, param) -> None:
        """
        visit for ShowStmt
        :param param: Additional Parameter
        :param node: ShowStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_ShowStmt not implemented"
        )

    def visit_ResolveStmt(self, node, param) -> None:
        """
        visit for ResolveStmt
        :param param: Additional Parameter
        :param node: ResolveStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_ResolveStmt not implemented"
        )

    def visit_DeleteStmt(self, node, param) -> None:
        """
        visit for DeleteStmt
        :param param: Additional Parameter
        :param node: DeleteStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_DeleteStmt not implemented"
        )

    def visit_OutputStmt(self, node, param) -> None:
        """
        visit for OutputStmt
        :param param: Additional Parameter
        :param node: OutputStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_OutputStmt not implemented"
        )

    def visit_OutputTreeStmt(self, node, param) -> None:
        """
        visit for OutputTreeStmt
        :param param: Additional Parameter
        :param node: OutputTreeStmt node
        :return: None
        """
        raise NotImplementedError(
            f"visit_OutputTreeStmt not implemented"
        )