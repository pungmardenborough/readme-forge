from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from readme_forge.domain.interfaces import RepositoryAnalyzer, ScannedFile
from readme_forge.domain.models import (
    CIWorkflow,
    DetectedFramework,
    DetectedLanguage,
    PackageManager,
    ProjectAnalysis,
)
from readme_forge.utils.logging import get_logger

logger = get_logger("analyzer")

LANGUAGE_MAP: dict[str, str] = {
    ".py": "Python",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".jsx": "JavaScript",
    ".rs": "Rust",
    ".go": "Go",
    ".java": "Java",
    ".kt": "Kotlin",
    ".scala": "Scala",
    ".rb": "Ruby",
    ".php": "PHP",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cs": "C#",
    ".swift": "Swift",
    ".r": "R",
    ".m": "Objective-C",
    ".sh": "Shell",
    ".bat": "Batch",
    ".ps1": "PowerShell",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".json": "JSON",
    ".toml": "TOML",
    ".md": "Markdown",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".less": "Less",
    ".sql": "SQL",
    ".lua": "Lua",
    ".zig": "Zig",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".clj": "Clojure",
    ".hs": "Haskell",
    ".ml": "OCaml",
    ".svelte": "Svelte",
    ".vue": "Vue",
}

FRAMEWORK_PATTERNS: dict[str, str] = {
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "express": "Express.js",
    "react": "React",
    "vue": "Vue.js",
    "angular": "Angular",
    "spring": "Spring Boot",
    "next": "Next.js",
    "nuxt": "Nuxt.js",
    "svelte": "Svelte",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "jupyter": "Jupyter",
    "actix": "Actix-web",
    "rocket": "Rocket",
    "axum": "Axum",
    "tokio": "Tokio",
    "ruby on rails": "Ruby on Rails",
    "sinatra": "Sinatra",
    "laravel": "Laravel",
    "symfony": "Symfony",
    "asp.net": "ASP.NET",
    "entity framework": "Entity Framework",
    "gin": "Gin",
    "echo": "Echo",
    "fiber": "Fiber",
    "gorilla": "Gorilla Mux",
    "cobra": "Cobra",
    "viper": "Viper",
}

PKG_MANAGERS: dict[str, PackageManager] = {
    "pip": PackageManager("pip", "pip install"),
    "poetry": PackageManager("Poetry", "poetry install"),
    "npm": PackageManager("npm", "npm install"),
    "yarn": PackageManager("Yarn", "yarn install"),
    "pnpm": PackageManager("pnpm", "pnpm install"),
    "cargo": PackageManager("Cargo", "cargo build"),
    "go": PackageManager("Go Modules", "go build"),
    "maven": PackageManager("Maven", "mvn install"),
    "gradle": PackageManager("Gradle", "gradle build"),
    "bundler": PackageManager("Bundler", "bundle install"),
    "composer": PackageManager("Composer", "composer install"),
    "nuget": PackageManager("NuGet", "dotnet restore"),
}


def _parse_toml(text: str) -> dict[str, Any] | None:
    import tomllib
    try:
        return tomllib.loads(text)
    except Exception:
        return None


class DefaultRepositoryAnalyzer(RepositoryAnalyzer):
    def analyze(self, files: list[ScannedFile], repo_path: Path) -> ProjectAnalysis:
        analysis = ProjectAnalysis()
        file_map: dict[str, ScannedFile] = {str(f.path): f for f in files}

        self._detect_project_name_and_description(analysis, file_map)
        self._detect_languages(files, analysis)
        self._detect_package_managers(file_map, analysis)
        self._detect_frameworks(file_map, analysis)
        self._detect_entry_points(file_map, analysis)
        self._detect_commands(file_map, analysis)
        self._detect_env_vars(file_map, analysis)
        self._detect_docker(file_map, analysis)
        self._detect_ci_workflows(file_map, analysis)
        self._detect_license(file_map, analysis, repo_path)
        self._build_structure(files, analysis)
        analysis.file_count = len(files)

        return analysis

    def _detect_project_name_and_description(
        self, analysis: ProjectAnalysis, file_map: dict[str, ScannedFile]
    ) -> None:
        for path, f in file_map.items():
            name = Path(path).name
            if name == "pyproject.toml":
                data = _parse_toml(f.content)
                if data:
                    project = data.get("project", {}) or data.get("tool", {}).get("poetry", {})
                    if isinstance(project, dict):
                        analysis.project_name = analysis.project_name or project.get("name")
                        analysis.description = analysis.description or project.get("description")
            elif name == "package.json":
                try:
                    data = json.loads(f.content)
                    analysis.project_name = analysis.project_name or data.get("name")
                    analysis.description = analysis.description or data.get("description")
                except json.JSONDecodeError:
                    pass
            elif name == "Cargo.toml":
                data = _parse_toml(f.content)
                if data:
                    pkg = data.get("package", {})
                    analysis.project_name = analysis.project_name or pkg.get("name")
                    analysis.description = analysis.description or pkg.get("description")
            elif name == "setup.py":
                m = re.search(r"""name\s*=\s*['\"]([^'\"]+)['\"]""", f.content)
                if m:
                    analysis.project_name = analysis.project_name or m.group(1)
                m = re.search(r"""description\s*=\s*['\"]([^'\"]+)['\"]""", f.content)
                if m:
                    analysis.description = analysis.description or m.group(1)

    def _detect_languages(
        self, files: list[ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        ext_count: Counter[str] = Counter()
        for f in files:
            ext = Path(str(f.path)).suffix.lower()
            if ext in LANGUAGE_MAP:
                ext_count[LANGUAGE_MAP[ext]] += 1
        if ext_count:
            for lang in ext_count:
                analysis.languages.append(DetectedLanguage(name=lang))
            analysis.language_files = dict(ext_count.most_common())

    def _detect_package_managers(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        name_pkg: dict[str, str] = {
            "pyproject.toml": "pip",
            "Pipfile": "pip",
            "requirements.txt": "pip",
            "poetry.lock": "poetry",
            "package.json": "npm",
            "yarn.lock": "yarn",
            "pnpm-lock.yaml": "pnpm",
            "Cargo.toml": "cargo",
            "Cargo.lock": "cargo",
            "go.mod": "go",
            "go.sum": "go",
            "pom.xml": "maven",
            "build.gradle": "gradle",
            "Gemfile": "bundler",
            "Gemfile.lock": "bundler",
            "composer.json": "composer",
            "composer.lock": "composer",
        }
        seen: set[str] = set()
        for path in file_map:
            fn = Path(path).name
            pkg_name = name_pkg.get(fn)
            if pkg_name and pkg_name not in seen:
                seen.add(pkg_name)
                pm = PKG_MANAGERS.get(pkg_name)
                if pm and pm not in analysis.package_managers:
                    analysis.package_managers.append(pm)

    def _detect_frameworks(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        all_text = ""
        for path in ("pyproject.toml", "package.json", "Cargo.toml", "go.mod",
                     "requirements.txt", "Pipfile", "Gemfile", "composer.json"):
            f = file_map.get(path)
            if f:
                all_text += f.content.lower() + "\n"
        found: set[str] = set()
        for key, name in FRAMEWORK_PATTERNS.items():
            if key in all_text and name not in found:
                analysis.frameworks.append(DetectedFramework(name=name))
                found.add(name)

    def _detect_entry_points(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        pyproject = file_map.get("pyproject.toml")
        if pyproject:
            data = _parse_toml(pyproject.content)
            if data:
                scripts = (data.get("project", {}) or {}).get("scripts", {})
                if isinstance(scripts, dict):
                    for name, cmd in scripts.items():
                        analysis.entry_points.append(f"{name}: {cmd}")
        pkg_json = file_map.get("package.json")
        if pkg_json:
            try:
                data = json.loads(pkg_json.content)
                bin = data.get("bin", {})
                if isinstance(bin, dict):
                    for name, cmd in bin.items():
                        analysis.entry_points.append(f"{name}: {cmd}")
                elif isinstance(bin, str):
                    analysis.entry_points.append(bin)
            except json.JSONDecodeError:
                pass

    def _detect_commands(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        pyproject = file_map.get("pyproject.toml")
        if pyproject:
            data = _parse_toml(pyproject.content)
            if data:
                scripts = (data.get("project", {}) or {}).get("scripts", {})
                if isinstance(scripts, dict):
                    for name, cmd in scripts.items():
                        analysis.run_commands.append(f"{name}: {cmd}")
        pkg_json = file_map.get("package.json")
        if pkg_json:
            try:
                data = json.loads(pkg_json.content)
                scripts = data.get("scripts", {})
                if isinstance(scripts, dict):
                    for name, cmd in scripts.items():
                        if name == "test":
                            analysis.test_commands.append(f"npm test: {cmd}")
                        elif name in ("start", "dev", "serve"):
                            analysis.run_commands.append(f"npm {name}: {cmd}")
                        else:
                            analysis.run_commands.append(f"npm {name}: {cmd}")
            except json.JSONDecodeError:
                pass
        if "Makefile" in file_map:
            analysis.run_commands.append("make")
        if not analysis.install_commands:
            if "requirements.txt" in file_map:
                analysis.install_commands.append("pip install -r requirements.txt")
            elif "pyproject.toml" in file_map:
                analysis.install_commands.append("pip install .")
            elif "package.json" in file_map:
                analysis.install_commands.append("npm install")
            elif "Cargo.toml" in file_map:
                analysis.install_commands.append("cargo build --release")
            elif "go.mod" in file_map:
                analysis.install_commands.append("go build")
            elif "Gemfile" in file_map:
                analysis.install_commands.append("bundle install")
        if not analysis.test_commands:
            if "pyproject.toml" in file_map:
                data = _parse_toml(file_map["pyproject.toml"].content)
                if data:
                    opts = str(data.get("project", {}).get("optional-dependencies", {}))
                    if "pytest" in opts or data.get("tool", {}).get("pytest"):
                        analysis.test_commands.append("pytest")
            if "setup.py" in file_map and "pytest" in file_map["setup.py"].content:
                analysis.test_commands.append("pytest")
            if not analysis.test_commands:
                for path in file_map:
                    if Path(path).name == "Makefile":
                        analysis.test_commands.append("make test")
                        break

    def _detect_env_vars(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        env_example = file_map.get(".env.example")
        if env_example:
            for line in env_example.content.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    var_name = line.split("=", 1)[0].strip()
                    if var_name:
                        analysis.env_vars.append(var_name)
        for path, f in file_map.items():
            if path.endswith(".env.example"):
                continue
            if Path(path).name == ".env":
                for line in f.content.splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" in line:
                        var_name = line.split("=", 1)[0].strip()
                        if var_name and var_name not in analysis.env_vars:
                            analysis.env_vars.append(var_name)

    def _detect_docker(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        analysis.has_docker = "Dockerfile" in file_map or any(
            "Dockerfile" in str(p) for p in file_map
        )
        analysis.has_docker_compose = any(
            "docker-compose" in str(p) for p in file_map
        )

    def _detect_ci_workflows(
        self, file_map: dict[str, ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        for path, f in file_map.items():
            if ".github/workflows" in path.replace("\\", "/") and path.endswith((".yml", ".yaml")):
                name = Path(path).stem
                commands: list[str] = []
                for line in f.content.splitlines():
                    stripped = line.strip()
                    if stripped.startswith("run:"):
                        commands.append(stripped.replace("run:", "").strip())
                    elif stripped.startswith("- run:"):
                        commands.append(stripped.replace("- run:", "").strip())
                commands = [c for c in commands if c]
                analysis.ci_workflows.append(
                    CIWorkflow(name=name, commands=tuple(commands))
                )

    def _detect_license(
        self,
        file_map: dict[str, ScannedFile],
        analysis: ProjectAnalysis,
        repo_path: Path,
    ) -> None:
        license_file = (
            file_map.get("LICENSE")
            or file_map.get("LICENSE.txt")
            or file_map.get("LICENSE.md")
        )
        if license_file:
            text = license_file.content[:500].lower()
            for lic_name in (
                "mit", "apache", "gpl", "bsd", "mpl",
                "lgpl", "unlicense", "cc0", "agpl",
            ):
                if lic_name in text:
                    analysis.license_type = lic_name.upper()
                    break
        if not analysis.license_type:
            for path in file_map:
                pname = Path(path).name.upper()
                if pname.startswith("LICENSE"):
                    analysis.license_type = "See LICENSE file"
                    break
        pyproject = file_map.get("pyproject.toml")
        if pyproject and not analysis.license_type:
            data = _parse_toml(pyproject.content)
            if data:
                lic = (data.get("project", {}) or {}).get("license", "")
                if isinstance(lic, dict):
                    analysis.license_type = lic.get("text") or lic.get("name")
                elif isinstance(lic, str):
                    analysis.license_type = lic
        if not analysis.license_type:
            pkg_json = file_map.get("package.json")
            if pkg_json:
                try:
                    data = json.loads(pkg_json.content)
                    analysis.license_type = data.get("license")
                except json.JSONDecodeError:
                    pass

    def _build_structure(
        self, files: list[ScannedFile], analysis: ProjectAnalysis
    ) -> None:
        tree: dict[str, Any] = {}
        for f in files:
            parts = Path(str(f.path)).parts
            node = tree
            for i, part in enumerate(parts):
                if i == len(parts) - 1:
                    node[part] = "file"
                else:
                    sub = node.setdefault(part, {})
                    assert isinstance(sub, dict)
                    node = sub

        lines: list[str] = []

        def _render(node: Any, prefix: str = "", is_last: bool = True) -> None:
            if isinstance(node, str):
                return
            items = list(node.items())
            for i, (key, val) in enumerate(items):
                last = i == len(items) - 1
                connector = "└── " if last else "├── "
                lines.append(f"{prefix}{connector}{key}")
                if isinstance(val, dict) and val:
                    ext = "    " if last else "│   "
                    _render(val, prefix + ext, last)

        _render(tree)
        analysis.project_structure = "\n".join(lines)
