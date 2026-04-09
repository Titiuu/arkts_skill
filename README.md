# arkts_skill

This repository provides a documentation, validation, and retrieval foundation for ArkTS-focused agent workflows.

ArkTS still has relatively weak LLM support because high-quality pretraining material is limited. This repository improves that situation by grounding agent behavior in repository-local source material, validated examples, and a lightweight retrieval skill instead of relying on model memory alone.

For Chinese readers, see [README_zh.md](./README_zh.md).

## Why This Repository Exists

This repository is not just a document archive. It combines three concerns:

- maintain and extend ArkTS reference content
- validate example behavior against executable tooling
- package the validated knowledge into a retrieval-oriented skill

The goal is to support ArkTS code authoring, code review, testing, and debugging with grounded, traceable references.

## What Is In This Repository

### 1. Knowledge Sources

The retrieval layer is grounded in repository-local source material:

- `ArkTS-Language-Guide/`: maintained ArkTS language-guide content
- `linter/`: ArkTS syntax constraint summaries and minimal `.ets` examples derived from linter behavior
- `reference/`: comparison and research material used while improving the guide

The language guide is the primary normative source. The linter summary is treated as supplemental implementation-derived evidence for ArkTS-specific restrictions and edge cases.

### 2. Validation Tooling

This repository includes [`arkts-cli`](./arkts-cli/), a standalone ArkTS CLI for pure non-UI `.ets` programs, plus snippet tooling under `tools/`.

At the repository level, these tools are used to:

- check whether guide examples match expected ArkTS syntax behavior
- run or compile pure non-UI `.ets` programs when validation is needed
- capture snippet-derived metadata reused by the retrieval skill
- keep documentation aligned with actual tool behavior

This turns the guide from static documentation into checked documentation.

### 3. Retrieval Skill

The repository includes a retrieval implementation under `skills/arkts-skill/`. It packages:

- a retrieval-focused `SKILL.md`
- a lightweight JSON index over `ArkTS-Language-Guide/` and `linter/`
- snippet-derived metadata reused from `tools/snippets_cli.py` outputs
- `arkts-cli` command hints for optional validation or execution follow-ups
- a local `search_docs.py` script that returns both flat results and grouped topic-level results

This retrieval layer is intentionally lightweight and explainable. It does not depend on an external vector store. Instead, it uses repository-local structured indexes so an agent can cite a real section path, explain why it matched, and optionally suggest a validation command.

For direct distribution, the repository also generates a self-contained package under `release/arkts-skill/`. That release directory keeps only the assets needed for retrieval and follow-up reading, without development-only directories such as `temp/` or `reference/`.

## Repository Structure

- `ArkTS-Language-Guide/`: maintained ArkTS language-guide content
- `linter/`: ArkTS syntax constraint summary and minimal reproduction examples
- `arkts-cli/`: standalone validation and execution harness for pure non-UI ArkTS examples
- `skills/arkts-skill/`: retrieval skill assets, generated indexes, and search scripts for agent workflows
- `release/arkts-skill/`: distributable ArkTS retrieval package generated from the source skill assets
- `reference/`: supporting reference material used to complete, compare, and align the guide content
- `tools/`: snippet validation and release packaging utilities

## How the Pieces Fit Together

The core flow is:

1. maintain or extend repository-local ArkTS knowledge sources
2. validate examples and capture snippet metadata
3. build structured indexes under `skills/arkts-skill/references/`
4. use `search_docs.py` to retrieve grounded references
5. generate `release/arkts-skill/` when a self-contained distributable package is needed

Retrieval quality depends on documentation quality and validation quality. The skill is designed as a thin retrieval layer over those two foundations.

## Retrieval Assets

`skills/arkts-skill/` is designed for grounded retrieval in pure non-UI ArkTS workflows such as:

- code authoring
- code review
- test writing and validation
- sample program execution and debugging

The generated files under `skills/arkts-skill/references/` are:

- `doc_index.json`: section-level metadata for the language guide and linter summary
- `snippet_index.json`: snippet validation metadata reused from the latest snippet run
- `cli_index.json`: command hints and constraints from `arkts-cli`
- `topic_aliases.json`: query normalization and topic expansion terms

The current index includes topic-level metadata used by grouped retrieval, such as:

- `topic_key` / `topic_label`
- `rule_tags`
- `section_kind`
- `source_kind`

Rebuild the source indexes after document or snippet-framework changes:

```bash
python3 skills/arkts-skill/scripts/build_index.py
```

Build the distributable release package when you need to refresh `release/arkts-skill/`:

```bash
python3 tools/release_arkts_skill.py
```

That command refreshes the source indexes under `skills/arkts-skill/references/` and regenerates the distributable package under `release/arkts-skill/`.

Run a retrieval query locally:

```bash
python3 skills/arkts-skill/scripts/search_docs.py --query "object literal without context ArkTS"
```

Run the same query against the distributable package:

```bash
python3 release/arkts-skill/scripts/search_docs.py --query "how to diagnose sendable field type errors in ArkTS"
```

Both commands return:

- `results`: flat section-level candidates kept for compatibility
- `grouped_results`: topic-level aggregated results intended to be closer to final answer structure

## Further Reading

- [README_zh.md](./README_zh.md): Chinese repository overview
- [SKILL_DESIGN_GUIDE_zh.md](./SKILL_DESIGN_GUIDE_zh.md): detailed Chinese technical onboarding guide for this skill
- [skills/arkts-skill/SKILL.md](./skills/arkts-skill/SKILL.md): retrieval behavior contract used by the source skill

## Skill Maintenance Requirement

Changes that affect the skill, retrieval behavior, indexes, or supporting documentation should be validated against the ArkTS benchmark before opening a PR:

- benchmark repository: <https://gitcode.com/anxuesm/arkts_benchmark>
- run the benchmark before submitting a PR
- PR changes should not reduce the benchmark result compared with the pre-change baseline

If a change intentionally trades benchmark performance for another repository goal, document that tradeoff and the measured result in the PR description.
