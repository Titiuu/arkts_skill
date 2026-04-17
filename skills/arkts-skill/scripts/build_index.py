#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = Path(__file__).resolve().parents[1]
GUIDE_ROOT = REPO_ROOT / "ArkTS-Language-Guide"
API_REFERENCE_ROOT = REPO_ROOT / "ArkTS-API-Reference"
LINTER_ROOT = REPO_ROOT / "linter"
LINTER_SUMMARY = LINTER_ROOT / "ArkTS_Syntax_Knowledge_From_Linter.md"
LINTER_EXAMPLES_ROOT = LINTER_ROOT / "examples"
REFERENCE_ROOT = SKILL_ROOT / "references"
ARKTS_CLI_README = REPO_ROOT / "arkts-cli" / "README.md"
SNIPPET_RUNS_ROOT = REPO_ROOT / "temp" / "snippet-runs" / "02-Basic-Syntax"

TOKEN_RE = re.compile(r"[a-z][a-z0-9_-]{1,}")
CODE_TOKEN_RE = re.compile(r"`([^`]+)`")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "code", "do", "for", "from", "how",
    "if", "in", "into", "is", "it", "its", "of", "on", "or", "that", "the", "their", "this",
    "to", "use", "using", "when", "with", "you", "your", "guide", "arkts", "language",
}

CATEGORY_CONFIG = {
    "01-Getting-Started-with-ArkTS": {
        "domain_tags": ["getting-started"],
        "non_ui_relevance": "medium",
        "capabilities": ["authoring", "review"],
    },
    "02-Basic-Syntax": {
        "domain_tags": ["basic-syntax"],
        "non_ui_relevance": "high",
        "capabilities": ["authoring", "review", "testing", "validation", "debugging"],
    },
    "03-Common-Library": {
        "domain_tags": ["common-library"],
        "non_ui_relevance": "high",
        "capabilities": ["authoring", "review", "testing", "validation", "debugging", "api-usage"],
    },
    "04-Concurrency": {
        "domain_tags": ["concurrency"],
        "non_ui_relevance": "medium",
        "capabilities": ["authoring", "review", "debugging"],
    },
    "05-Runtime": {
        "domain_tags": ["runtime"],
        "non_ui_relevance": "medium",
        "capabilities": ["debugging", "review"],
    },
    "06-Cross-Language-Interaction": {
        "domain_tags": ["cross-language-interaction"],
        "non_ui_relevance": "low",
        "capabilities": ["review"],
    },
    "07-Compilation-Toolchain": {
        "domain_tags": ["toolchain"],
        "non_ui_relevance": "medium",
        "capabilities": ["validation", "debugging"],
    },
    "08-Coding-Guide-and-Practices": {
        "domain_tags": ["coding-guide"],
        "non_ui_relevance": "medium",
        "capabilities": ["authoring", "review"],
    },
    "09-Migration-Guide": {
        "domain_tags": ["migration"],
        "non_ui_relevance": "medium",
        "capabilities": ["migration", "review"],
    },
}

TOPIC_ALIASES = {
    "enum": ["enumeration", "enumerations", "const enum", "enum value", "enum member"],
    "class": ["classes", "constructor", "inheritance", "property", "properties", "method", "methods"],
    "interface": ["interfaces", "structural typing"],
    "generic": ["generics", "type parameter", "generic constraint"],
    "type-casting": ["cast", "type cast", "as keyword", "assertion", "narrowing"],
    "function": ["functions", "rest parameter", "arrow function", "callback"],
    "collection": ["array", "set", "map", "collection types", "container"],
    "string": ["strings", "template string"],
    "error-handling": ["throw", "try catch", "error", "exception"],
    "json": ["json parse", "json stringify"],
    "xml": ["xml parsing", "xml generation", "xml conversion"],
    "buffer": ["arraybuffer", "fastbuffer", "uint8array"],
    "collections": ["@arkts.collections", "array", "map", "set", "typedarray", "bitvector"],
    "taskpool": ["task pool", "taskgroup", "task group"],
    "worker": ["workers", "mainthread", "main thread", "postmessage"],
    "api-reference": ["@kit.arkts", "@ohos", "导入模块", "参数", "返回值", "错误码", "系统能力"],
    "sendable": ["@sendable", "sendable object", "sendable class"],
    "runtime": ["dynamic import", "lazy import", "module side effects", "native module"],
    "toolchain": ["es2abc", "abc", "bytecode", "obfuscation", "arkoptions"],
    "migration": ["typescript to arkts", "swift to arkts", "java to arkts"],
    "validation": ["snippet", "compile", "syntax check", "run result", "verify"],
    "debugging": ["debug", "diagnostic", "diagnostics", "error message"],
    "linter": ["lint", "rule", "rules", "constraint", "constraints", "限制", "约束", "规则"],
    "var": ["let instead of var", "arkts-no-var", "禁止 var", "不能用 var", "var 声明"],
    "destructuring": [
        "destructuring declaration",
        "destructuring",
        "arkts-no-destruct-decls",
        "解构",
        "解构声明",
        "解构赋值",
    ],
    "object-literal": [
        "object literal",
        "arkts-no-untyped-obj-literals",
        "arkts-no-obj-literals-as-types",
        "对象字面量",
        "无上下文对象字面量",
    ],
    "sendable-rule": [
        "sendable constraint",
        "sendable rule",
        "共享约束",
        "并发约束",
        "sendable 字段",
    ],
    "typeof": ["type query", "typeof expression", "forbid_type_query", "type query fail", "typeof"],
    "delete": ["forbid_delete", "delete operator", "delete 表达式", "delete 操作符"],
    "in-operator": ["forbid_in", "in operator", "in 表达式"],
}

INTENT_HINTS = {
    "authoring": ["implement", "write", "create", "build", "author"],
    "review": ["review", "inspect", "check", "audit"],
    "testing": ["test", "assert", "case"],
    "validation": ["validate", "verify", "compile", "syntax"],
    "run": ["run", "execute"],
    "debugging": ["debug", "fix", "error", "diagnostic", "crash"],
    "migration": ["migrate", "port"],
    "api-usage": ["api", "library", "json", "xml", "container"],
}

RULE_TOPIC_MAP = {
    "arkts-no-var": ("var", "Use let Instead of var"),
    "arkts-no-destruct-decls": ("destructuring-variable-decls", "Destructuring Variable Declarations"),
    "arkts-no-destruct-assignment": ("destructuring-assignment", "Destructuring Assignment"),
    "arkts-no-destruct-params": ("destructuring-params", "Destructuring Parameters"),
    "arkts-no-untyped-obj-literals": ("object-literal", "Untyped Object Literals"),
    "arkts-no-obj-literals-as-types": ("object-literal-types", "Object Literals as Types"),
    "arkts-no-type-query": ("typeof-type-query", "typeof in Type Positions"),
    "arkts-no-delete": ("delete-operator", "delete Operator"),
    "arkts-no-in": ("in-operator", "in Operator"),
    "arkts-no-nested-funcs": ("nested-functions", "Nested Functions"),
    "arkts-no-standalone-this": ("standalone-this", "Standalone this"),
}


def main() -> int:
    REFERENCE_ROOT.mkdir(parents=True, exist_ok=True)

    snippet_index = build_snippet_index()
    doc_index = build_doc_index(snippet_index)
    doc_index.extend(build_linter_index())
    doc_index.extend(build_api_reference_index())
    cli_index = build_cli_index()

    write_json(REFERENCE_ROOT / "snippet_index.json", snippet_index)
    write_json(REFERENCE_ROOT / "doc_index.json", doc_index)
    write_json(REFERENCE_ROOT / "cli_index.json", cli_index)
    write_json(REFERENCE_ROOT / "topic_aliases.json", TOPIC_ALIASES)
    return 0


def build_snippet_index() -> list[dict[str, Any]]:
    runs = find_snippet_runs()
    if not runs:
        return []

    latest_by_case: dict[str, tuple[float, Path, dict[str, Any]]] = {}
    for run_dir in runs:
        for path in sorted((run_dir / "cases").glob("*.json")):
            payload = load_json(path)
            stamp = path.stat().st_mtime
            prior = latest_by_case.get(payload["caseId"])
            if prior is None or stamp > prior[0]:
                latest_by_case[payload["caseId"]] = (stamp, run_dir, payload)

    records: list[dict[str, Any]] = []
    for _, run_dir, payload in sorted(latest_by_case.values(), key=lambda item: item[2]["caseId"]):
        source_file = payload["sourceFile"]
        classification = payload.get("classification", "compile-only")
        symbols = extract_code_symbols(payload.get("code", ""))
        keywords = unique(
            tokens_from_text(" ".join(payload.get("sectionPath", [])))
            + tokens_from_text(payload.get("contextBefore", ""))
            + tokens_from_text(payload.get("contextAfter", ""))
            + [item.lower() for item in symbols]
        )
        records.append(
            {
                "caseId": payload["caseId"],
                "sourceFile": source_file,
                "sectionPath": payload.get("sectionPath", []),
                "lineStart": payload.get("lineStart"),
                "lineEnd": payload.get("lineEnd"),
                "classification": classification,
                "expected": payload.get("expected", {}),
                "analysis": payload.get("analysis", {}),
                "repairHints": payload.get("repairHints", []),
                "failureCategory": payload.get("failureCategory"),
                "non_ui_relevance": "high",
                "runnable_score": runnable_score(classification, payload.get("expected", {})),
                "symbols": symbols,
                "keywords": keywords,
                "runId": run_dir.name,
            }
        )
    return records


def find_snippet_runs() -> list[Path]:
    if not SNIPPET_RUNS_ROOT.exists():
        return []
    return sorted(path for path in SNIPPET_RUNS_ROOT.iterdir() if (path / "cases").is_dir())


def build_doc_index(snippet_index: list[dict[str, Any]]) -> list[dict[str, Any]]:
    snippets_by_file: dict[str, list[dict[str, Any]]] = {}
    for item in snippet_index:
        snippets_by_file.setdefault(item["sourceFile"], []).append(item)

    records: list[dict[str, Any]] = []
    for path in sorted(GUIDE_ROOT.rglob("*.md")):
        relative_path = path.relative_to(REPO_ROOT).as_posix()
        category = path.relative_to(GUIDE_ROOT).parts[0]
        config = CATEGORY_CONFIG.get(category, {"domain_tags": [], "non_ui_relevance": "medium", "capabilities": []})
        file_snippets = snippets_by_file.get(relative_path, [])
        sections = extract_sections(path)
        has_typescript_snippet = "```typescript" in path.read_text(encoding="utf-8").lower()
        file_verification_level = infer_file_verification_level(relative_path, file_snippets, has_typescript_snippet)
        for index, section in enumerate(sections):
            section_keywords = build_section_keywords(section)
            section_capabilities = infer_capabilities(section, config["capabilities"])
            section_tags = unique(config["domain_tags"] + infer_domain_tags(relative_path, section, section_keywords))
            records.append(
                {
                    "id": f"{relative_path}#section-{index}",
                    "path": relative_path,
                    "title": path.stem,
                    "section_path": section["section_path"],
                    "heading_level": section["heading_level"],
                    "content_summary": summarize_section(section["body"]),
                    "keywords": section_keywords,
                    "capabilities": section_capabilities,
                    "domain_tags": section_tags,
                    "non_ui_relevance": infer_non_ui_relevance(relative_path, section, config["non_ui_relevance"]),
                    "verification_level": infer_section_verification_level(section, file_verification_level, file_snippets),
                    "has_typescript_snippet": section["has_typescript_snippet"],
                    "source_kind": "language-guide",
                    "source_label": "official-guide",
                    "evidence_strength": "primary",
                    "related_examples": [],
                    "rule_tags": extract_rule_tags(relative_path, section, section_keywords),
                    "section_kind": infer_section_kind(relative_path, section),
                    "topic_key": infer_topic_key(relative_path, section, section_keywords),
                    "topic_label": infer_topic_label(relative_path, section, section_keywords),
                }
            )
    return records


def build_linter_index() -> list[dict[str, Any]]:
    if not LINTER_SUMMARY.exists():
        return []

    relative_path = LINTER_SUMMARY.relative_to(REPO_ROOT).as_posix()
    sections = extract_sections(LINTER_SUMMARY)
    records: list[dict[str, Any]] = []
    for index, section in enumerate(sections):
        keywords = build_section_keywords(section)
        domain_tags = unique(
            ["basic-syntax", "pure-non-ui", "linter", "restrictions"]
            + infer_domain_tags(relative_path, section, keywords)
        )
        records.append(
            {
                "id": f"{relative_path}#section-{index}",
                "path": relative_path,
                "title": LINTER_SUMMARY.stem,
                "section_path": section["section_path"],
                "heading_level": section["heading_level"],
                "content_summary": summarize_section(section["body"]),
                "keywords": keywords,
                "capabilities": sorted(
                    set(infer_capabilities(section, ["authoring", "review", "validation", "debugging"]))
                    | {"testing"}
                ),
                "domain_tags": domain_tags,
                "non_ui_relevance": "high",
                "verification_level": "doc_only",
                "has_typescript_snippet": section["has_typescript_snippet"],
                "source_kind": "linter",
                "source_label": "linter-summary",
                "evidence_strength": "supplemental",
                "related_examples": extract_linter_examples(section["body"]),
                "rule_tags": extract_rule_tags(relative_path, section, keywords),
                "section_kind": infer_section_kind(relative_path, section),
                "topic_key": infer_topic_key(relative_path, section, keywords),
                "topic_label": infer_topic_label(relative_path, section, keywords),
            }
        )
    return records


def build_api_reference_index() -> list[dict[str, Any]]:
    if not API_REFERENCE_ROOT.exists():
        return []

    records: list[dict[str, Any]] = []
    for path in sorted(API_REFERENCE_ROOT.rglob("*.md")):
        relative_path = path.relative_to(REPO_ROOT).as_posix()
        sections = extract_sections(path)
        has_typescript_snippet = "```ts" in path.read_text(encoding="utf-8").lower()
        for index, section in enumerate(sections):
            keywords = unique(build_section_keywords(section) + extract_api_identifiers(section["body"]))[:100]
            domain_tags = unique(
                ["api-reference", "api-usage", "common-library"]
                + infer_domain_tags(relative_path, section, keywords)
                + infer_api_domain_tags(relative_path, section, keywords)
            )
            records.append(
                {
                    "id": f"{relative_path}#section-{index}",
                    "path": relative_path,
                    "title": path.stem,
                    "section_path": section["section_path"],
                    "heading_level": section["heading_level"],
                    "content_summary": summarize_section(section["body"]),
                    "keywords": keywords,
                    "capabilities": sorted(
                        set(infer_capabilities(section, ["authoring", "review", "api-usage", "debugging"]))
                    ),
                    "domain_tags": domain_tags,
                    "non_ui_relevance": infer_api_non_ui_relevance(relative_path, section),
                    "verification_level": "not_for_arkts_cli",
                    "has_typescript_snippet": has_typescript_snippet or section["has_typescript_snippet"],
                    "source_kind": "api-reference",
                    "source_label": "openharmony-arkts-api",
                    "evidence_strength": "primary",
                    "related_examples": [],
                    "rule_tags": extract_rule_tags(relative_path, section, keywords),
                    "section_kind": infer_section_kind(relative_path, section),
                    "topic_key": infer_topic_key(relative_path, section, keywords),
                    "topic_label": infer_topic_label(relative_path, section, keywords),
                }
            )
    return records


def extract_sections(path: Path) -> list[dict[str, Any]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    sections: list[dict[str, Any]] = []
    stack: list[str] = []
    current: dict[str, Any] | None = None

    for line in lines:
        heading = HEADING_RE.match(line)
        if heading:
            if current is not None:
                sections.append(finalize_section(current))
            level = len(heading.group(1))
            text = heading.group(2).strip()
            stack = stack[: level - 1]
            stack.append(text)
            current = {
                "section_path": list(stack),
                "heading_level": level,
                "lines": [],
            }
            continue
        if current is None:
            current = {"section_path": [path.stem], "heading_level": 1, "lines": []}
        current["lines"].append(line)

    if current is not None:
        sections.append(finalize_section(current))
    return sections


def finalize_section(section: dict[str, Any]) -> dict[str, Any]:
    body = "\n".join(section["lines"]).strip()
    return {
        "section_path": section["section_path"],
        "heading_level": section["heading_level"],
        "body": body,
        "has_typescript_snippet": "```typescript" in body.lower(),
    }


def summarize_section(body: str) -> str:
    for paragraph in split_paragraphs(body):
        cleaned = strip_markdown_noise(paragraph)
        if cleaned and cleaned not in {"规则定义：", "允许边界：", "补充说明：", "示例：", "证据："}:
            return limit_words(cleaned, 36)
    return ""


def split_paragraphs(body: str) -> list[str]:
    return [chunk.strip() for chunk in re.split(r"\n\s*\n", body) if chunk.strip()]


def strip_markdown_noise(text: str) -> str:
    lines = [line for line in text.splitlines() if not line.strip().startswith("```")]
    joined = " ".join(line.strip() for line in lines if line.strip())
    joined = re.sub(r"<!--.*?-->", "", joined)
    joined = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", joined)
    joined = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", joined)
    joined = re.sub(r"`([^`]+)`", r"\1", joined)
    return re.sub(r"\s+", " ", joined).strip()


def build_section_keywords(section: dict[str, Any]) -> list[str]:
    tokens = tokens_from_text(" ".join(section["section_path"]))
    cleaned_body = re.sub(r"<!--.*?-->", " ", section["body"], flags=re.S)
    tokens.extend(tokens_from_text(cleaned_body))
    for item in CODE_TOKEN_RE.findall(cleaned_body):
        tokens.extend(tokens_from_text(item))
    return unique([token for token in tokens if token not in STOPWORDS])[:40]


def infer_capabilities(section: dict[str, Any], defaults: list[str]) -> list[str]:
    text = " ".join(section["section_path"]) + " " + section["body"].lower()
    capabilities = set(defaults)
    for capability, hints in INTENT_HINTS.items():
        if any(hint in text for hint in hints):
            capabilities.add(capability)
    if "console.info" in text or "output" in text:
        capabilities.update({"testing", "validation", "debugging"})
    return sorted(capabilities)


def infer_domain_tags(relative_path: str, section: dict[str, Any], keywords: list[str]) -> list[str]:
    tags: list[str] = []
    if relative_path.startswith("ArkTS-API-Reference/"):
        tags.append("api-reference")
        tags.append("api-usage")
        tags.append("common-library")
    if "basic-syntax" in relative_path.lower():
        tags.append("pure-non-ui")
    if relative_path.startswith("linter/"):
        tags.append("pure-non-ui")
        tags.append("linter")
        tags.append("basic-syntax")
    if "common-library" in relative_path.lower():
        tags.append("pure-non-ui")
        tags.append("api-usage")
    if any(word in keywords for word in ("taskpool", "worker", "sendable")):
        tags.append("concurrency")
    if any(word in keywords for word in ("json", "xml", "buffer")):
        tags.append("data-processing")
    if any(word in keywords for word in ("bytecode", "es2abc", "obfuscation")):
        tags.append("toolchain")
    if any(word in keywords for word in ("run", "console", "compile", "diagnostic")):
        tags.append("validation")
    if any(word in keywords for word in ("migration", "typescript", "swift", "java")):
        tags.append("migration")
    return tags


def infer_api_domain_tags(relative_path: str, section: dict[str, Any], keywords: list[str]) -> list[str]:
    text = f"{relative_path} {' '.join(section['section_path'])} {section['body']}".lower()
    tags: list[str] = []
    if any(word in text for word in ("collections", "array", "map", "set", "typedarray", "bitvector")):
        tags.append("collections")
    if any(word in text for word in ("json", "xml", "buffer", "uri", "url", "stream")):
        tags.append("data-processing")
    if any(word in text for word in ("worker", "taskpool", "sendable", "locks", "ason")):
        tags.append("concurrency")
    if "errorcode" in text or "错误码" in text:
        tags.append("error-codes")
    if "@kit.arkts" in text or "@ohos" in text or "导入模块" in text:
        tags.append("module-import")
    return tags


def infer_non_ui_relevance(relative_path: str, section: dict[str, Any], default_level: str) -> str:
    text = (relative_path + " " + section["body"]).lower()
    if "@kit." in text or "ui main thread" in text or "ability" in text:
        return "low"
    if "taskpool" in text or "worker" in text or "json" in text or "xml" in text:
        return "medium" if default_level == "high" else default_level
    return default_level


def infer_api_non_ui_relevance(relative_path: str, section: dict[str, Any]) -> str:
    text = f"{relative_path} {section['body']}".lower()
    if "ui" in text or "ability" in text or "stage模型" in text:
        return "low"
    if any(word in text for word in ("worker", "taskpool", "json", "xml", "buffer", "collections")):
        return "medium"
    return "medium"


def infer_file_verification_level(relative_path: str, file_snippets: list[dict[str, Any]], has_typescript_snippet: bool) -> str:
    if file_snippets:
        return "snippet_validated"
    if has_typescript_snippet and "/02-Basic-Syntax/" in relative_path:
        return "snippet_present"
    if any(part in relative_path for part in ("/04-Concurrency/", "/05-Runtime/", "/06-Cross-Language-Interaction/")):
        return "not_for_arkts_cli"
    return "doc_only"


def infer_section_verification_level(
    section: dict[str, Any],
    file_verification_level: str,
    file_snippets: list[dict[str, Any]],
) -> str:
    if not file_snippets:
        if section["has_typescript_snippet"] and file_verification_level == "doc_only":
            return "snippet_present"
        return file_verification_level
    if not section["section_path"]:
        return file_verification_level
    leaf = section["section_path"][-1].lower()
    for snippet in file_snippets:
        joined = " ".join(part.lower() for part in snippet.get("sectionPath", []))
        if leaf and leaf in joined:
            return "snippet_validated"
    if section["has_typescript_snippet"]:
        return "snippet_present"
    return file_verification_level


def build_cli_index() -> list[dict[str, Any]]:
    readme = ARKTS_CLI_README.read_text(encoding="utf-8")
    entries = [
        {
            "capability": "check-single-file",
            "constraints": [
                "input only supports pure non-UI .ets",
                "single entry file",
            ],
            "command_template": "cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/file.ets --out-dir /abs/path/out",
            "usage_intent": ["validation", "authoring", "review"],
        },
        {
            "capability": "check-run-project",
            "constraints": [
                "input only supports pure non-UI .ets",
                "entry must live under --input-dir in multi-file mode",
            ],
            "command_template": "cd arkts-cli && node ./bin/arkts-cli.js --input /abs/path/main.ets --input-dir /abs/path/src --out-dir /abs/path/out --run",
            "usage_intent": ["run", "validation", "debugging"],
        },
        {
            "capability": "snippet-validation",
            "constraints": [
                "currently focused on 02-Basic-Syntax",
                "expects markdown fenced code blocks tagged as typescript",
            ],
            "command_template": "python3 ./tools/snippets_cli.py test --scope 02-Basic-Syntax --file advanced-operators.md",
            "usage_intent": ["testing", "validation", "debugging"],
        },
    ]
    if "--run" not in readme:
        return []
    return entries


def runnable_score(classification: str, expected: dict[str, Any]) -> int:
    if classification == "runnable" and expected.get("run") == "pass":
        return 3
    if classification == "compile-only":
        return 2
    if classification == "syntax-only":
        return 1
    return 0


def extract_code_symbols(code: str) -> list[str]:
    pattern = re.compile(r"\b(?:class|interface|enum|function|let|const|type)\s+([A-Za-z_]\w*)")
    return unique(match.group(1) for match in pattern.finditer(code))


def extract_api_identifiers(text: str) -> list[str]:
    identifiers = re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)?\b", text)
    terms: list[str] = []
    for identifier in identifiers:
        lowered = identifier.lower()
        if len(lowered) < 3 or lowered in STOPWORDS:
            continue
        terms.append(lowered)
        if "." in lowered:
            terms.extend(part for part in lowered.split(".") if len(part) >= 3)
    return unique(terms)


def tokens_from_text(text: str) -> list[str]:
    lowered = re.sub(r"<!--.*?-->", " ", text, flags=re.S).lower().replace("/", " ").replace(".", " ")
    return [token for token in TOKEN_RE.findall(lowered) if token not in STOPWORDS]


def extract_linter_examples(body: str) -> list[str]:
    matches = re.findall(r"`(examples/[^`]+\.ets)`", body)
    existing = []
    for match in matches:
        full_path = LINTER_ROOT / match
        if full_path.exists():
            existing.append((LINTER_ROOT / match).relative_to(REPO_ROOT).as_posix())
    return unique(existing)


def extract_rule_tags(relative_path: str, section: dict[str, Any], keywords: list[str]) -> list[str]:
    text = " ".join(section["section_path"]) + "\n" + section["body"]
    found = re.findall(r"\barkts-[a-z0-9-]+\b", text.lower())
    rules = unique(found)
    if rules:
        return rules

    keyword_set = set(keywords)
    inferred: list[str] = []
    if relative_path.startswith("linter/"):
        if {"var", "let"}.issubset(keyword_set):
            inferred.append("arkts-no-var")
        if "destructuring" in keyword_set:
            inferred.append("arkts-no-destruct-decls")
        if "typeof" in keyword_set and "type" in keyword_set:
            inferred.append("arkts-no-type-query")
        if "object" in keyword_set and "literal" in keyword_set:
            inferred.append("arkts-no-untyped-obj-literals")
        if "delete" in keyword_set:
            inferred.append("arkts-no-delete")
    return unique(inferred)


def infer_section_kind(relative_path: str, section: dict[str, Any]) -> str:
    joined = " ".join(section["section_path"]).lower()
    if relative_path.startswith("ArkTS-API-Reference/"):
        if "errorcode" in relative_path.lower() or "错误码" in joined:
            return "api-error-code"
        if any(name in joined for name in ("constructor", "属性", "方法", "常量", "函数")):
            return "api-member"
        return "api-reference"
    if relative_path.startswith("linter/"):
        if "附录" in joined or "appendix" in joined or "索引" in joined or "速查" in joined:
            return "linter-appendix"
        return "linter-rule"
    if "/09-Migration-Guide/" in relative_path:
        return "migration-recipe"
    if "restriction" in joined or "restrictions" in joined:
        return "guide-rule"
    return "guide-concept"


def infer_topic_key(relative_path: str, section: dict[str, Any], keywords: list[str]) -> str:
    rule_tags = extract_rule_tags(relative_path, section, keywords)
    for rule_tag in rule_tags:
        topic_info = RULE_TOPIC_MAP.get(rule_tag)
        if topic_info is not None:
            return topic_info[0]

    path_text = f"{relative_path} {' '.join(section['section_path'])}".lower()
    keyword_set = set(keywords)
    if relative_path.startswith("ArkTS-API-Reference/"):
        return infer_api_topic_key(relative_path, section, keyword_set)
    if "sendable" in keyword_set and "field" in keyword_set:
        return "sendable-class-fields"
    if "sendable" in keyword_set and "class" in keyword_set:
        return "sendable-class"
    if "object" in keyword_set and "literal" in keyword_set:
        return "object-literal"
    if "typeof" in keyword_set:
        return "typeof-type-query"
    if "destructuring" in keyword_set:
        return "destructuring-variable-decls"
    if "var" in keyword_set and "let" in keyword_set:
        return "var"
    if "delete" in keyword_set:
        return "delete-operator"
    if "sendable" in path_text:
        return "sendable"

    return slugify_topic(section["section_path"][-1] if section["section_path"] else Path(relative_path).stem)


def infer_topic_label(relative_path: str, section: dict[str, Any], keywords: list[str]) -> str:
    rule_tags = extract_rule_tags(relative_path, section, keywords)
    for rule_tag in rule_tags:
        topic_info = RULE_TOPIC_MAP.get(rule_tag)
        if topic_info is not None:
            return topic_info[1]

    topic_key = infer_topic_key(relative_path, section, keywords)
    if relative_path.startswith("ArkTS-API-Reference/"):
        return section["section_path"][-1] if section["section_path"] else topic_key
    if topic_key == "sendable-class-fields":
        return "Sendable Class Fields"
    if topic_key == "sendable-class":
        return "Sendable Classes"
    if topic_key == "sendable":
        return "Sendable"
    return section["section_path"][-1] if section["section_path"] else topic_key


def infer_api_topic_key(relative_path: str, section: dict[str, Any], keyword_set: set[str]) -> str:
    path_text = f"{relative_path} {' '.join(section['section_path'])}".lower()
    for topic in (
        "json",
        "xml",
        "worker",
        "taskpool",
        "collections",
        "buffer",
        "util",
        "process",
        "uri",
        "url",
        "stream",
        "decimal",
        "locks",
        "ason",
        "errorcode",
    ):
        if topic in path_text or topic in keyword_set:
            return topic
    return slugify_topic(Path(relative_path).stem)


def slugify_topic(text: str) -> str:
    lowered = text.lower()
    lowered = re.sub(r"`([^`]+)`", r"\1", lowered)
    lowered = re.sub(r"[^a-z0-9]+", "-", lowered)
    lowered = re.sub(r"-{2,}", "-", lowered).strip("-")
    return lowered or "general"


def limit_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


def unique(items: Any) -> list[Any]:
    ordered: list[Any] = []
    seen: set[Any] = set()
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        ordered.append(item)
    return ordered


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
