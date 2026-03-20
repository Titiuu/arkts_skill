# Repository Guidelines

## Project Structure & Module Organization

This repository combines ArkTS documentation with validation tooling.

- `ArkTS-Language-Guide/`: primary source docs, organized by topic (`02-Basic-Syntax/`, `04-Concurrency/`, etc.).
- `arkts-cli/`: standalone Node.js CLI for checking and running pure non-UI `.ets` files.
- `tools/snippets_cli.py`: snippet validation entry point for language-guide examples.
- `tools/snippets/baselines/`: expected results used by the snippet framework.
- `reference/`: upstream reference material used to complete or compare guide content.
- `temp/`: generated run artifacts such as `temp/snippet-runs/...`; treat as disposable output, not source.

## Build, Test, and Development Commands

- `npm run snippets:test`: validate examples in `ArkTS-Language-Guide/02-Basic-Syntax`.
- `python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md`: validate one markdown file.
- `python3 ./tools/snippets_cli.py repair-bundle --scope 02-Basic-Syntax --failed-run <run-id>`: rebuild a repair bundle for a failed run.
- `cd arkts-cli && npm run check`: verify the CLI starts and argument parsing still works.
- `cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/example.ets --run`: manual end-to-end check for a sample program.

## Coding Style & Naming Conventions

Match the style already present in each area.

- JavaScript in `arkts-cli/`: 2-space indentation, `camelCase` for variables/functions, `SCREAMING_SNAKE_CASE` for constants.
- Python in `tools/`: prefer 4-space indentation, type hints, and small focused helpers.
- Markdown files: keep headings descriptive, filenames lowercase with hyphens, and fenced code blocks tagged `typescript` when they are testable snippets.
- Avoid editing vendored runtime content under `arkts-cli/runtime/**` unless the change specifically targets packaged toolchain behavior.

## Testing Guidelines

The main automated coverage is snippet validation, not a separate unit-test suite.

- Put runnable syntax examples in fenced `typescript` blocks so `tools/snippets_cli.py` can discover them.
- Run `npm run snippets:test` before submitting doc or baseline changes.
- For targeted fixes, include the exact file-level command you used in the PR description.

## Commit & Pull Request Guidelines

Recent commits use short, imperative subjects such as `fix all test cases`, `support multi files`, and `update README`. Follow that pattern: concise, lowercase, action-first summaries.

PRs should include:

- a brief problem/solution summary
- affected paths or scope, for example `ArkTS-Language-Guide/02-Basic-Syntax`
- test evidence (`npm run snippets:test`, single-file validation, or manual `arkts-cli` command)
- screenshots only when output formatting or rendered docs materially changed
