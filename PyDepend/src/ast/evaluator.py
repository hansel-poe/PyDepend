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
        # Normalize to PEP 440: "3.10" -> "==3.10", "=3.10" -> "==3.10"
        parts = [c.strip() for c in constraint.split(",")]
        for part in parts:
            if not part:
                continue
            if part[0].isdigit():
                part = f"=={part}"
            elif part[0] == "=" and not part.startswith("=="):
                part = f"={part}"
            if part not in env.user_def_dep[package]:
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
        param.add_show(str(value))

    def visit_ResolveStmt(self, node, param) -> None:
        """
        visit for ResolveStmt
        :param param: Additional Parameter
        :param node: ResolveStmt node
        :return: None
        """
        env = param.envs[node.env_name]
        conflicts = node.conflicts.evaluate(param)  # list[str] from r.conflicts
        strat = node.strat or "hard"
        priority = list(env.user_def_dep.keys())
        to_resolve = [pkg for pkg in priority if pkg in conflicts]

        if strat == "soft":
            for pkg in to_resolve:
                env.user_def_dep[pkg] = []
        else:  # hard
            for pkg in to_resolve:
                env.user_def_dep[pkg] = []
            # Re-fetch with relaxed constraints and re-check
            fetcher = param.get_fetcher()
            fetcher.fetch_for_env(env)
            ok, remaining = fetcher.detect_conflicts(env)
            if not ok:
                remaining_set = set(remaining)
                for pkg in to_resolve:
                    if pkg in remaining_set and pkg in env.user_def_dep:
                        del env.user_def_dep[pkg]
                        if pkg in env.fetched_dep:
                            del env.fetched_dep[pkg]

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
        lines = ["[project]",
                 f'name = "{env.name}"',
                 f'requires-python = "{env.python_version}"',
                 "",
                 "[project.dependencies]"]
        for pkg, constraints in env.user_def_dep.items():
            spec_str = ",".join(constraints) if constraints else "*"
            lines.append(f'{pkg} = "{spec_str}"')
        label = f"{env.name} (python={env.python_version})"
        param.add_toml_result(label, "\n".join(lines))

    def visit_OutputTreeStmt(self, node, param) -> None:
        """
        visit for OutputTreeStmt
        :param param: Additional Parameter
        :param node: OutputTreeStmt node
        :return: None
        """
        env = param.envs[node.env_name]
        lines = [f"{env.name} (python={env.python_version})"]
        pkgs = list(env.user_def_dep.keys())
        for i, pkg in enumerate(pkgs):
            is_last = (i == len(pkgs) - 1)
            conn = "\u2514\u2500\u2500" if is_last else "\u251c\u2500\u2500"
            spec = ",".join(env.user_def_dep[pkg]) or "*"
            ver = env.resolved_versions.get(pkg, "")
            ver_str = f" (resolved: {ver})" if ver else ""
            lines.append(f"{conn} {pkg} {spec}{ver_str}")
            subdeps = env.fetched_dep.get(pkg, {})
            prefix = "    " if is_last else "\u2502   "
            if not subdeps:
                lines.append(f"{prefix}(no subdependencies)")
            else:
                for j, (dep, specs) in enumerate(subdeps.items()):
                    sub_last = (j == len(subdeps) - 1)
                    sub_conn = "\u2514\u2500\u2500" if sub_last else "\u251c\u2500\u2500"
                    lines.append(f"{prefix}{sub_conn} {dep} {','.join(specs) or '*'}")
        label = f"{env.name} (python={env.python_version})"
        param.add_tree_result(label, "\n".join(lines))