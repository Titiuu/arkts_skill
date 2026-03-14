# arkts_skill

This repository maintains the `ArkTS-Language-Guide` content and serves as the ground truth for `arkts-skill`.

`arkts-skill` uses the content in this repository as its authoritative knowledge base to support core ArkTS developer workflows, especially:

- checking ArkTS code
- writing ArkTS code
- understanding ArkTS language rules and usage patterns
- grounding examples and guidance in maintained language-guide content

## Repository Role

This is not a general-purpose document dump. Its primary purpose is to preserve and maintain the curated ArkTS language-guide content that downstream tooling and skills can rely on.

When `arkts-skill` needs language guidance, examples, or rule references, this repository should be treated as the source of truth.

## Repository Structure

- `ArkTS-Language-Guide/`: authoritative maintained content tracked in the remote repository
- `reference/`: local-only reference material used for comparison or research and intentionally excluded from the remote repository

## Scope

This repository focuses on maintaining the ArkTS language-guide material that can power foundational `arkts-skill` capabilities for ArkTS code inspection and authoring.
