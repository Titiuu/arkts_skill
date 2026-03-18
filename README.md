# arkts_skill

This repository builds the documentation and validation foundation needed to make ArkTS more usable for LLM-assisted development.

ArkTS currently has relatively weak LLM support because high-quality pretraining material is limited. A practical way to improve this is to ground generation in curated official language documentation and make that material easy to validate, retrieve, and apply.

For Chinese readers, see [README_zh.md](./README_zh.md).

## Why This Repository Exists

This repository is not just a document archive. Its purpose is to:

- complete and maintain high-quality ArkTS language-guide content
- validate language examples against an executable toolchain
- prepare the content for efficient retrieval and recall in agent workflows

The end goal is to support ArkTS code authoring, code review, testing, and execution with documentation-grounded assistance instead of relying on weak prior model knowledge.

## Three-Phase Roadmap

### 1. Complete the official language guide

The current official ArkTS documentation is missing part of the basic syntax coverage. To close that gap, this repository extends `ArkTS-Language-Guide/02-Basic-Syntax` using reference material from:

- `reference/content/files/en-us/web/javascript/guide`
- `reference/Typescript-language-guide`

The target level of organization and completeness is aligned against:

- `reference/SwiftLanguageGuide`

This phase is about making the language guide itself sufficiently complete to serve as a reliable source for syntax understanding and downstream retrieval.

### 2. Validate and repair examples with `arkts-cli`

This repository includes [`arkts-cli`](./arkts-cli/), a standalone ArkTS CLI for pure non-UI `.ets` programs.

At the repository level, its role is to act as the validation harness for language-guide examples, especially under `ArkTS-Language-Guide/02-Basic-Syntax`. It is used to:

- check whether examples match expected ArkTS syntax behavior
- generate runnable `.abc` output where relevant
- execute examples when runtime validation is needed
- drive fixes and alignment when guide examples diverge from actual tool behavior

This turns the guide from static documentation into checked documentation.

### 3. Enable efficient retrieval and recall for agents

Once the guide content is complete and validated, the next step is to design retrieval and recall strategies that let an agent quickly locate the right syntax reference during ArkTS workflows.

The target capability is to help agents efficiently find the correct language rules and examples for:

- ArkTS code development
- code review
- test authoring and validation
- running and debugging sample programs

This phase is intentionally described as a roadmap goal. The repository is preparing the knowledge base and validation assets first, before locking specific retrieval implementations.

## Repository Structure

- `ArkTS-Language-Guide/`: maintained ArkTS language-guide content, including the completed basic syntax section
- `arkts-cli/`: standalone validation and execution harness for pure non-UI ArkTS examples
- `reference/`: supporting reference material used to complete, compare, and align the guide content

## How the Pieces Fit Together

The repository is meant to evolve in a strict order:

1. complete missing syntax documentation
2. verify the examples against real tool behavior with `arkts-cli`
3. use the validated guide as a high-quality retrieval base for ArkTS-focused agents

That sequence matters. Retrieval quality depends on documentation quality, and documentation quality depends on executable validation.
