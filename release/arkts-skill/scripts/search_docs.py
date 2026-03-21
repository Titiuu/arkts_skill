#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCE_ROOT = SKILL_ROOT / "references"
ALLOW_EXTERNAL_COMMAND_HINTS = False

TOKEN_RE = re.compile(r"[a-z][a-z0-9_-]{1,}")
STOPWORDS = {
    "a", "an", "and", "arkts", "could", "difference", "differences", "do", "docs", "example", "examples",
    "find", "for", "help", "how", "i", "in", "me", "need", "of", "reference", "show", "syntax", "the",
    "them", "to", "validate", "validation", "what", "with",
}

INTENT_HINTS = {
    "authoring": ["implement", "write", "create", "build", "author"],
    "review": ["review", "inspect", "check", "audit"],
    "testing": ["test", "case", "assert"],
    "validation": ["validate", "verify", "compile", "syntax", "typecheck"],
    "run": ["run", "execute"],
    "debugging": ["debug", "fix", "error", "diagnostic", "crash"],
    "migration": ["migrate", "port"],
    "api-usage": ["api", "library", "json", "xml", "buffer", "container"],
}

PRIORITY_BUCKET = {
    "high": 15,
    "medium": 8,
    "low": 0,
}

VERIFICATION_BONUS = {
    "snippet_validated": 14,
    "snippet_present": 8,
    "doc_only": 2,
    "not_for_arkts_cli": -4,
}

DOMAIN_PREFERENCE = {
    "basic-syntax": 12,
    "common-library": 10,
    "concurrency": 3,
    "runtime": 1,
    "toolchain": 2,
    "migration": 1,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    doc_index = load_json(REFERENCE_ROOT / "doc_index.json")
    snippet_index = load_json(REFERENCE_ROOT / "snippet_index.json")
    cli_index = load_json(REFERENCE_ROOT / "cli_index.json")
    topic_aliases = load_json(REFERENCE_ROOT / "topic_aliases.json")

    intent = classify_intent(args.query)
    terms = expand_terms(args.query, topic_aliases)
    canonical_hits = canonical_matches(args.query.lower(), topic_aliases)
    results = rank_docs(args.query, terms, canonical_hits, intent, doc_index, snippet_index, args.limit)
    suggested_next_steps = suggest_next_steps(intent, cli_index)

    payload = {
        "query": args.query,
        "intent": intent,
        "results": results,
        "suggested_next_steps": suggested_next_steps,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def classify_intent(query: str) -> list[str]:
    lowered = query.lower()
    matched = [intent for intent, hints in INTENT_HINTS.items() if any(hint in lowered for hint in hints)]
    if not matched:
        matched = ["authoring", "review"]
    return matched


def expand_terms(query: str, topic_aliases: dict[str, list[str]]) -> set[str]:
    terms = set(tokens_from_text(query))
    lowered = query.lower()
    for canonical, aliases in topic_aliases.items():
        if canonical in lowered or any(alias in lowered for alias in aliases):
            terms.add(canonical)
            terms.update(tokens_from_text(" ".join(aliases)))
    return terms


def rank_docs(
    query: str,
    terms: set[str],
    canonical_hits: set[str],
    intent: list[str],
    doc_index: list[dict[str, Any]],
    snippet_index: list[dict[str, Any]],
    limit: int,
) -> list[dict[str, Any]]:
    snippets_by_file: dict[str, list[dict[str, Any]]] = {}
    for item in snippet_index:
        snippets_by_file.setdefault(item["sourceFile"], []).append(item)

    scored: list[tuple[int, dict[str, Any], list[str]]] = []
    lowered = query.lower()
    for item in doc_index:
        score = 0
        reasons: list[str] = []
        title_text = " ".join(item["section_path"]).lower()
        title_terms = set(tokens_from_text(title_text))
        keyword_terms = set(item.get("keywords", []))
        path_text = f"{item['path']} {' '.join(item['section_path'])}".lower()
        path_terms = set(tokens_from_text(path_text))

        exact_matches = sorted(term for term in terms if term in title_text)
        if exact_matches:
            score += 30 + len(exact_matches) * 3
            reasons.append(f"section heading matches {', '.join(exact_matches[:4])}")

        keyword_matches = sorted(term for term in terms if term in keyword_terms)
        if keyword_matches:
            score += 18 + len(keyword_matches) * 2
            reasons.append(f"keywords match {', '.join(keyword_matches[:4])}")

        path_matches = sorted(term for term in terms if term in path_terms)
        if path_matches:
            score += 22 + len(path_matches) * 2
            reasons.append(f"path matches {', '.join(path_matches[:4])}")

        if any(tag in item.get("domain_tags", []) for tag in ("pure-non-ui", "basic-syntax", "common-library")):
            score += 6

        for name in intent:
            if name in item.get("capabilities", []):
                score += 7
        score += direct_topic_boost(item, canonical_hits)
        if any(name in lowered for name in ("worker", "taskpool", "sendable", "runtime", "bytecode", "es2abc")):
            for tag in item.get("domain_tags", []):
                score += DOMAIN_PREFERENCE.get(tag, 0)
        else:
            for tag in item.get("domain_tags", []):
                if tag in ("basic-syntax", "common-library"):
                    score += DOMAIN_PREFERENCE.get(tag, 0)

        score += PRIORITY_BUCKET.get(item.get("non_ui_relevance", "low"), 0)
        score += VERIFICATION_BONUS.get(item.get("verification_level", "doc_only"), 0)
        score -= max(len(item.get("section_path", [])) - 2, 0)
        if not item.get("summary") and not item.get("content_summary"):
            score -= 6
        if "arkts restrictions" in title_text and "restriction" not in lowered and "error" not in lowered:
            score -= 8
        if any(word in lowered for word in ("difference", "differences", "compare", "comparison", "vs")):
            if "comparison" in title_text or "vs" in path_text:
                score += 24
                reasons.append("comparison-oriented query matches this section")

        file_snippets = snippets_by_file.get(item["path"], [])
        related_cases = find_related_cases(item, file_snippets, terms)
        if related_cases:
            score += min(len(related_cases), 3) * 5
            reasons.append("related validated snippets exist")

        if score <= 0:
            continue

        if not reasons:
            reasons.append("matched by category and capability ranking")

        result = {
            "path": item["path"],
            "section_path": item["section_path"],
            "summary": item["content_summary"],
            "match_reasons": reasons,
            "verification_level": item["verification_level"],
            "related_snippet_case_ids": [case["caseId"] for case in related_cases[:3]],
            "next_command_hint": command_hint(intent, item["verification_level"]),
        }
        scored.append((score, result, reasons))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["path"], pair[1]["section_path"]))
    return [item for _, item, _ in scored[:limit]]


def find_related_cases(
    doc_item: dict[str, Any],
    cases: list[dict[str, Any]],
    terms: set[str],
) -> list[dict[str, Any]]:
    related: list[tuple[int, dict[str, Any]]] = []
    leaf = doc_item["section_path"][-1].lower() if doc_item["section_path"] else ""
    for case in cases:
        score = 0
        joined = " ".join(part.lower() for part in case.get("sectionPath", []))
        if leaf and leaf in joined:
            score += 4
        score += len([term for term in terms if term in case.get("keywords", [])])
        score += case.get("runnable_score", 0)
        if score > 0:
            related.append((score, case))
    related.sort(key=lambda pair: (-pair[0], pair[1]["caseId"]))
    return [case for _, case in related]


def suggest_next_steps(intent: list[str], cli_index: list[dict[str, Any]]) -> list[str]:
    if not ALLOW_EXTERNAL_COMMAND_HINTS:
        return []
    wanted = set(intent)
    hints: list[str] = []
    for item in cli_index:
        if wanted.intersection(item.get("usage_intent", [])):
            hints.append(item["command_template"])
    return hints[:3]


def command_hint(intent: list[str], verification_level: str) -> str | None:
    if not ALLOW_EXTERNAL_COMMAND_HINTS:
        return None
    wanted = set(intent)
    if wanted.intersection({"run", "debugging"}):
        return "cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/main.ets --input-dir /abs/path/src --out-dir /abs/path/out --run"
    if wanted.intersection({"testing", "validation"}) and verification_level in {"snippet_validated", "snippet_present"}:
        return "python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file <markdown-file>"
    if wanted.intersection({"testing", "validation", "api-usage"}):
        return "cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/file.ets --out-dir /abs/path/out"
    if wanted.intersection({"authoring", "review"}):
        return "cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/file.ets --out-dir /abs/path/out"
    return None


def tokens_from_text(text: str) -> list[str]:
    lowered = text.lower().replace("/", " ").replace(".", " ")
    return [token for token in TOKEN_RE.findall(lowered) if token not in STOPWORDS]


def canonical_matches(query: str, topic_aliases: dict[str, list[str]]) -> set[str]:
    matched: set[str] = set()
    for canonical, aliases in topic_aliases.items():
        if canonical in query or any(alias in query for alias in aliases):
            matched.add(canonical)
    return matched


def direct_topic_boost(item: dict[str, Any], canonical_hits: set[str]) -> int:
    if not canonical_hits:
        return 0

    path_text = f"{item['path']} {' '.join(item['section_path'])}".lower()
    score = 0
    for canonical in canonical_hits:
        if canonical in path_text:
            score += 35
        if canonical in item.get("keywords", []):
            score += 10

    if "json" in canonical_hits and "/03-Common-Library/arkts-json.md" in item["path"]:
        score += 60
    if "xml" in canonical_hits and "/03-Common-Library/xml" in item["path"]:
        score += 45
    if "taskpool" in canonical_hits and "taskpool" in path_text:
        score += 60
    if "worker" in canonical_hits and "worker" in path_text:
        score += 60
    if "sendable" in canonical_hits and "sendable" in path_text:
        score += 60
    if "class" in canonical_hits and "/02-Basic-Syntax/classes.md" in item["path"]:
        score += 40
    if "interface" in canonical_hits and "/02-Basic-Syntax/interfaces.md" in item["path"]:
        score += 40
    if "enum" in canonical_hits and "/02-Basic-Syntax/enumerations.md" in item["path"]:
        score += 40
    return score


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    raise SystemExit(main())
