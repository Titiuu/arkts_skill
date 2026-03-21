---
name: arkts-skill
description: Retrieve grounded ArkTS language-guide references for pure non-UI ArkTS work. Use this skill whenever the user is writing, reviewing, testing, validating, running, or debugging ArkTS code and the answer should be backed by the repository's `ArkTS-Language-Guide/` docs instead of model memory. This skill is especially useful for syntax rules, common-library usage, runnable example lookup, snippet validation context, and figuring out which official section to trust before suggesting code or fixes.
---

# ArkTS Retrieval Skill

Use this skill to find real ArkTS documentation quickly and return traceable references.

This skill is for retrieval. It does not default to running `arkts-cli` or `tools/snippets_cli.py`. In the source repository, it may suggest those commands as optional follow-ups when validation or execution would help. In copied release packages, do not suggest commands that depend on files outside the package.

In the source repository, this skill lives under `skills/arkts-skill/`. The distributable package is generated under `release/arkts-skill/` and rewrites paths so the copied directory stays self-contained.

## What this skill covers

- Pure non-UI ArkTS syntax and language rules from `ArkTS-Language-Guide/02-Basic-Syntax`
- Common-library usage from `ArkTS-Language-Guide/03-Common-Library`
- Concurrency, runtime, toolchain, migration, and related language-guide sections when the query clearly points there
- Snippet-level validation metadata derived from the repository's snippet framework
- Source-repository command hints for checking and running pure non-UI `.ets` programs when those tools are available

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
python3 skills/arkts-skill/scripts/search_docs.py --query "<user request>"
```

2. Read the top results.
3. Open the cited source document if you need exact wording or more context.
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

Only in the source repository, when validation is relevant, suggest one of these commands:

```bash
cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/example.ets --out-dir /abs/path/out --run
```

```bash
python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md
```

## Index assets

This skill relies on:

- `references/doc_index.json`
- `references/snippet_index.json`
- `references/cli_index.json`
- `references/topic_aliases.json`

If those files are stale after document edits, regenerate them and refresh the distributable package with:

```bash
python3 tools/release_arkts_skill.py
```

That command refreshes the source indexes and regenerates `release/arkts-skill/` as the distributable package.
