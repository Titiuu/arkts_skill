# Snippet Framework

Command-line validation framework for `ArkTS-Language-Guide/02-Basic-Syntax`.

## Commands

Run the full scope:

```bash
npm run snippets:test
```

Run a single markdown file:

```bash
python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md
```

Rebuild the repair bundle for an existing run:

```bash
python3 ./tools/snippets_cli.py repair-bundle --scope 02-Basic-Syntax --failed-run <run-id>
```

## Output Layout

Each run is written to `temp/snippet-runs/02-Basic-Syntax/<run-id>/`.

- `summary.json`: aggregate counts and mismatch summary
- `report.md`: human-readable failure report
- `cases/*.json`: per-snippet structured results
- `repair-bundle/`: failed cases packaged for agent-assisted repair

## Current Heuristics

- extracts ` ```typescript ` blocks from markdown
- tests one fenced block per case by default
- stitches prior blocks in the same section only when the current block is missing required context
- uses inline comments and nearby prose to infer expected compile/run behavior
- adds minimal placeholder declarations for compile-only expression snippets when identifiers are otherwise undefined
