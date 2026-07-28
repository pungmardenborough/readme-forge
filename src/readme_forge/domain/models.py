from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DetectedLanguage:
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class DetectedFramework:
    name: str

    def __str__(self) -> str:
        return self.name


@dataclass(frozen=True)
class PackageManager:
    name: str
    install_command: str = ""


@dataclass(frozen=True)
class CIWorkflow:
    name: str
    commands: tuple[str, ...] = ()


@dataclass
class ProjectAnalysis:
    project_name: str | None = None
    description: str | None = None
    languages: list[DetectedLanguage] = field(default_factory=list)
    frameworks: list[DetectedFramework] = field(default_factory=list)
    package_managers: list[PackageManager] = field(default_factory=list)
    entry_points: list[str] = field(default_factory=list)
    install_commands: list[str] = field(default_factory=list)
    run_commands: list[str] = field(default_factory=list)
    test_commands: list[str] = field(default_factory=list)
    env_vars: list[str] = field(default_factory=list)
    has_docker: bool = False
    has_docker_compose: bool = False
    ci_workflows: list[CIWorkflow] = field(default_factory=list)
    license_type: str | None = None
    project_structure: str = ""
    file_count: int = 0
    language_files: dict[str, int] = field(default_factory=dict)

    @property
    def has_any_ci(self) -> bool:
        return len(self.ci_workflows) > 0

    @property
    def has_any_test_command(self) -> bool:
        return len(self.test_commands) > 0

    @property
    def has_any_env_vars(self) -> bool:
        return len(self.env_vars) > 0

    @property
    def has_docker_support(self) -> bool:
        return self.has_docker or self.has_docker_compose

    @property
    def supported_sections(self) -> list[str]:
        sections = ["title", "description"]
        if self.languages or self.frameworks:
            sections.append("tech_stack")
        if self.project_structure:
            sections.append("project_structure")
        if self.install_commands:
            sections.append("installation")
        if self.has_any_env_vars:
            sections.append("environment_variables")
        if self.run_commands:
            sections.append("usage")
        if self.entry_points:
            sections.append("cli_reference")
        if self.has_any_test_command:
            sections.append("testing")
        if self.has_docker_support:
            sections.append("docker")
        if self.ci_workflows:
            sections.append("ci_cd")
        if self.license_type:
            sections.append("license")
        sections.append("features")
        sections.append("contributing")
        return sections

    def summary(self) -> str:
        lines = [
            f"Project Name: {self.project_name or 'Unknown'}",
            f"Description: {self.description or 'N/A'}",
            f"Languages: {', '.join(str(lang) for lang in self.languages) or 'None detected'}",
            f"Frameworks: {', '.join(str(fw) for fw in self.frameworks) or 'None detected'}",
            f"Package Managers: {', '.join(pm.name for pm in self.package_managers) or 'None detected'}",
            f"Entry Points: {', '.join(self.entry_points) or 'None detected'}",
            f"Install Commands: {', '.join(self.install_commands) or 'None detected'}",
            f"Run Commands: {', '.join(self.run_commands) or 'None detected'}",
            f"Test Commands: {', '.join(self.test_commands) or 'None detected'}",
            f"Environment Variables: {', '.join(self.env_vars) or 'None detected'}",
            f"Docker: {'Yes' if self.has_docker_support else 'No'}",
            f"CI Workflows: {', '.join(w.name for w in self.ci_workflows) or 'None detected'}",
            f"License: {self.license_type or 'Not detected'}",
            f"File Count: {self.file_count}",
        ]
        return "\n".join(lines)
