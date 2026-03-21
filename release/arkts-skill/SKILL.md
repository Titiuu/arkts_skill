---
name: arkts-skill
description: Retrieve grounded ArkTS language-guide references for pure non-UI ArkTS work. Use this skill whenever the user is writing, reviewing, testing, validating, running, or debugging ArkTS code and the answer should be backed by the repository's `ArkTS-Language-Guide/` docs instead of model memory. This skill is especially useful for syntax rules, common-library usage, runnable example lookup, snippet validation context, and figuring out which official section to trust before suggesting code or fixes.
---

# ArkTS Retrieval Skill

Use this skill to find real ArkTS documentation quickly and return traceable references.

This skill is for retrieval. It does not default to running external validation or execution tools. In this copied package, do not suggest commands that depend on files outside the package.

In the source repository, this skill lives under `skills/arkts-skill/`. This copied package is self-contained. Open cited markdown files under `docs/ArkTS-Language-Guide/` when you need the original context.

## What this skill covers

- Pure non-UI ArkTS syntax and language rules from `ArkTS-Language-Guide/02-Basic-Syntax`
- Common-library usage from `ArkTS-Language-Guide/03-Common-Library`
- Concurrency, runtime, toolchain, migration, and related language-guide sections when the query clearly points there
- Snippet-level validation metadata derived from the repository's snippet framework
- Grounded references for pure non-UI `.ets` topics inside this copied package, without assuming external validation tools are present

## Required behavior

1. Ground the answer in the local language guide, not in vague prior knowledge.
2. Prefer pure non-UI and validation-backed references when multiple sections could fit.
3. Return concise, useful citations by default:
   - file path
   - section path
   - short summary
   - why the section matched
4. If the task mentions testing, validation, running, or debugging, add command hints as optional next steps rather than automatically executing them.
5. If the first retrieval pass is weak, broaden to neighboring sections or adjacent categories before answering.
6. If you still cannot find a grounded reference, say that clearly and name the searches you attempted.

## Retrieval workflow

1. Run:

```bash
python3 scripts/search_docs.py --query "<user request>"
```

2. Read the top results.
3. Open the cited markdown file under `docs/ArkTS-Language-Guide/` if you need exact wording or more context.
4. Answer using the result structure below.

## Result structure

Use this format unless the user wants something else:

```markdown
- Reference: <path>
- Section: <section path>
- Why it matches: <one sentence>
- Guidance: <one or two sentences grounded in the doc>
- Next step: <optional command hint>
```

## When to expand past the top result

Expand further when:

- the top result is from `04-Concurrency`, `05-Runtime`, or `07-Compilation-Toolchain` but the user question is still ambiguous
- the result has `verification_level = doc_only`
- the user needs runnable or compile-checkable examples
- multiple syntax rules interact, such as classes plus generics, or enums plus control flow

## Validation follow-ups

This copied package does not include `arkts-cli` or `tools/snippets_cli.py`.
Do not suggest those commands from the release package. If the user needs execution or snippet validation, tell them to switch to the source repository.

## Index assets

This skill relies on:

- `references/doc_index.json`
- `references/snippet_index.json`
- `references/cli_index.json`
- `references/topic_aliases.json`

This package is generated from the source repository. Rebuild it there with:

```bash
python3 tools/release_arkts_skill.py
```

