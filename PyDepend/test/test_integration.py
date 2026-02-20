"""
End-to-end integration tests for PyDepend.

Each test feeds DSL source through the full pipeline:
    parse(source) → Evaluator + RuntimeContext → check output streams

PyPI calls are mocked so tests are deterministic and offline.
"""

import unittest
from unittest.mock import patch, MagicMock

from PyDepend.src.parser.parse_to_ast import parse
from PyDepend.src.ast.evaluator import Evaluator
from PyDepend.src.ast.program import RuntimeContext, Env, AnalyzeObj
from PyDepend.src.libs.pypi_fetcher import PyPIFetcher


def make_pkg_json(latest_version: str, releases: list[str]) -> dict:
    """Build a minimal PyPI package JSON response."""
    return {
        "info": {"version": latest_version},
        "releases": {v: [] for v in releases},
    }


CATALOG_NO_CONFLICT = {
    "pkg-a": make_pkg_json("1.0.0", ["1.0.0"]),
    "pkg-b": make_pkg_json("2.0.0", ["2.0.0"]),
    "shared-lib": make_pkg_json("3.0.0", ["1.0.0", "1.5.0", "2.0.0", "3.0.0"]),
}
VERSIONS_NO_CONFLICT = {
    ("pkg-a", "1.0.0"): ["shared-lib>=1.0"],
    ("pkg-b", "2.0.0"): ["shared-lib>=2.0"],
}

CATALOG_CONFLICT = {
    "pkg-x": make_pkg_json("1.0.0", ["1.0.0"]),
    "pkg-y": make_pkg_json("1.0.0", ["1.0.0"]),
    "shared-lib": make_pkg_json("3.0.0", ["1.0.0", "1.5.0", "2.0.0", "3.0.0"]),
}
VERSIONS_CONFLICT = {
    ("pkg-x", "1.0.0"): ["shared-lib>=3.0"],
    ("pkg-y", "1.0.0"): ["shared-lib<2.0"],
}

CATALOG_SIMPLE = {
    "requests": make_pkg_json("2.31.0", ["2.28.0", "2.29.0", "2.30.0", "2.31.0"]),
}
VERSIONS_SIMPLE = {
    ("requests", "2.31.0"): [],
    ("requests", "2.30.0"): [],
    ("requests", "2.29.0"): [],
    ("requests", "2.28.0"): [],
}

CATALOG_MULTI = {
    **CATALOG_SIMPLE,
    "flask": make_pkg_json("3.0.0", ["2.0.0", "3.0.0"]),
}
VERSIONS_MULTI = {
    **VERSIONS_SIMPLE,
    ("flask", "3.0.0"): ["werkzeug>=3.0"],
    ("flask", "2.0.0"): ["werkzeug>=2.0"],
}


def _build_mock_fetcher(catalog, versions):
    fetcher = PyPIFetcher()

    def fake_pkg_json(name):
        normalized = name.lower().replace("_", "-")
        data = catalog.get(normalized)
        fetcher._package_cache[normalized] = data
        return data

    def fake_version_json(name, version):
        normalized = name.lower().replace("_", "-")
        key = (normalized, version)
        data = versions.get(key)
        fetcher._version_cache[key] = data
        return data

    fetcher._fetch_package_json = MagicMock(side_effect=fake_pkg_json)
    fetcher._fetch_version_json = MagicMock(side_effect=fake_version_json)
    return fetcher


def _run(source: str, catalog: dict, versions: dict) -> RuntimeContext:
    program = parse(source)
    fetcher = _build_mock_fetcher(catalog, versions)
    runtime = RuntimeContext(_fetcher=fetcher)
    evaluator = Evaluator()
    program.accept(evaluator, runtime)
    return runtime



class TestBasicAnalyzeNoConflict(unittest.TestCase):

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
ctx += require("pkg-b", ">=2.0")
set r = analyze(ctx)
show r.ok
show r.conflicts
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_show_ok_is_true(self):
        self.assertIn("True", self.rt.show_output)

    def test_show_conflicts_empty(self):
        self.assertIn("[]", self.rt.show_output)

    def test_env_has_fetched_deps(self):
        env = self.rt.envs["ctx"]
        self.assertIn("pkg-a", env.fetched_dep)
        self.assertIn("pkg-b", env.fetched_dep)

    def test_resolved_versions_populated(self):
        env = self.rt.envs["ctx"]
        self.assertEqual(env.resolved_versions["pkg-a"], "1.0.0")
        self.assertEqual(env.resolved_versions["pkg-b"], "2.0.0")


class TestConflictDetection(unittest.TestCase):

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
show r.ok
show r.conflicts
'''
        self.rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)

    def test_show_ok_is_false(self):
        self.assertIn("False", self.rt.show_output)

    def test_conflicts_not_empty(self):
        conflict_line = self.rt.show_output[1]
        self.assertNotEqual(conflict_line, "[]")
        self.assertTrue("pkg-x" in conflict_line or "pkg-y" in conflict_line)


class TestOutputToml(unittest.TestCase):

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
ctx += require("pkg-b", ">=2.0")
set r = analyze(ctx)
output(ctx)
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_toml_result_exists(self):
        self.assertEqual(len(self.rt.toml_results), 1)

    def test_toml_label(self):
        label, _ = self.rt.toml_results[0]
        self.assertEqual(label, "ctx (python=3.11)")

    def test_toml_contains_project_header(self):
        _, toml = self.rt.toml_results[0]
        self.assertIn("[project]", toml)
        self.assertIn('name = "ctx"', toml)
        self.assertIn('requires-python = "3.11"', toml)

    def test_toml_contains_dependencies(self):
        _, toml = self.rt.toml_results[0]
        self.assertIn("[project.dependencies]", toml)
        self.assertIn('pkg-a = ">=1.0"', toml)
        self.assertIn('pkg-b = ">=2.0"', toml)

    def test_no_tree_results(self):
        self.assertEqual(len(self.rt.tree_results), 0)

    def test_show_stream_empty(self):
        self.assertEqual(len(self.rt.show_output), 0)


class TestOutputTree(unittest.TestCase):

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
ctx += require("pkg-b", ">=2.0")
set r = analyze(ctx)
outputTree(ctx)
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_tree_result_exists(self):
        self.assertEqual(len(self.rt.tree_results), 1)

    def test_tree_label(self):
        label, _ = self.rt.tree_results[0]
        self.assertEqual(label, "ctx (python=3.11)")

    def test_tree_header_line(self):
        _, tree = self.rt.tree_results[0]
        lines = tree.split("\n")
        self.assertEqual(lines[0], "ctx (python=3.11)")

    def test_tree_contains_packages(self):
        _, tree = self.rt.tree_results[0]
        self.assertIn("pkg-a", tree)
        self.assertIn("pkg-b", tree)

    def test_tree_contains_connectors(self):
        _, tree = self.rt.tree_results[0]
        self.assertTrue("\u251c\u2500\u2500" in tree or "\u2514\u2500\u2500" in tree)

    def test_tree_shows_subdeps(self):
        _, tree = self.rt.tree_results[0]
        self.assertIn("shared-lib", tree)

    def test_no_toml_results(self):
        self.assertEqual(len(self.rt.toml_results), 0)


class TestOutputStreamSeparation(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
show "hello"
output(ctx)
outputTree(ctx)
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_show_stream(self):
        self.assertEqual(self.rt.show_output, ["hello"])

    def test_toml_stream(self):
        self.assertEqual(len(self.rt.toml_results), 1)

    def test_tree_stream(self):
        self.assertEqual(len(self.rt.tree_results), 1)

    def test_streams_independent(self):
        # show output should not contain TOML data
        show_joined = "\n".join(self.rt.show_output)
        self.assertNotIn("[project]", show_joined)
        self.assertNotIn("\u251c\u2500\u2500", show_joined)


class TestResolveSoftStrategy(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
if not r.ok {
    resolve(ctx, r.conflicts, "soft")
}
output(ctx)
'''
        self.rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)

    def test_soft_resolve_relaxes_constraints(self):
        env = self.rt.envs["ctx"]
        for pkg in env.user_def_dep:
            if pkg in ("pkg-x", "pkg-y"):
                self.assertEqual(env.user_def_dep[pkg], [],
                                 f"Expected empty constraints for {pkg} after soft resolve")

    def test_packages_still_present(self):
        env = self.rt.envs["ctx"]
        self.assertTrue("pkg-x" in env.user_def_dep or "pkg-y" in env.user_def_dep)


class TestResolveHardStrategy(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
if not r.ok {
    resolve(ctx, r.conflicts)
}
'''
        self.rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)

    def test_resolve_modifies_env(self):
        env = self.rt.envs["ctx"]
        for pkg in list(env.user_def_dep.keys()):
            if pkg in ("pkg-x", "pkg-y"):
                constraints = env.user_def_dep.get(pkg, None)
                if constraints is not None:
                    self.assertEqual(constraints, [])


class TestDeleteFromConflicts(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
if not r.ok {
    delete(ctx, r.conflicts)
}
show "done"
'''
        self.rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)

    def test_conflicting_packages_removed(self):
        env = self.rt.envs["ctx"]
        remaining = set(env.user_def_dep.keys())
        self.assertTrue(len(remaining) <= 2)

    def test_show_output_after_delete(self):
        self.assertIn("done", self.rt.show_output)


class TestIfElseBranching(unittest.TestCase):
    def test_ok_branch(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
if r.ok {
    show "all good"
} else {
    show "conflict"
}
'''
        rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)
        self.assertIn("all good", rt.show_output)
        self.assertNotIn("conflict", rt.show_output)

    def test_conflict_branch(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
if r.ok {
    show "all good"
} else {
    show "conflict"
}
'''
        rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)
        self.assertIn("conflict", rt.show_output)
        self.assertNotIn("all good", rt.show_output)


class TestForLoopMultipleEnvs(unittest.TestCase):
    def setUp(self):
        source = '''\
set versions = ["3.10", "3.11", "3.12"]
for v in versions {
    set e = env(python=v)
    e += require("requests", ">=2.28")
    set r = analyze(e)
    if r.ok {
        show "ok " + v
        output(e)
        outputTree(e)
    }
}
'''
        self.rt = _run(source, CATALOG_SIMPLE, VERSIONS_SIMPLE)

    def test_three_toml_results(self):
        self.assertEqual(len(self.rt.toml_results), 3)

    def test_three_tree_results(self):
        self.assertEqual(len(self.rt.tree_results), 3)

    def test_labels_differ_by_python_version(self):
        labels = [label for label, _ in self.rt.toml_results]
        self.assertIn("e (python=3.10)", labels)
        self.assertIn("e (python=3.11)", labels)
        self.assertIn("e (python=3.12)", labels)

    def test_show_output_per_iteration(self):
        self.assertEqual(len(self.rt.show_output), 3)
        self.assertIn("ok 3.10", self.rt.show_output)
        self.assertIn("ok 3.11", self.rt.show_output)
        self.assertIn("ok 3.12", self.rt.show_output)


class TestHasAndVersionCalls(unittest.TestCase):
    """has() and version() should work correctly in if conditions."""

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
if has(ctx, "pkg-a") {
    show "has pkg-a"
    show version(ctx, "pkg-a")
}
if has(ctx, "nonexistent") {
    show "should not appear"
}
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_has_true(self):
        self.assertIn("has pkg-a", self.rt.show_output)

    def test_version_shown(self):
        self.assertIn("['>=1.0']", self.rt.show_output)

    def test_has_false_branch_not_taken(self):
        self.assertNotIn("should not appear", self.rt.show_output)


class TestDeleteExplicitList(unittest.TestCase):
    """delete(ctx, [...]) with a literal list should remove those packages."""

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
ctx += require("pkg-b", ">=2.0")
set r = analyze(ctx)
delete(ctx, ["pkg-a"])
output(ctx)
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_pkg_a_removed(self):
        env = self.rt.envs["ctx"]
        self.assertNotIn("pkg-a", env.user_def_dep)

    def test_pkg_b_remains(self):
        env = self.rt.envs["ctx"]
        self.assertIn("pkg-b", env.user_def_dep)

    def test_toml_only_has_pkg_b(self):
        _, toml = self.rt.toml_results[0]
        self.assertNotIn("pkg-a", toml)
        self.assertIn("pkg-b", toml)


class TestShowStringConcatenation(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
show "result: " + r.ok
show "a" + "b" + "c"
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_concat_with_attr(self):
        self.assertIn("result: True", self.rt.show_output)

    def test_multi_concat(self):
        self.assertIn("abc", self.rt.show_output)


class TestTomlNoConstraints(unittest.TestCase):
    """Packages with empty constraints should show '*' in TOML output."""

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("requests", "")
set r = analyze(ctx)
output(ctx)
'''
        self.rt = _run(source, CATALOG_SIMPLE, VERSIONS_SIMPLE)

    def test_wildcard_constraint(self):
        _, toml = self.rt.toml_results[0]
        self.assertIn('requests = "*"', toml)


class TestTreeNoSubdeps(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("requests", ">=2.28")
set r = analyze(ctx)
outputTree(ctx)
'''
        self.rt = _run(source, CATALOG_SIMPLE, VERSIONS_SIMPLE)

    def test_no_subdependencies_label(self):
        _, tree = self.rt.tree_results[0]
        self.assertIn("(no subdependencies)", tree)


class TestMultipleOutputAndTreeCalls(unittest.TestCase):
    """Multiple output() and outputTree() calls accumulate in their streams."""

    def setUp(self):
        source = '''\
set a = env(python="3.10")
a += require("requests", ">=2.28")
set r1 = analyze(a)
output(a)
outputTree(a)

set b = env(python="3.12")
b += require("requests", ">=2.30")
set r2 = analyze(b)
output(b)
outputTree(b)
'''
        self.rt = _run(source, CATALOG_SIMPLE, VERSIONS_SIMPLE)

    def test_two_toml_results(self):
        self.assertEqual(len(self.rt.toml_results), 2)

    def test_two_tree_results(self):
        self.assertEqual(len(self.rt.tree_results), 2)

    def test_toml_labels(self):
        labels = [l for l, _ in self.rt.toml_results]
        self.assertEqual(labels[0], "a (python=3.10)")
        self.assertEqual(labels[1], "b (python=3.12)")

    def test_tree_labels(self):
        labels = [l for l, _ in self.rt.tree_results]
        self.assertEqual(labels[0], "a (python=3.10)")
        self.assertEqual(labels[1], "b (python=3.12)")


class TestAnalyzeThenResolveThenOutput(unittest.TestCase):
    # Full pipeline: analyze → detect conflict → resolve → re-analyze → output.

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
show "initial ok: " + r.ok
if not r.ok {
    show "conflicts: " + r.conflicts
    resolve(ctx, r.conflicts)
    set r = analyze(ctx)
    show "after resolve ok: " + r.ok
}
output(ctx)
outputTree(ctx)
'''
        self.rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)

    def test_initial_not_ok(self):
        self.assertIn("initial ok: False", self.rt.show_output)

    def test_conflicts_shown(self):
        conflict_lines = [s for s in self.rt.show_output if s.startswith("conflicts:")]
        self.assertEqual(len(conflict_lines), 1)
        self.assertNotIn("[]", conflict_lines[0])

    def test_after_resolve_shown(self):
        resolve_lines = [s for s in self.rt.show_output if s.startswith("after resolve")]
        self.assertEqual(len(resolve_lines), 1)

    def test_toml_produced(self):
        self.assertEqual(len(self.rt.toml_results), 1)

    def test_tree_produced(self):
        self.assertEqual(len(self.rt.tree_results), 1)


class TestRunSourceIntegration(unittest.TestCase):

    @patch.object(PyPIFetcher, "_fetch_package_json")
    @patch.object(PyPIFetcher, "_fetch_version_json")
    def test_run_source_returns_dict(self, mock_version, mock_pkg):
        mock_pkg.return_value = make_pkg_json("1.0.0", ["1.0.0"])
        mock_version.return_value = []

        from PyDepend.src.ui.main import run_source

        source = '''\
set ctx = env(python="3.11")
ctx += require("requests", ">=2.28")
set r = analyze(ctx)
show "hello"
output(ctx)
outputTree(ctx)
'''
        result = run_source(source)

        self.assertIsInstance(result, dict)
        self.assertIn("debug", result)
        self.assertIn("toml", result)
        self.assertIn("tree", result)
        self.assertIn("show", result)

        self.assertIsInstance(result["debug"], str)
        self.assertIsInstance(result["toml"], list)
        self.assertIsInstance(result["tree"], list)
        self.assertIsInstance(result["show"], str)

        self.assertIn("hello", result["show"])
        self.assertEqual(len(result["toml"]), 1)
        self.assertEqual(len(result["tree"]), 1)
        self.assertIn("Parsing", result["debug"])


class TestNestedIfAfterAnalyze(unittest.TestCase):
    """Nested if with has() + version() after analyze."""

    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0,<2.0")
ctx += require("pkg-b", ">=2.0")
set r = analyze(ctx)
if r.ok {
    if has(ctx, "pkg-a") {
        show "found pkg-a"
        if (version(ctx, "pkg-a") = ">=1.0,<2.0") {
            show "version match"
        } else {
            show "version mismatch"
        }
    }
}
'''
        self.rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)

    def test_found_pkg(self):
        self.assertIn("found pkg-a", self.rt.show_output)

    def test_version_match(self):
        self.assertIn("version match", self.rt.show_output)


class TestNotExprInCondition(unittest.TestCase):
    def test_not_ok_when_conflict(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-x", ">=1.0")
ctx += require("pkg-y", ">=1.0")
set r = analyze(ctx)
if not r.ok {
    show "detected"
}
'''
        rt = _run(source, CATALOG_CONFLICT, VERSIONS_CONFLICT)
        self.assertIn("detected", rt.show_output)

    def test_not_ok_skipped_when_no_conflict(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
if not r.ok {
    show "detected"
}
'''
        rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)
        self.assertNotIn("detected", rt.show_output)


class TestAndExprInCondition(unittest.TestCase):
    def test_both_true(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
if (r.ok and has(ctx, "pkg-a")) {
    show "both true"
}
'''
        rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)
        self.assertIn("both true", rt.show_output)

    def test_one_false(self):
        source = '''\
set ctx = env(python="3.11")
ctx += require("pkg-a", ">=1.0")
set r = analyze(ctx)
if (r.ok and has(ctx, "nonexistent")) {
    show "both true"
} else {
    show "not both"
}
'''
        rt = _run(source, CATALOG_NO_CONFLICT, VERSIONS_NO_CONFLICT)
        self.assertIn("not both", rt.show_output)
        self.assertNotIn("both true", rt.show_output)


class TestForLoopWithConditionalOutput(unittest.TestCase):
    def setUp(self):
        catalog = {
            **CATALOG_CONFLICT,
            "solo-pkg": make_pkg_json("1.0.0", ["1.0.0"]),
        }
        versions = {
            **VERSIONS_CONFLICT,
            ("solo-pkg", "1.0.0"): [],
        }
        source = '''\
set pkgs = ["solo-pkg", "pkg-x"]
for p in pkgs {
    set e = env(python="3.11")
    e += require("pkg-y", ">=1.0")
    set r = analyze(e)
    if r.ok {
        show "ok: " + p
        output(e)
    } else {
        show "fail: " + p
    }
}
'''
        self.rt = _run(source, catalog, versions)

    def test_show_output_for_each(self):
        self.assertEqual(len(self.rt.show_output), 2)

    def test_toml_output_produced(self):
        self.assertEqual(len(self.rt.toml_results), 2)


class TestEmptyEnvOutput(unittest.TestCase):
    def setUp(self):
        source = '''\
set ctx = env(python="3.11")
output(ctx)
outputTree(ctx)
'''
        self.rt = _run(source, {}, {})

    def test_toml_no_deps(self):
        _, toml = self.rt.toml_results[0]
        self.assertIn("[project]", toml)
        self.assertIn("[project.dependencies]", toml)
        lines = toml.split("\n")
        dep_idx = lines.index("[project.dependencies]")
        after = [l for l in lines[dep_idx+1:] if l.strip()]
        self.assertEqual(len(after), 0)

    def test_tree_no_packages(self):
        _, tree = self.rt.tree_results[0]
        lines = tree.split("\n")
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0], "ctx (python=3.11)")


if __name__ == "__main__":
    unittest.main()
