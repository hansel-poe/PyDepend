import unittest
from unittest.mock import patch

from PyDepend.src.libs.pypi_fetcher import PyPIFetcher
from PyDepend.src.ast.program import Env


class TestResolveVersion(unittest.TestCase):

    def setUp(self):
        self.fetcher = PyPIFetcher()

    def test_exact_match(self):
        result = self.fetcher._resolve_version(
            "numpy", ["==1.26.0"],
            ["1.25.0", "1.26.0", "1.27.0"], "1.27.0"
        )
        self.assertEqual(result, "1.26.0")

    def test_range_selects_highest(self):
        result = self.fetcher._resolve_version(
            "numpy", [">=1.26", "<2.0"],
            ["1.25.0", "1.26.0", "1.26.4", "2.0.0", "2.1.0"], "2.1.0"
        )
        self.assertEqual(result, "1.26.4")

    def test_no_match_falls_back_to_latest(self):
        result = self.fetcher._resolve_version(
            "numpy", [">=99.0"],
            ["1.25.0", "1.26.0"], "1.26.0"
        )
        self.assertEqual(result, "1.26.0")

    def test_empty_constraints_returns_latest(self):
        result = self.fetcher._resolve_version(
            "numpy", [],
            ["1.25.0", "1.26.0"], "1.26.0"
        )
        self.assertEqual(result, "1.26.0")

    def test_skips_prerelease(self):
        result = self.fetcher._resolve_version(
            "numpy", [">=1.26"],
            ["1.26.0", "1.27.0rc1", "1.27.0"], "1.27.0"
        )
        self.assertEqual(result, "1.27.0")

    def test_skips_devrelease(self):
        result = self.fetcher._resolve_version(
            "numpy", [">=1.26"],
            ["1.26.0", "1.27.0.dev1"], "1.27.0.dev1"
        )
        self.assertEqual(result, "1.26.0")

    def test_single_constraint(self):
        result = self.fetcher._resolve_version(
            "pandas", [">=2.0"],
            ["1.5.0", "2.0.0", "2.1.0", "2.2.0"], "2.2.0"
        )
        self.assertEqual(result, "2.2.0")

    def test_bare_version_treated_as_exact(self):
        result = self.fetcher._resolve_version(
            "torch", ["2.5"],
            ["2.4.0", "2.5.0", "2.6.0"], "2.6.0"
        )
        self.assertEqual(result, "2.5.0")


class TestParseRequiresDist(unittest.TestCase):

    def test_simple_dep(self):
        result = PyPIFetcher._parse_requires_dist(
            ["numpy>=1.22.4"], "3.11"
        )
        self.assertEqual(result, {"numpy": [">=1.22.4"]})

    def test_filters_extra_only(self):
        result = PyPIFetcher._parse_requires_dist(
            ['pytest>=7.3.2; extra == "test"'], "3.11"
        )
        self.assertEqual(result, {})

    def test_python_version_match(self):
        result = PyPIFetcher._parse_requires_dist(
            ['numpy>=1.23.2; python_version == "3.11"'], "3.11"
        )
        self.assertEqual(result, {"numpy": [">=1.23.2"]})

    def test_python_version_no_match(self):
        result = PyPIFetcher._parse_requires_dist(
            ['numpy>=1.22.4; python_version < "3.11"'], "3.11"
        )
        self.assertEqual(result, {})

    def test_combined_extra_and_python_version_excluded(self):
        result = PyPIFetcher._parse_requires_dist(
            ['scipy>=1.7; python_version >= "3.8" and extra == "full"'], "3.11"
        )
        self.assertEqual(result, {})

    def test_none_requires_dist(self):
        result = PyPIFetcher._parse_requires_dist(None, "3.11")
        self.assertEqual(result, {})

    def test_no_specifier(self):
        result = PyPIFetcher._parse_requires_dist(["six"], "3.11")
        self.assertEqual(result, {"six": []})

    def test_multiple_python_version_entries(self):
        result = PyPIFetcher._parse_requires_dist(
            [
                'numpy>=1.22.4; python_version < "3.11"',
                'numpy>=1.23.2; python_version == "3.11"',
                'numpy>=1.26.0; python_version >= "3.12"',
            ],
            "3.11"
        )
        self.assertEqual(result, {"numpy": [">=1.23.2"]})

    def test_multiple_specifiers_on_one_dep(self):
        result = PyPIFetcher._parse_requires_dist(
            ["numpy>=1.22.4,<2.0"], "3.11"
        )
        self.assertIn("numpy", result)
        self.assertEqual(len(result["numpy"]), 2)


class TestFetchForEnv(unittest.TestCase):

    @patch.object(PyPIFetcher, "_fetch_package_json")
    @patch.object(PyPIFetcher, "_fetch_version_json")
    def test_basic_fetch(self, mock_version_json, mock_package_json):
        mock_package_json.return_value = {
            "info": {"version": "2.25.0"},
            "releases": {"2.24.0": [], "2.25.0": []},
        }
        mock_version_json.return_value = [
            "packaging>=24.1",
            "pip>=24.2",
            'graphviz>=0.20.3; extra == "graphviz"',
        ]

        env = Env("test", "3.11", {"pipdeptree": [">=2.24"]})
        fetcher = PyPIFetcher()
        fetcher.fetch_for_env(env)

        self.assertIn("pipdeptree", env.fetched_dep)
        deps = env.fetched_dep["pipdeptree"]
        self.assertIn("packaging", deps)
        self.assertIn("pip", deps)
        self.assertNotIn("graphviz", deps)

    @patch.object(PyPIFetcher, "_fetch_package_json")
    def test_package_not_found(self, mock_package_json):
        mock_package_json.return_value = None

        env = Env("test", "3.11", {"nonexistent": [">=1.0"]})
        fetcher = PyPIFetcher()
        fetcher.fetch_for_env(env)

        self.assertEqual(env.fetched_dep["nonexistent"], {})

    @patch.object(PyPIFetcher, "_fetch_package_json")
    @patch.object(PyPIFetcher, "_fetch_version_json")
    def test_multiple_packages(self, mock_version_json, mock_package_json):
        def pkg_json_side_effect(name):
            return {
                "info": {"version": "1.0.0"},
                "releases": {"1.0.0": []},
            }

        def version_json_side_effect(name, version):
            if name == "pkg-a":
                return ["dep-x>=1.0"]
            return ["dep-y>=2.0"]

        mock_package_json.side_effect = pkg_json_side_effect
        mock_version_json.side_effect = version_json_side_effect

        env = Env("test", "3.11", {"pkg-a": [">=1.0"], "pkg-b": [">=1.0"]})
        fetcher = PyPIFetcher()
        fetcher.fetch_for_env(env)

        self.assertIn("dep-x", env.fetched_dep["pkg-a"])
        self.assertIn("dep-y", env.fetched_dep["pkg-b"])

    @patch.object(PyPIFetcher, "_fetch_package_json")
    @patch.object(PyPIFetcher, "_fetch_version_json")
    def test_version_fallback_to_latest(self, mock_version_json, mock_package_json):
        mock_package_json.return_value = {
            "info": {"version": "3.0.0"},
            "releases": {"2.0.0": [], "3.0.0": []},
        }
        mock_version_json.return_value = ["some-dep>=1.0"]

        env = Env("test", "3.11", {"pkg": [">=99.0"]})
        fetcher = PyPIFetcher()
        fetcher.fetch_for_env(env)

        # Should have fallen back to latest (3.0.0) and fetched its deps
        mock_version_json.assert_called_with("pkg", "3.0.0")
        self.assertIn("some-dep", env.fetched_dep["pkg"])


if __name__ == "__main__":
    unittest.main()
