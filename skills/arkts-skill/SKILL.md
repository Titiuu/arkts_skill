---
name: arkts-skill
description: Retrieve grounded ArkTS references for pure non-UI ArkTS work and ArkTS API usage. Use this skill whenever the user is writing, reviewing, testing, validating, running, or debugging ArkTS code and the answer should be backed by repository sources such as `ArkTS-Language-Guide/`, `ArkTS-API-Reference/`, `ArkTS_1_1_Rules_For_Agent.md`, and the linter-derived `linter/ArkTS_Syntax_Knowledge_From_Linter.md` instead of model memory. This skill is especially useful for syntax rules, ArkTS-specific restrictions, API/module/member lookup, common-library usage, runnable example lookup, snippet validation context, and figuring out which repository section to trust before suggesting code or fixes.
---

# ArkTS Retrieval Skill

Use this skill to find real ArkTS documentation quickly and return traceable references.

This skill is for retrieval. It does not default to running `arkts-cli` or `tools/snippets_cli.py`. In the source repository, it may suggest those commands as optional follow-ups when validation or execution would help. In copied release packages, do not suggest commands that depend on files outside the package.

When the user needs a quick ArkTS syntax check in the source repository, prefer the local `linter-cli` first. It is intended for fast syntax validation and should be suggested before heavier snippet-framework or execution commands when the user is only asking whether code is syntactically valid.

In the source repository, this skill lives under `skills/arkts-skill/`. The distributable package is generated under `release/arkts-skill/` and rewrites paths so the copied directory stays self-contained.

## What this skill covers

- Pure non-UI ArkTS syntax and language rules from `ArkTS-Language-Guide/02-Basic-Syntax`
- Direct ArkTS 1.1 language constraint rules from `ArkTS_1_1_Rules_For_Agent.md`
- ArkTS-specific syntax constraints and boundary cases summarized from `linter/ArkTS_Syntax_Knowledge_From_Linter.md`
- Common-library usage from `ArkTS-Language-Guide/03-Common-Library`
- OpenHarmony ArkTS API reference material from `ArkTS-API-Reference/`, including imports, parameters, return values, API versions, system capabilities, and error codes
- Concurrency, runtime, toolchain, migration, and related language-guide sections when the query clearly points there
- Snippet-level validation metadata derived from the repository's snippet framework
- Source-repository command hints for checking and running pure non-UI `.ets` programs when those tools are available

## Required behavior

1. Ground the answer in local repository sources, not in vague prior knowledge.
2. Treat `ArkTS-Language-Guide/` as the primary source for normative language explanations, `ArkTS-API-Reference/` as the primary source for API/module/member details, `ArkTS_1_1_Rules_For_Agent.md` as a direct checklist of ArkTS 1.1 language constraints, and `linter/ArkTS_Syntax_Knowledge_From_Linter.md` as implementation-derived evidence for ArkTS-specific restrictions and edge cases.
3. Prefer pure non-UI and validation-backed references when multiple sections could fit.
4. When a result comes from the linter summary, say that clearly instead of presenting it as official spec text. When a result comes from the API reference, do not treat its examples as pure non-UI snippet validation evidence.
5. If the task mentions testing, validation, running, or debugging, add command hints as optional next steps rather than automatically executing them.
6. If the first retrieval pass is weak, broaden to neighboring sections or adjacent categories before answering.
7. If you still cannot find a grounded reference, say that clearly and name the searches you attempted.
8. Return concise, useful citations by default:
   - file path
   - section path
   - source kind
   - short summary
   - why the section matched

## Retrieval workflow

1. Run:

```bash
python3 skills/arkts-skill/scripts/search_docs.py --query "<user request>"
```

2. Read the top results.
3. Open the cited source document if you need exact wording or more context.
4. Answer using the result structure below.

Prefer `grouped_results` when it is present. Treat `results` as the raw flat candidate list kept for compatibility and debugging.

## Result structure

Use this format unless the user wants something else:

```markdown
- Topic: <topic label>
- Reference: <path>
- Section: <section path>
- Source: <official-guide | openharmony-arkts-api | linter-summary>
- Why it matches: <one sentence>
- Guidance: <one or two sentences grounded in the doc>
- Next step: <optional command hint>
```

## When to expand past the top result

Expand further when:

- the top result is from `04-Concurrency`, `05-Runtime`, or `07-Compilation-Toolchain` but the user question is still ambiguous
- the top result is from `ArkTS-API-Reference/` but the user is asking about ArkTS syntax restrictions rather than API signatures or module behavior
- the top result is from `linter/ArkTS_Syntax_Knowledge_From_Linter.md` and you still need an official guide section for broader context
- `grouped_results` mixes only one source kind and the question looks restriction-heavy or diagnostic
- the result has `verification_level = doc_only`
- the user needs runnable or compile-checkable examples
- multiple syntax rules interact, such as classes plus generics, or enums plus control flow

## Validation follow-ups

Only in the source repository, when validation is relevant, suggest one of these commands:

For quick syntax checks, prefer `linter-cli`:

```bash
cd linter-cli && node ./bin/linter-cli.js --input /abs/path/example.ets
```

For pure non-UI execution checks, use `arkts-cli`:

```bash
cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/example.ets --out-dir /abs/path/out --run
```

For language-guide snippet validation, use the snippet framework:

```bash
python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md
```

## Index assets

This skill relies on:

- `references/doc_index.json`
- `references/snippet_index.json`
- `references/cli_index.json`
- `references/topic_aliases.json`

The indexed repository sources are:

- `ArkTS-Language-Guide/**/*.md`
- `ArkTS-API-Reference/**/*.md`
- `ArkTS_1_1_Rules_For_Agent.md`
- `linter/ArkTS_Syntax_Knowledge_From_Linter.md`

If those files are stale after document edits, regenerate them and refresh the distributable package with:

```bash
python3 tools/release_arkts_skill.py
```

That command refreshes the source indexes and regenerates `release/arkts-skill/` as the distributable package.
