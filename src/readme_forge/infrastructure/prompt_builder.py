from __future__ import annotations

from readme_forge.domain.models import ProjectAnalysis


def build_generation_prompt(analysis: ProjectAnalysis, language: str = "en") -> str:
    lang_instruction = (
        "Generate the README in Indonesian (Bahasa Indonesia)."
        if language == "id"
        else "Generate the README in English."
    )

    sections = analysis.supported_sections
    sections_str = "\n".join(f"- {s}" for s in sections)

    env_block = ""
    if analysis.has_any_env_vars:
        env_block = "Environment Variables:\n" + "\n".join(
            f"- {v}" for v in analysis.env_vars
        )

    ci_block = ""
    if analysis.has_any_ci:
        for wf in analysis.ci_workflows:
            ci_block += f"\nWorkflow: {wf.name}"
            if wf.commands:
                ci_block += "\n" + "\n".join(f"  - {c}" for c in wf.commands[:5])

    structure_block = (
        "Project Structure:\n```\n" + analysis.project_structure + "\n```"
        if analysis.project_structure
        else ""
    )

    header = "You are a professional technical writer. Generate a polished README.md for the following project."
    prompt = f"""{header}

{lang_instruction}

CRITICAL RULES:
- ONLY include sections that are supported by the evidence below.
- NEVER invent features, commands, or capabilities.
- Base every statement strictly on the data provided.
- Do NOT expose API keys, secrets, or sensitive values.
- Output pure Markdown with no surrounding commentary.
- Use clear, professional language.

Based on the repository analysis, include ONLY these sections that have supporting evidence:
{sections_str}

---
REPOSITORY ANALYSIS DATA
---
Project Name: {analysis.project_name or 'Unknown'}
Description: {analysis.description or 'Not provided in config files'}
Languages: {', '.join(str(lang) for lang in analysis.languages) or 'Not detected'}
Frameworks: {', '.join(str(fw) for fw in analysis.frameworks) or 'None detected'}
Package Managers: {', '.join(pm.name for pm in analysis.package_managers) or 'None detected'}
Entry Points: {', '.join(analysis.entry_points) or 'None detected'}
Install Commands: {', '.join(analysis.install_commands) or 'Not detected'}
Run Commands: {', '.join(analysis.run_commands) or 'Not detected'}
Test Commands: {', '.join(analysis.test_commands) or 'Not detected'}
License: {analysis.license_type or 'Not detected'}
Docker: {'Yes' if analysis.has_docker_support else 'No'}
Docker Compose: {'Yes' if analysis.has_docker_compose else 'No'}

{env_block}
{ci_block}
{structure_block}
---

Generate the README now. Only the markdown content, no other text."""
    return prompt
