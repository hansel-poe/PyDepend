import json
import urllib.request
import urllib.error
from typing import Optional

from packaging.version import Version, InvalidVersion
from packaging.specifiers import SpecifierSet
from packaging.requirements import Requirement


class PyPIFetcher:
    """Fetches subdependencies from PyPI for packages declared in an Env."""

    PYPI_BASE_URL = "https://pypi.org/pypi"

    def __init__(self) -> None:
        self._package_cache: dict[str, Optional[dict]] = {}
        self._version_cache: dict[tuple[str, str], Optional[list[str]]] = {}

    def fetch_for_env(self, env) -> None:
        """Fetch subdependencies for every package in env.user_def_dep
        and store results in env.fetched_dep."""
        for package_name, constraints in env.user_def_dep.items():
            deps = self._fetch_package_deps(
                package_name, constraints, env.python_version
            )
            keys = [x for x in self._version_cache.keys() if x[0] == package_name.lower().replace("_", "-")]
            env.resolved_versions[package_name] = keys[-1][1] if keys else ""
            env.fetched_dep[package_name] = deps

    def _fetch_package_json(self, package_name: str) -> Optional[dict]:
        """GET /pypi/{package}/json — returns full package metadata, cached."""
        normalized = package_name.lower().replace("_", "-")
        if normalized in self._package_cache:
            return self._package_cache[normalized]

        url = f"{self.PYPI_BASE_URL}/{normalized}/json"
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
                self._package_cache[normalized] = data
                return data
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError):
            self._package_cache[normalized] = None
            return None

    def _fetch_version_json(
        self, package_name: str, version: str
    ) -> Optional[list[str]]:
        """GET /pypi/{package}/{version}/json — returns requires_dist list, cached."""
        normalized = package_name.lower().replace("_", "-")
        cache_key = (normalized, version)
        if cache_key in self._version_cache:
            return self._version_cache[cache_key]

        url = f"{self.PYPI_BASE_URL}/{normalized}/{version}/json"
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))
                requires_dist = data.get("info", {}).get("requires_dist")
                self._version_cache[cache_key] = requires_dist
                return requires_dist
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError):
            self._version_cache[cache_key] = None
            return None

    @staticmethod
    def _normalize_constraints(constraints: list[str]) -> list[str]:
        """Normalize constraint strings: bare versions → '==', single '=' → '=='."""
        normalized = []
        for c in constraints:
            c = c.strip()
            if not c:
                continue
            if c[0].isdigit():
                normalized.append(f"=={c}")
            elif c.startswith("=") and not c.startswith("=="):
                normalized.append(f"={c}")
            else:
                normalized.append(c)
        return normalized

    def _get_available_versions(self, package_name: str) -> list[Version]:
        """Fetch and return stable versions for a package from PyPI."""
        pkg_data = self._fetch_package_json(package_name)
        if pkg_data is None:
            return []
        versions = []
        for v_str in pkg_data.get("releases", {}).keys():
            try:
                v = Version(v_str)
                if not v.is_prerelease and not v.is_devrelease:
                    versions.append(v)
            except InvalidVersion:
                continue
        return sorted(versions)

    def detect_conflicts(self, env) -> tuple[bool, list[str]]:
        constraints_map: dict[str, list[tuple[str, str]]] = {}

        for user_pkg, user_constraints in env.user_def_dep.items():
            norm = self._normalize_constraints(user_constraints)
            for c in norm:
                constraints_map.setdefault(user_pkg, []).append((c, f"user:{user_pkg}"))

            subdeps = env.fetched_dep.get(user_pkg, {})
            for subdep_name, subdep_specs in subdeps.items():
                norm_sub = self._normalize_constraints(subdep_specs)
                for c in norm_sub:
                    constraints_map.setdefault(subdep_name, []).append((c, f"subdep:{user_pkg}"))

        conflict_user_pkgs: list[str] = []

        for dep_pkg, constraint_pairs in constraints_map.items():
            sources = set(src for _, src in constraint_pairs)
            if len(sources) < 2:
                continue

            all_constraints = [c for c, _ in constraint_pairs]
            try:
                spec = SpecifierSet(",".join(all_constraints))
            except Exception:
                for _, src in constraint_pairs:
                    if src.startswith("subdep:"):
                        parent = src.split(":", 1)[1]
                        if parent not in conflict_user_pkgs:
                            conflict_user_pkgs.append(parent)
                continue

            available = self._get_available_versions(dep_pkg)
            matching = [v for v in available if v in spec]

            if not matching:
                for _, src in constraint_pairs:
                    if src.startswith("subdep:"):
                        parent = src.split(":", 1)[1]
                        if parent not in conflict_user_pkgs:
                            conflict_user_pkgs.append(parent)
                    elif src.startswith("user:"):
                        pkg = src.split(":", 1)[1]
                        if pkg not in conflict_user_pkgs:
                            conflict_user_pkgs.append(pkg)

        ok = len(conflict_user_pkgs) == 0
        return (ok, conflict_user_pkgs)

    def _resolve_version(
        self,
        package_name: str,
        constraints: list[str],
        available_versions: list[str],
        latest_version: str,
    ) -> str:
        """Find the highest stable version matching all constraints.
        Falls back to latest_version if no match or empty constraints."""
        if not constraints:
            return latest_version

        normalized = self._normalize_constraints(constraints)

        spec = SpecifierSet(",".join(normalized))

        parsed: list[Version] = []
        for v_str in available_versions:
            try:
                v = Version(v_str)
                if not v.is_prerelease and not v.is_devrelease:
                    parsed.append(v)
            except InvalidVersion:
                continue

        matching = [v for v in parsed if v in spec]
        if matching:
            return str(max(matching))
        return latest_version

    def _fetch_package_deps(
        self,
        package_name: str,
        constraints: list[str],
        python_version: str,
    ) -> dict[str, list[str]]:
        """Orchestrate version resolution + dependency fetching for one package."""
        pkg_data = self._fetch_package_json(package_name)
        if pkg_data is None:
            return {}

        latest_version = pkg_data.get("info", {}).get("version", "")
        available_versions = list(pkg_data.get("releases", {}).keys())

        resolved_version = self._resolve_version(
            package_name, constraints, available_versions, latest_version
        )

        requires_dist = self._fetch_version_json(package_name, resolved_version)

        return self._parse_requires_dist(requires_dist, python_version)

    @staticmethod
    def _parse_requires_dist(
        requires_dist: Optional[list[str]],
        python_version: str,
    ) -> dict[str, list[str]]:
        """Parse PEP 508 dependency strings, filtering out extras and
        evaluating python_version markers."""
        if requires_dist is None:
            return {}

        result: dict[str, list[str]] = {}
        env_markers = {"python_version": python_version}

        for dep_string in requires_dist:
            try:
                req = Requirement(dep_string)
            except Exception:
                continue

            if req.marker is not None:
                marker_str = str(req.marker)
                if "extra ==" in marker_str or "extra ==" in marker_str.replace("'", '"'):
                    continue
                if not req.marker.evaluate(env_markers):
                    continue

            dep_name = req.name.lower()
            specs = [str(s) for s in req.specifier]

            if dep_name in result:
                result[dep_name].extend(specs)
            else:
                result[dep_name] = specs

        return result
