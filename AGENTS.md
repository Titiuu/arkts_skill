# Repository Guidelines

## Project Structure & Module Organization

This repository combines ArkTS documentation with validation tooling.

- `ArkTS-Language-Guide/`: primary source docs, organized by topic (`02-Basic-Syntax/`, `04-Concurrency/`, etc.).
- `arkts-cli/`: standalone Node.js CLI for checking and running pure non-UI `.ets` files.
- `skills/arkts-skill/`: retrieval skill assets for agent workflows, including `SKILL.md`, search/build scripts, and generated JSON indexes.
- `tools/snippets_cli.py`: snippet validation entry point for language-guide examples.
- `tools/snippets/baselines/`: expected results used by the snippet framework.
- `reference/`: upstream reference material used to complete or compare guide content.
- `temp/`: generated run artifacts such as `temp/snippet-runs/...`; treat as disposable output, not source.

For phase-3 retrieval work, treat `skills/arkts-skill/references/*.json` as generated-but-committed source assets. They are rebuilt from repository content and should stay in sync with guide or snippet-framework changes.

## Build, Test, and Development Commands

- `npm run snippets:test`: validate examples in `ArkTS-Language-Guide/02-Basic-Syntax`.
- `python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md`: validate one markdown file.
- `python3 ./tools/snippets_cli.py repair-bundle --scope 02-Basic-Syntax --failed-run <run-id>`: rebuild a repair bundle for a failed run.
- `cd arkts-cli && npm run check`: verify the CLI starts and argument parsing still works.
- `cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/example.ets --run`: manual end-to-end check for a sample program.
- `python3 ./skills/arkts-skill/scripts/build_index.py`: rebuild retrieval indexes from `ArkTS-Language-Guide/`, snippet-run outputs, and `arkts-cli` docs.
- `python3 ./skills/arkts-skill/scripts/search_docs.py --query "how do I validate a pure non-UI ArkTS class example?"`: run a local retrieval query and inspect ranked references.

## Coding Style & Naming Conventions

Match the style already present in each area.

- JavaScript in `arkts-cli/`: 2-space indentation, `camelCase` for variables/functions, `SCREAMING_SNAKE_CASE` for constants.
- Python in `tools/` and `skills/arkts-skill/scripts/`: prefer 4-space indentation, type hints, and small focused helpers.
- Markdown files: keep headings descriptive, filenames lowercase with hyphens, and fenced code blocks tagged `typescript` when they are testable snippets.
- JSON indexes under `skills/arkts-skill/references/`: keep field names stable and favor small, explicit metadata over opaque blobs.
- Avoid editing vendored runtime content under `arkts-cli/runtime/**` unless the change specifically targets packaged toolchain behavior.

## Testing Guidelines

The main automated coverage is snippet validation, not a separate unit-test suite.

- Put runnable syntax examples in fenced `typescript` blocks so `tools/snippets_cli.py` can discover them.
- Run `npm run snippets:test` before submitting doc or baseline changes.
- Run `python3 ./skills/arkts-skill/scripts/build_index.py` after changing language-guide content, retrieval scripts, or snippet metadata assumptions.
- Smoke-test retrieval changes with at least one `search_docs.py --query ...` command that matches the modified topic area.
- For targeted fixes, include the exact file-level command you used in the PR description.

## Commit & Pull Request Guidelines

Recent commits use short, imperative subjects such as `fix all test cases`, `support multi files`, and `update README`. Follow that pattern: concise, lowercase, action-first summaries.

PRs should include:

- a brief problem/solution summary
- affected paths or scope, for example `ArkTS-Language-Guide/02-Basic-Syntax` or `skills/arkts-skill`
- test evidence (`npm run snippets:test`, single-file validation, `build_index.py`, `search_docs.py`, or manual `arkts-cli` command)
- screenshots only when output formatting or rendered docs materially changed
