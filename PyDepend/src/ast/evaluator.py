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
        for stmt in node.statements:
            stmt.accept(self, param)


    def visit_SetStmt(self, node, param) -> None:
        """
       visit for SetStmt
       :param param: Additional Parameter
       :param node: SetStmt node
       :return: None
           """
        from .values import EnvCall
        from .program import Env

        if isinstance(node.expr, EnvCall):
            version = node.expr.evaluate(param)
            param.envs[node.name] = Env(node.name, version)
        else:
            value = node.expr.evaluate(param)
            param.vars[node.name] = value

    def visit_AugAssignStmt(self, node, param) -> None:
        """
        visit for AugAssignStmt
        :param param: Additional Parameter
        :param node: AugAssignStmt node
        :return: None
        """
        package, constraint = node.expr.evaluate(param)
        env = param.envs[node.name]
        if package not in env.user_def_dep:
            env.user_def_dep[package] = []
        # Split comma-separated constraints: ">=1.26,<2.0" -> [">=1.26", "<2.0"]
        parts = [c.strip() for c in constraint.split(",")]
        for part in parts:
            if part and part not in env.user_def_dep[package]:
                env.user_def_dep[package].append(part)
    def visit_IfStmt(self, node, param) -> None:
        """
        visit for IfStmt
        :param param: Additional Parameter
        :param node: IfStmt node
        :return: None
        """
        if node.condition.evaluate(param):
            for stmt in node.then_block:
                stmt.accept(self, param)
        elif node.else_block:
            for stmt in node.else_block:
                stmt.accept(self, param)

    def visit_ForStmt(self, node, param) -> None:
        """
        visit for ForStmt
        :param param: Additional Parameter
        :param node: ForStmt node
        :return: None
        """
        items = node.iterable.evaluate(param)
        for item in items:
            param.vars[node.var_name] = item
            for stmt in node.block:
                stmt.accept(self, param)

    def visit_ShowStmt(self, node, param) -> None:
        """
        visit for ShowStmt
        :param param: Additional Parameter
        :param node: ShowStmt node
        :return: None
        """
        value = node.expr.evaluate(param)
        param.add_output(str(value))

    def visit_ResolveStmt(self, node, param) -> None:
        """
        visit for ResolveStmt
        :param param: Additional Parameter
        :param node: ResolveStmt node
        :return: None
        """
        pass  # TODO: implement resolve logic

    def visit_DeleteStmt(self, node, param) -> None:
        """
        visit for DeleteStmt
        :param param: Additional Parameter
        :param node: DeleteStmt node
        :return: None
        """
        env = param.envs[node.env_name]
        packages = node.list_expr.evaluate(param)
        for pkg in packages:
            if pkg in env.user_def_dep:
                del env.user_def_dep[pkg]

    def visit_OutputStmt(self, node, param) -> None:
        """
        visit for OutputStmt
        :param param: Additional Parameter
        :param node: OutputStmt node
        :return: None
        """
        env = param.envs[node.env_name]
        param.add_output(str(env))

    def visit_OutputTreeStmt(self, node, param) -> None:
        """
        visit for OutputTreeStmt
        :param param: Additional Parameter
        :param node: OutputTreeStmt node
        :return: None
        """
        env = param.envs[node.env_name]
        param.add_output(str(env))