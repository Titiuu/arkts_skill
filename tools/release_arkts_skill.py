#!/usr/bin/env python3
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
SOURCE_SKILL_ROOT = REPO_ROOT / "skills" / "arkts-skill"
SOURCE_REFERENCES = SOURCE_SKILL_ROOT / "references"
SOURCE_SCRIPTS = SOURCE_SKILL_ROOT / "scripts"
GUIDE_ROOT = REPO_ROOT / "ArkTS-Language-Guide"
API_REFERENCE_ROOT = REPO_ROOT / "ArkTS-API-Reference"
LINTER_ROOT = REPO_ROOT / "linter"
LINTER_SUMMARY = LINTER_ROOT / "ArkTS_Syntax_Knowledge_From_Linter.md"
LINTER_EXAMPLES_ROOT = LINTER_ROOT / "examples"
ARKTS_CLI_README = REPO_ROOT / "arkts-cli" / "README.md"

RELEASE_ROOT = REPO_ROOT / "release" / "arkts-skill"
RELEASE_REFERENCES = RELEASE_ROOT / "references"
RELEASE_SCRIPTS = RELEASE_ROOT / "scripts"
RELEASE_DOCS_ROOT = RELEASE_ROOT / "docs"
RELEASE_GUIDE_ROOT = RELEASE_DOCS_ROOT / "ArkTS-Language-Guide"
RELEASE_API_REFERENCE_ROOT = RELEASE_DOCS_ROOT / "ArkTS-API-Reference"
RELEASE_LINTER_ROOT = RELEASE_DOCS_ROOT / "linter"
RELEASE_LINTER_EXAMPLES_ROOT = RELEASE_LINTER_ROOT / "examples"


def main() -> int:
    validate_inputs()
    rebuild_source_indexes()
    prepare_release_root()
    copy_runtime_assets()
    rewrite_release_metadata()
    write_release_readme()
    print_release_summary()
    return 0


def validate_inputs() -> None:
    required = [
        SOURCE_SKILL_ROOT / "SKILL.md",
        SOURCE_SCRIPTS / "search_docs.py",
        SOURCE_SCRIPTS / "build_index.py",
        SOURCE_REFERENCES / "doc_index.json",
        SOURCE_REFERENCES / "snippet_index.json",
        SOURCE_REFERENCES / "cli_index.json",
        SOURCE_REFERENCES / "topic_aliases.json",
        GUIDE_ROOT,
        API_REFERENCE_ROOT,
        LINTER_SUMMARY,
        LINTER_EXAMPLES_ROOT,
        ARKTS_CLI_README,
    ]
    missing = [path for path in required if not path.exists()]
    if missing:
        joined = "\n".join(f"- {path.relative_to(REPO_ROOT).as_posix()}" for path in missing)
        raise SystemExit(f"missing required release inputs:\n{joined}")


def rebuild_source_indexes() -> None:
    subprocess.run(
        ["python3", str(SOURCE_SCRIPTS / "build_index.py")],
        cwd=REPO_ROOT,
        check=True,
    )


def prepare_release_root() -> None:
    if RELEASE_ROOT.exists():
        shutil.rmtree(RELEASE_ROOT)
    RELEASE_REFERENCES.mkdir(parents=True, exist_ok=True)
    RELEASE_SCRIPTS.mkdir(parents=True, exist_ok=True)
    RELEASE_DOCS_ROOT.mkdir(parents=True, exist_ok=True)
    RELEASE_LINTER_EXAMPLES_ROOT.mkdir(parents=True, exist_ok=True)


def copy_runtime_assets() -> None:
    shutil.copy2(SOURCE_SKILL_ROOT / "SKILL.md", RELEASE_ROOT / "SKILL.md")
    shutil.copy2(SOURCE_SCRIPTS / "search_docs.py", RELEASE_SCRIPTS / "search_docs.py")
    shutil.copytree(GUIDE_ROOT, RELEASE_GUIDE_ROOT)
    shutil.copytree(API_REFERENCE_ROOT, RELEASE_API_REFERENCE_ROOT)
    shutil.copy2(LINTER_SUMMARY, RELEASE_LINTER_ROOT / LINTER_SUMMARY.name)
    shutil.copytree(LINTER_EXAMPLES_ROOT, RELEASE_LINTER_EXAMPLES_ROOT, dirs_exist_ok=True)

    for name in ("doc_index.json", "snippet_index.json", "cli_index.json", "topic_aliases.json"):
        shutil.copy2(SOURCE_REFERENCES / name, RELEASE_REFERENCES / name)


def rewrite_release_metadata() -> None:
    skill_text = (RELEASE_ROOT / "SKILL.md").read_text(encoding="utf-8")
    skill_text = skill_text.replace(
        "python3 skills/arkts-skill/scripts/search_docs.py --query \"<user request>\"",
        "python3 scripts/search_docs.py --query \"<user request>\"",
    )
    skill_text = skill_text.replace(
        "`ArkTS-Language-Guide/`",
        "`docs/ArkTS-Language-Guide/`",
    )
    skill_text = skill_text.replace(
        "`ArkTS-Language-Guide/",
        "`docs/ArkTS-Language-Guide/",
    )
    skill_text = skill_text.replace(
        "`ArkTS-Language-Guide/**/*.md`",
        "`docs/ArkTS-Language-Guide/**/*.md`",
    )
    skill_text = skill_text.replace(
        "`linter/ArkTS_Syntax_Knowledge_From_Linter.md`",
        "`docs/linter/ArkTS_Syntax_Knowledge_From_Linter.md`",
    )
    skill_text = skill_text.replace(
        "`ArkTS-API-Reference/`",
        "`docs/ArkTS-API-Reference/`",
    )
    skill_text = skill_text.replace(
        "`ArkTS-API-Reference/**/*.md`",
        "`docs/ArkTS-API-Reference/**/*.md`",
    )
    skill_text = skill_text.replace(
        "The distributable package is generated under `release/arkts-skill/` and rewrites paths so the copied directory stays self-contained.",
        "This copied package is self-contained. Open cited markdown files under `docs/ArkTS-Language-Guide/`, `docs/ArkTS-API-Reference/`, or `docs/linter/` when you need the original context.",
    )
    skill_text = skill_text.replace(
        "- ArkTS-specific syntax constraints and boundary cases summarized from `linter/ArkTS_Syntax_Knowledge_From_Linter.md`\n",
        "- ArkTS-specific syntax constraints and boundary cases summarized from `docs/linter/ArkTS_Syntax_Knowledge_From_Linter.md`\n",
    )
    skill_text = skill_text.replace(
        "- Source-repository command hints for checking and running pure non-UI `.ets` programs when those tools are available",
        "- Grounded references for pure non-UI `.ets` topics inside this copied package, without assuming external validation tools are present",
    )
    skill_text = skill_text.replace(
        "This skill is for retrieval. It does not default to running `arkts-cli` or `tools/snippets_cli.py`. In the source repository, it may suggest those commands as optional follow-ups when validation or execution would help. In copied release packages, do not suggest commands that depend on files outside the package.",
        "This skill is for retrieval. It does not default to running external validation or execution tools. In this copied package, do not suggest commands that depend on files outside the package.",
    )
    source_notice = (
        "If those files are stale after document edits, regenerate them and refresh the distributable package with:\n\n"
        "```bash\n"
        "python3 tools/release_arkts_skill.py\n"
        "```\n\n"
        "That command refreshes the source indexes and regenerates `release/arkts-skill/` as the distributable package."
    )
    release_notice = (
        "This package is generated from the source repository. Rebuild it there with:\n\n"
        "```bash\n"
        "python3 tools/release_arkts_skill.py\n"
        "```\n"
    )
    skill_text = skill_text.replace(source_notice, release_notice)
    old_workflow = (
        "2. Read the top results.\n"
        "3. Open the cited source document if you need exact wording or more context.\n"
        "4. If needed, open the cited markdown file for exact wording or more context.\n"
        "5. Answer using the result structure below."
    )
    new_workflow = (
        "2. Read the top results.\n"
        "3. Open the cited markdown file under `docs/ArkTS-Language-Guide/`, `docs/ArkTS-API-Reference/`, or `docs/linter/` if you need exact wording or more context.\n"
        "4. Answer using the result structure below."
    )
    skill_text = skill_text.replace(old_workflow, new_workflow)
    skill_text = skill_text.replace(
        "2. Read the top results.\n3. Open the cited source document if you need exact wording or more context.\n4. Answer using the result structure below.",
        new_workflow,
    )
    skill_text = skill_text.replace(
        "That command refreshes the source indexes and regenerates `release/arkts-skill/` as the distributable package.",
        "Do not rebuild indexes inside this copied package. Refresh it from the source repository instead.",
    )
    skill_text = skill_text.replace(
        "3. Open the cited source document if you need exact wording or more context.",
        "3. Open the cited markdown file under `docs/ArkTS-Language-Guide/`, `docs/ArkTS-API-Reference/`, or `docs/linter/` if you need exact wording or more context.",
    )
    source_validation_followups = (
        "## Validation follow-ups\n\n"
        "Only in the source repository, when validation is relevant, suggest one of these commands:\n\n"
        "```bash\n"
        "cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/example.ets --out-dir /abs/path/out --run\n"
        "```\n\n"
        "```bash\n"
        "python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md\n"
        "```\n"
    )
    release_validation_followups = (
        "## Validation follow-ups\n\n"
        "This copied package does not include `arkts-cli` or `tools/snippets_cli.py`.\n"
        "Do not suggest those commands from the release package. If the user needs execution or snippet validation, tell them to switch to the source repository.\n"
    )
    skill_text = skill_text.replace(source_validation_followups, release_validation_followups)
    (RELEASE_ROOT / "SKILL.md").write_text(skill_text, encoding="utf-8")

    search_script = (RELEASE_SCRIPTS / "search_docs.py").read_text(encoding="utf-8")
    search_script = search_script.replace(
        "ALLOW_EXTERNAL_COMMAND_HINTS = True",
        "ALLOW_EXTERNAL_COMMAND_HINTS = False",
    )
    (RELEASE_SCRIPTS / "search_docs.py").write_text(search_script, encoding="utf-8")

    doc_index = load_json(RELEASE_REFERENCES / "doc_index.json")
    for entry in doc_index:
        entry["path"] = prefix_docs_path(entry["path"])
        entry["related_examples"] = [prefix_docs_path(path) for path in entry.get("related_examples", [])]
    write_json(RELEASE_REFERENCES / "doc_index.json", doc_index)

    snippet_index = load_json(RELEASE_REFERENCES / "snippet_index.json")
    for entry in snippet_index:
        entry["sourceFile"] = prefix_docs_path(entry["sourceFile"])
    write_json(RELEASE_REFERENCES / "snippet_index.json", snippet_index)


def write_release_readme() -> None:
    doc_index = load_json(RELEASE_REFERENCES / "doc_index.json")
    unique_docs = sorted({entry["path"] for entry in doc_index})
    text = "\n".join(
        [
            "# arkts-skill release",
            "",
            "This directory is the distributable ArkTS retrieval skill package.",
            "",
            "It contains:",
            "",
            "- `SKILL.md`: skill instructions for grounded ArkTS retrieval",
            "- `scripts/search_docs.py`: local retrieval entry point",
            "- `references/*.json`: generated retrieval indexes",
            "- `docs/ArkTS-Language-Guide/`: cited source markdown used for follow-up reading",
            "- `docs/ArkTS-API-Reference/`: cited OpenHarmony ArkTS API reference markdown",
            "- `docs/linter/`: linter-derived ArkTS restriction summary and minimal `.ets` examples",
            "",
            "It intentionally does not contain repository-only development assets such as `temp/`, `reference/`, or the source-side index builder.",
            "",
            "## Usage",
            "",
            "```bash",
            "python3 scripts/search_docs.py --query \"how do I validate a pure non-UI ArkTS class example?\"",
            "```",
            "",
            "## Updating this release",
            "",
            "Regenerate this directory from the source repository root with:",
            "",
            "```bash",
            "python3 tools/release_arkts_skill.py",
            "```",
            "",
            f"This release currently includes {len(unique_docs)} indexed source files across `docs/ArkTS-Language-Guide/`, `docs/ArkTS-API-Reference/`, and `docs/linter/`.",
            "",
        ]
    )
    (RELEASE_ROOT / "README.md").write_text(text, encoding="utf-8")


def print_release_summary() -> None:
    doc_index = load_json(RELEASE_REFERENCES / "doc_index.json")
    unique_docs = sorted({entry["path"] for entry in doc_index})
    print(f"release directory: {RELEASE_ROOT.relative_to(REPO_ROOT).as_posix()}")
    print(f"copied markdown files: {len(unique_docs)}")
    print("generated indexes: 4")


def prefix_docs_path(path: str) -> str:
    if path.startswith("docs/"):
        return path
    return f"docs/{path}"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
