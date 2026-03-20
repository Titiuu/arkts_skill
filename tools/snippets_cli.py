#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCOPE = "02-Basic-Syntax"
SCOPE_CONFIG = {
    "02-Basic-Syntax": {
        "docs_dir": REPO_ROOT / "ArkTS-Language-Guide" / "02-Basic-Syntax",
        "output_dir": REPO_ROOT / "temp" / "snippet-runs" / "02-Basic-Syntax",
        "arkts_cli": REPO_ROOT / "arkts-cli" / "bin" / "arkts-cli.js",
        "baseline_path": REPO_ROOT / "tools" / "snippets" / "baselines" / "02-Basic-Syntax.json",
    }
}


@dataclass
class Snippet:
    snippet_index: int
    relative_path: str
    file_path: str
    code: str
    line_start: int
    line_end: int
    section_path: list[str]
    context_before: str
    context_after: str


def main(argv: list[str]) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "test":
      return run_test(args)
    if args.command == "repair-bundle":
      return run_repair_bundle(args)
    parser.print_help()
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="snippets_cli.py")
    subparsers = parser.add_subparsers(dest="command")

    test_parser = subparsers.add_parser("test")
    test_parser.add_argument("--scope", default=DEFAULT_SCOPE)
    test_parser.add_argument("--file")
    test_parser.add_argument("--case")
    test_parser.add_argument("--run-id")

    repair_parser = subparsers.add_parser("repair-bundle")
    repair_parser.add_argument("--scope", default=DEFAULT_SCOPE)
    repair_parser.add_argument("--failed-run", required=True)
    return parser


def run_test(args: argparse.Namespace) -> int:
    scope = get_scope(args.scope)
    baseline = load_json(scope["baseline_path"], default={})
    run_id = args.run_id or create_run_id()
    run_dir = Path(scope["output_dir"]) / run_id
    ensure_dir(run_dir / "cases")

    snippets = collect_snippets(scope["docs_dir"], args.file)
    cases = build_cases(snippets, baseline)
    if args.case:
        cases = [case for case in cases if case["caseId"] == args.case]

    results = [execute_case(case, scope, run_dir) for case in cases]
    summary = build_summary(args.scope, run_id, run_dir, results)
    write_run_artifacts(run_dir, summary, results)
    generate_repair_bundle(run_dir, summary, results)

    print(f"Run ID: {run_id}")
    print(f"Run Dir: {run_dir}")
    print(f"Total: {summary['totalCases']}")
    print(f"Passed: {summary['passedCases']}")
    print(f"Failed: {summary['failedCases']}")
    return 0


def run_repair_bundle(args: argparse.Namespace) -> int:
    scope = get_scope(args.scope)
    run_dir = Path(scope["output_dir"]) / args.failed_run
    summary_path = run_dir / "summary.json"
    if not summary_path.exists():
        raise SystemExit(f"Run not found: {run_dir}")

    summary = load_json(summary_path)
    results = [load_json(path) for path in sorted((run_dir / "cases").glob("*.json"))]
    repair_dir = generate_repair_bundle(run_dir, summary, results)
    print(f"Repair bundle ready: {repair_dir}")
    return 0


def get_scope(scope_name: str) -> dict[str, Path]:
    if scope_name not in SCOPE_CONFIG:
        raise SystemExit(f"Unsupported scope: {scope_name}")
    return SCOPE_CONFIG[scope_name]


def collect_snippets(docs_dir: Path, file_filter: str | None) -> list[Snippet]:
    snippets: list[Snippet] = []
    for file_path in sorted(docs_dir.rglob("*.md")):
        relative_path = file_path.relative_to(REPO_ROOT).as_posix()
        if file_filter and file_filter not in relative_path and file_filter != file_path.name:
            continue
        snippets.extend(extract_snippets(file_path))
    return snippets


def extract_snippets(file_path: Path) -> list[Snippet]:
    lines = file_path.read_text(encoding="utf-8").splitlines()
    section_stack: list[str] = []
    snippets: list[Snippet] = []
    in_fence = False
    fence_lang = ""
    fence_lines: list[str] = []
    fence_start_line = 0
    snippet_index = 0

    for index, line in enumerate(lines):
        if not in_fence:
            heading = re.match(r"^(#{1,6})\s+(.*)$", line)
            if heading:
                level = len(heading.group(1))
                section_stack = section_stack[: level - 1]
                section_stack.append(heading.group(2).strip())

        fence = re.match(r"^```([A-Za-z0-9_-]*)\s*$", line)
        if not in_fence and fence:
            in_fence = True
            fence_lang = (fence.group(1) or "").lower()
            fence_lines = []
            fence_start_line = index + 1
            continue

        if in_fence and re.match(r"^```\s*$", line):
            if fence_lang == "typescript":
                snippet_index += 1
                snippets.append(
                    Snippet(
                        snippet_index=snippet_index,
                        relative_path=file_path.relative_to(REPO_ROOT).as_posix(),
                        file_path=str(file_path),
                        code="\n".join(fence_lines).rstrip(),
                        line_start=fence_start_line + 1,
                        line_end=index,
                        section_path=list(section_stack),
                        context_before=collect_context(lines, fence_start_line - 2, -1),
                        context_after=collect_context(lines, index + 1, 1),
                    )
                )
            in_fence = False
            fence_lang = ""
            fence_lines = []
            continue

        if in_fence:
            fence_lines.append(line)

    return snippets


def collect_context(lines: list[str], start_index: int, direction: int) -> str:
    collected: list[str] = []
    blank_run = 0
    index = start_index
    while 0 <= index < len(lines):
        line = lines[index]
        if line.startswith("```") or re.match(r"^#{1,6}\s+", line):
            break
        if line.strip() == "":
            blank_run += 1
            if blank_run >= 2:
                break
            index += direction
            continue
        blank_run = 0
        if direction < 0:
            collected.insert(0, line)
        else:
            collected.append(line)
        index += direction
    return "\n".join(collected).strip()


def build_case(snippet: Snippet, baseline: dict[str, Any]) -> dict[str, Any]:
    case_id = build_case_id(snippet)
    executable_code = strip_comment_only_lines(snippet.code)
    stitched_code = executable_code
    analysis = analyze_case(snippet, executable_code, stitched_code)
    expected = infer_expected(snippet, analysis)
    baseline_override = baseline.get(case_id)
    if baseline_override:
        expected.update(baseline_override)
        expected["expectationReasons"] = expected.get("expectationReasons", []) + ["baseline override"]

    return {
        "caseId": case_id,
        "sourceFile": snippet.relative_path,
        "sourceAbsolutePath": snippet.file_path,
        "sectionPath": snippet.section_path,
        "snippetIndex": snippet.snippet_index,
        "lineStart": snippet.line_start,
        "lineEnd": snippet.line_end,
        "code": snippet.code,
        "executableCode": executable_code,
        "stitchedCode": stitched_code,
        "contextSources": [],
        "contextBefore": snippet.context_before,
        "contextAfter": snippet.context_after,
        "classification": analysis["classification"],
        "analysis": analysis,
        "expected": expected,
    }


def build_cases(snippets: list[Snippet], baseline: dict[str, Any]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    snippets_by_file: dict[str, list[Snippet]] = {}
    for snippet in snippets:
        snippets_by_file.setdefault(snippet.file_path, []).append(snippet)
    for file_path in sorted(snippets_by_file):
        file_snippets = snippets_by_file[file_path]
        for index, snippet in enumerate(file_snippets):
            prior_snippets = file_snippets[:index]
            cases.append(build_case_with_history(snippet, baseline, prior_snippets))
    return cases


def build_case_with_history(snippet: Snippet, baseline: dict[str, Any], prior_snippets: list[Snippet]) -> dict[str, Any]:
    case = build_case(snippet, baseline)
    executable_code = case["executableCode"]
    stitched_code, context_sources = resolve_context_blocks(snippet, executable_code, prior_snippets)
    if stitched_code != executable_code:
        case["stitchedCode"] = stitched_code
        case["contextSources"] = context_sources
        case["analysis"] = analyze_case(snippet, executable_code, case["stitchedCode"])
        case["classification"] = case["analysis"]["classification"]
        case["expected"] = infer_expected(snippet, case["analysis"])
        baseline_override = baseline.get(case["caseId"])
        if baseline_override:
            case["expected"].update(baseline_override)
            case["expected"]["expectationReasons"] = case["expected"].get("expectationReasons", []) + ["baseline override"]
    return case


def build_case_id(snippet: Snippet) -> str:
    stem = f"{snippet.relative_path}:{snippet.snippet_index}:{snippet.line_start}"
    digest = hashlib.sha1(stem.encode("utf-8")).hexdigest()[:8]
    file_part = re.sub(r"[^a-z0-9]+", "-", Path(snippet.relative_path).stem.lower()).strip("-")
    return f"{file_part}-s{snippet.snippet_index:03d}-{digest}"


def strip_comment_only_lines(code: str) -> str:
    kept = [line for line in code.splitlines() if not line.strip().startswith("//")]
    return "\n".join(kept).strip()


def resolve_context_blocks(snippet: Snippet, executable_code: str, prior_snippets: list[Snippet]) -> tuple[str, list[str]]:
    if not executable_code:
        return executable_code, []
    missing = extract_missing_identifiers(executable_code)
    if not missing:
        return executable_code, []

    selected: list[Snippet] = []
    known = declared_identifiers_from_code(executable_code)
    candidates = [
        prior for prior in prior_snippets
        if is_related_section(prior.section_path, snippet.section_path)
    ]
    remaining = set(missing)

    selected, remaining, known = select_context_candidates(candidates, selected, remaining, known, executable_code)
    if remaining:
        fallback_candidates = [prior for prior in prior_snippets if prior not in candidates]
        selected, remaining, known = select_context_candidates(fallback_candidates, selected, remaining, known, executable_code)

    if not selected:
        return executable_code, []

    stitched = "\n\n".join([strip_comment_only_lines(prior.code) for prior in selected] + [executable_code]).strip()
    context_sources = [build_case_id(prior) for prior in selected]
    return stitched, context_sources


def select_context_candidates(
    candidates: list[Snippet],
    selected: list[Snippet],
    remaining: set[str],
    known: set[str],
    executable_code: str,
) -> tuple[list[Snippet], set[str], set[str]]:
    while remaining:
        progress = False
        for prior in reversed(candidates):
            if prior in selected:
                continue
            prior_code = strip_comment_only_lines(prior.code)
            if not prior_code:
                continue
            prior_declares = declared_identifiers_from_code(prior_code)
            if not prior_declares:
                continue
            if remaining.intersection(prior_declares):
                selected.insert(0, prior)
                known.update(prior_declares)
                combined_code = "\n\n".join([strip_comment_only_lines(item.code) for item in selected] + [executable_code])
                remaining = set(extract_missing_identifiers(combined_code, known))
                progress = True
        if not progress:
            break
    return selected, remaining, known


def has_complete_top_level(code: str) -> bool:
    if "console.info" in code or re.search(r"\bthrow\s+new\s+Error", code):
        return True
    if re.search(r"\bclass\s+\w+", code) or re.search(r"\binterface\s+\w+", code):
        return True
    if re.search(r"\bfunction\s+\w+\s*\(", code):
        return True
    if re.search(r"\blet\s+\w+\s*:\s*[\w<>\[\]\| ]+\s*=\s*new\s+\w+", code):
        return True
    return False


def needs_context_support(code: str) -> bool:
    return len(extract_missing_identifiers(code)) > 0


def is_related_section(prior_section: list[str], current_section: list[str]) -> bool:
    limit = min(len(prior_section), len(current_section))
    if limit == 0:
        return False
    return prior_section[:limit] == current_section[:limit] or prior_section == current_section[:len(prior_section)]


def declared_identifiers_from_code(code: str) -> set[str]:
    sanitized = sanitize_code_for_identifier_scan(code)
    declared = set(re.findall(r"\b(?:let|const|class|interface|function|enum|type)\s+([A-Za-z_]\w*)", sanitized))
    declared.update(re.findall(r"\bconst\s+enum\s+([A-Za-z_]\w*)", code))
    declared.update(extract_enum_member_names(sanitized))
    declared.update(re.findall(r"^\s*(?:(?:public|private|protected|readonly|static|abstract)\s+)*([A-Za-z_]\w*)\s*:\s*[^=;]+[;=]", sanitized, re.M))
    declared.update(re.findall(r"^\s*(?:(?:public|private|protected|readonly|static|abstract)\s+)*([A-Za-z_]\w*)\s*\([^)]*\)\s*(?::|\{)", sanitized, re.M))
    declared.update(extract_parameter_names(sanitized))
    return declared


def extract_enum_member_names(code: str) -> set[str]:
    members: set[str] = set()
    for match in re.finditer(r"\b(?:const\s+)?enum\s+[A-Za-z_]\w*\s*\{(.*?)\}", code, re.S):
        body = match.group(1)
        for line in body.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            stripped = stripped.split("//", 1)[0].strip()
            if not stripped:
                continue
            member_match = re.match(r"([A-Za-z_]\w*)\b", stripped)
            if member_match:
                members.add(member_match.group(1))
    return members


def extract_parameter_names(code: str) -> set[str]:
    names: set[str] = set()
    patterns = [
        r"\bfunction\s+\w+\s*\(([^()]*)\)",
        r"\bconstructor\s*\(([^()]*)\)",
        r"^\s*(?:(?:public|private|protected|readonly|static|abstract)\s+)*\w+\s*\(([^()]*)\)\s*(?::|\{)",
        r"\(([^()]*)\)\s*(?::\s*[^=]+)?=>",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, code, re.M):
            content = match.group(1).strip()
            if not content:
                continue
            for piece in content.split(","):
                candidate = piece.strip()
                if not candidate:
                    continue
                param_match = re.match(r"(?:(?:public|private|protected|readonly)\s+)?([A-Za-z_]\w*)", candidate)
                if param_match:
                    names.add(param_match.group(1))
    return names


def analyze_case(snippet: Snippet, executable_code: str, stitched_code: str) -> dict[str, Any]:
    lower_before = snippet.context_before.lower()
    has_only_comments = not executable_code.strip()
    has_console = "console.info" in executable_code
    has_runtime = has_console or re.search(r"\bnew\s+[A-Z][A-Za-z0-9_]*\s*\(", executable_code) is not None
    negative = re.search(
        r"avoid|not supported|do not|does not support|compile-time error|should be avoided|anti-pattern",
        lower_before,
    ) is not None
    needs_stitching = executable_code != stitched_code

    classification = "compile-only"
    if has_only_comments:
        classification = "syntax-only"
    elif has_console and not negative:
        classification = "runnable"
    elif negative and not has_console:
        classification = "syntax-only"

    return {
        "hasOnlyComments": has_only_comments,
        "hasConsole": has_console,
        "hasTopLevelRuntime": has_runtime,
        "isNegativeExample": negative,
        "usedContextStitching": needs_stitching,
        "unresolvedIdentifiers": extract_missing_identifiers(stitched_code),
        "classification": classification,
    }


def infer_expected(snippet: Snippet, analysis: dict[str, Any]) -> dict[str, Any]:
    full_context = f"{snippet.context_before}\n{snippet.context_after}"
    lower_before = snippet.context_before.lower()
    inline_outputs, console_count = extract_inline_outputs(snippet.code)
    stdout_exact = None
    stdout_contains: list[str] = []
    diagnostic_contains: list[str] = []
    reasons: list[str] = []
    compile_expectation = "pass"
    run_expectation = "pass" if analysis["classification"] == "runnable" else "skip"
    example_kind = "negative" if analysis["isNegativeExample"] else "positive"

    if analysis["hasOnlyComments"]:
        run_expectation = "skip"
        reasons.append("comment-only snippet")

    if inline_outputs and analysis["classification"] == "runnable" and len(inline_outputs) == console_count:
        stdout_exact = "\n".join(inline_outputs)
        reasons.append("inline comments provide output hints")
    elif inline_outputs and analysis["classification"] == "runnable":
        stdout_contains.extend(inline_outputs)
        reasons.append("partial inline output hints")

    if re.search(r"compile-time error|not assignable|not supported", lower_before) and "instead of" not in lower_before:
        compile_expectation = "fail"
        run_expectation = "skip"
        example_kind = "negative"
        reasons.append("context expects compile failure")
        if "not assignable" in lower_before:
            diagnostic_contains.append("not assignable")
        if "not supported" in lower_before:
            diagnostic_contains.append("not supported")

    printed = re.search(r'prints?\s+["\'`](.+?)["\'`]', full_context, re.IGNORECASE)
    if printed:
        stdout_contains.append(printed.group(1))
        if not stdout_exact and analysis["classification"] == "runnable":
            stdout_exact = printed.group(1)

    if analysis["usedContextStitching"]:
        reasons.append("used inline context stitching")
    if analysis["classification"] == "runnable" and analysis["unresolvedIdentifiers"]:
        run_expectation = "skip"
        reasons.append("downgraded from runnable because dependencies remain unresolved")

    return {
        "syntax": "pass",
        "compile": compile_expectation,
        "run": run_expectation,
        "stdoutExact": stdout_exact,
        "stdoutContains": unique(stdout_contains),
        "diagnosticContains": unique(diagnostic_contains),
        "exampleKind": example_kind,
        "expectationReasons": reasons,
    }


def extract_inline_outputs(code: str) -> list[str]:
    outputs: list[str] = []
    console_count = 0
    for line in code.splitlines():
        if "console.info" in line:
            console_count += 1
        match = re.search(r"console\.info\(.*\)\s*;\s*//\s*(.+?)\s*$", line)
        if match:
            comment = match.group(1).strip()
            if is_precise_output_comment(comment):
                outputs.append(comment)
    return outputs, console_count


def is_precise_output_comment(comment: str) -> bool:
    if comment in {"true", "false", "null", "undefined", "''"}:
        return True
    if re.fullmatch(r"-?\d+(\.\d+)?(\.\.\.)?", comment):
        return True
    if comment.startswith("[") or comment.startswith("{"):
        return True
    if "," in comment or "->" in comment:
        return False
    return False


def execute_case(case: dict[str, Any], scope: dict[str, Path], run_dir: Path) -> dict[str, Any]:
    work_dir = run_dir / ".work" / case["caseId"]
    ensure_dir(work_dir)
    source_path = work_dir / "snippet.ets"
    out_dir = work_dir / "out"

    execution = {
        "command": None,
        "exitCode": None,
        "stdout": "",
        "stderr": "",
        "status": "skipped",
    }

    if case["analysis"]["hasOnlyComments"]:
        actual = {
            "syntax": "skipped",
            "compile": "skipped",
            "run": "skipped",
            "diagnostics": [],
            "stdout": "",
            "stderr": "",
            "runtimeOutput": "",
        }
        mismatch: list[str] = []
        return finalize_case(case, execution, actual, mismatch)

    prepared_code = prepare_code_for_execution(case)
    source_path.write_text(f"{prepared_code}\n", encoding="utf-8")
    execution_mode = get_execution_mode(case)
    command = ["node", str(scope["arkts_cli"]), "--input", str(source_path), "--out-dir", str(out_dir)]
    if execution_mode == "runnable":
        command.append("--run")
    execution["command"] = " ".join(command)
    execution["executionMode"] = execution_mode

    completed = subprocess.run(
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    execution["exitCode"] = completed.returncode
    execution["stdout"] = completed.stdout
    execution["stderr"] = completed.stderr
    execution["status"] = "completed"

    actual = parse_actual(execution_mode, execution)
    mismatch = evaluate_mismatch(case["expected"], actual, case["analysis"])
    return finalize_case(case, execution, actual, mismatch)


def get_execution_mode(case: dict[str, Any]) -> str:
    if case["classification"] != "runnable":
        return case["classification"]
    if case["analysis"]["unresolvedIdentifiers"]:
        return "runnable_downgraded_to_compile-only"
    return "runnable"


def prepare_code_for_execution(case: dict[str, Any]) -> str:
    code = case["stitchedCode"]
    if case["classification"] != "compile-only":
        return code
    stubbed = prepend_missing_declarations(code)
    return stubbed


def prepend_missing_declarations(code: str) -> str:
    stubs: list[str] = []
    for name in extract_missing_identifiers(code):
        inferred = infer_identifier_type(name, code)
        if inferred:
            stubs.append(f"let {name}: {inferred} = {DEFAULT_VALUES[inferred]};")

    if not stubs:
        return code
    return "\n".join(stubs + ["", code]).strip()


def extract_missing_identifiers(code: str, known_declarations: set[str] | None = None) -> list[str]:
    sanitized = sanitize_code_for_identifier_scan(code)
    declared = declared_identifiers_from_code(sanitized)
    if known_declarations:
        declared.update(known_declarations)
    candidates: list[str] = []
    for match in re.finditer(r"\b([A-Za-z_]\w*)\b", sanitized):
        name = match.group(1)
        start = match.start(1)
        if name in declared or name in RESERVED_WORDS:
            continue
        if start > 0 and sanitized[start - 1] == ".":
            continue
        candidates.append(name)
    return unique(candidates)


def sanitize_code_for_identifier_scan(code: str) -> str:
    sanitized = re.sub(r"//.*", "", code)
    sanitized = re.sub(r"/\*.*?\*/", "", sanitized, flags=re.S)
    sanitized = re.sub(r"'(?:\\.|[^'\\])*'", "''", sanitized)
    sanitized = re.sub(r'"(?:\\.|[^"\\])*"', '""', sanitized)
    sanitized = re.sub(r"`(?:\\.|[^`\\])*`", "``", sanitized)
    return sanitized


def infer_identifier_type(name: str, code: str) -> str | None:
    escaped = re.escape(name)
    if re.search(rf"{escaped}\s*(?:>=|<=|>|<)\s*\d", code) or re.search(rf"\d\s*(?:>=|<=|>|<)\s*{escaped}", code):
        return "number"
    if re.search(rf"{escaped}\s*(?:\+|-|\*|/|%)", code) or re.search(rf"(?:\+|-|\*|/|%)\s*{escaped}", code):
        return "number"
    if re.search(rf"(?:&&|\|\|)\s*{escaped}\b", code) or re.search(rf"\b{escaped}\s*(?:&&|\|\|)", code):
        return "boolean"
    if re.search(rf"!\s*{escaped}\b", code):
        return "boolean"
    if re.search(rf"{escaped}\s*===\s*(?:true|false)", code) or re.search(rf"{escaped}\s*!==\s*(?:true|false)", code):
        return "boolean"
    return None


def parse_actual(execution_mode: str, execution: dict[str, Any]) -> dict[str, Any]:
    combined = f"{execution['stdout']}\n{execution['stderr']}"
    lines = [strip_ansi(line).strip() for line in combined.splitlines() if strip_ansi(line).strip()]
    diagnostics = [
        line
        for line in lines
        if line.startswith("ArkTS:ERROR")
        or "not assignable" in line.lower()
        or "not supported" in line.lower()
        or "classcastexception" in line.lower()
    ]
    runtime_output = ""
    if execution_mode == "runnable" and execution["exitCode"] == 0:
        marker = "Run Result:\n"
        start = execution["stdout"].find(marker)
        if start >= 0:
            runtime_output = execution["stdout"][start + len(marker) :].strip()

    return {
        "syntax": "pass" if execution["exitCode"] == 0 else "fail",
        "compile": "pass" if execution["exitCode"] == 0 else "fail",
        "run": "pass" if execution_mode == "runnable" and execution["exitCode"] == 0 else ("fail" if execution_mode == "runnable" else "skip"),
        "diagnostics": diagnostics,
        "stdout": execution["stdout"],
        "stderr": execution["stderr"],
        "runtimeOutput": runtime_output,
    }


def evaluate_mismatch(expected: dict[str, Any], actual: dict[str, Any], analysis: dict[str, Any]) -> list[str]:
    mismatch: list[str] = []
    if expected["compile"] != "skip" and expected["compile"] != actual["compile"]:
        mismatch.append(f"expected compile {expected['compile']} but got {actual['compile']}")
    if expected["run"] != "skip" and expected["run"] != actual["run"]:
        mismatch.append(f"expected run {expected['run']} but got {actual['run']}")

    if expected.get("stdoutExact"):
        actual_lines = normalize_runtime_output(actual["runtimeOutput"]).splitlines()
        expected_lines = normalize_runtime_output(expected["stdoutExact"]).splitlines()
        if len(actual_lines) != len(expected_lines):
            mismatch.append(
                f'expected exact stdout "{expected["stdoutExact"]}" but got "{actual["runtimeOutput"]}"'
            )
        else:
            for expected_line, actual_line in zip(expected_lines, actual_lines):
                if lines_equivalent(expected_line, actual_line):
                    continue
                if expected_line.endswith("..."):
                    if not actual_line.startswith(expected_line[:-3]):
                        mismatch.append(
                            f'expected exact stdout "{expected["stdoutExact"]}" but got "{actual["runtimeOutput"]}"'
                        )
                        break
                elif expected_line != actual_line:
                    mismatch.append(
                        f'expected exact stdout "{expected["stdoutExact"]}" but got "{actual["runtimeOutput"]}"'
                    )
                    break

    for hint in expected.get("stdoutContains", []):
        normalized_output_lines = normalize_runtime_output(actual["runtimeOutput"]).splitlines()
        if not any(lines_equivalent(hint, line) or hint in line for line in normalized_output_lines):
            mismatch.append(f'expected stdout to contain "{hint}"')

    diagnostic_text = "\n".join(actual.get("diagnostics", []))
    for hint in expected.get("diagnosticContains", []):
        if hint.lower() not in diagnostic_text.lower():
            mismatch.append(f'expected diagnostics to contain "{hint}"')

    if analysis["usedContextStitching"] and actual["compile"] == "fail":
        mismatch.append("snippet may require stronger context stitching")

    return unique(mismatch)


def normalize_runtime_output(text: str) -> str:
    return text.replace("''", "").strip()


def lines_equivalent(expected_line: str, actual_line: str) -> bool:
    expected = expected_line.strip()
    actual = actual_line.strip()
    if expected == actual:
        return True
    if expected == "''" and actual == "":
        return True
    expected_items = parse_collection_like_output(expected)
    actual_items = parse_collection_like_output(actual)
    if expected_items is not None and actual_items is not None:
        return expected_items == actual_items
    return False


def parse_collection_like_output(text: str) -> list[str] | None:
    candidate = text.strip()
    if candidate.startswith("[") and candidate.endswith("]"):
        candidate = candidate[1:-1]
    if "," not in candidate:
        return None
    return [item.strip() for item in candidate.split(",")]


def finalize_case(
    case: dict[str, Any],
    execution: dict[str, Any],
    actual: dict[str, Any],
    mismatch: list[str],
) -> dict[str, Any]:
    result = dict(case)
    result["execution"] = execution
    result["actual"] = actual
    result["mismatch"] = mismatch
    result["repairHints"] = build_repair_hints(result)
    result["failureCategory"] = classify_failure(result)
    result["status"] = "failed" if mismatch else "passed"
    return result


def classify_failure(result: dict[str, Any]) -> str | None:
    if not result["mismatch"]:
        return None
    if result["analysis"]["usedContextStitching"] and result["actual"]["compile"] == "fail":
        return "context_resolution"
    if result["analysis"]["unresolvedIdentifiers"] and result["actual"]["compile"] == "fail":
        return "context_resolution"
    if any("stdout" in item for item in result["mismatch"]):
        return "stdout_normalization"
    if any("diagnostics" in item for item in result["mismatch"]):
        return "expectation_inference"
    if result["expected"]["compile"] == "pass" and result["actual"]["compile"] == "fail":
        return "likely_doc_issue"
    return "arkts_cli_behavior"


def build_repair_hints(result: dict[str, Any]) -> list[str]:
    hints: list[str] = []
    if any("context stitching" in item for item in result["mismatch"]):
        hints.append("Inspect adjacent examples and decide whether this block needs explicit setup code or a baseline override.")
    if result["actual"]["compile"] == "fail":
        hints.append("Review the ArkTS diagnostic and update the markdown snippet to match current arkts-cli behavior.")
    if result["expected"].get("stdoutExact") and result["actual"]["runtimeOutput"]:
        hints.append("Compare inline output comments with actual runtime output before changing the snippet.")
    if not hints:
        hints.append("No action required.")
    return hints


def build_summary(scope: str, run_id: str, run_dir: Path, results: list[dict[str, Any]]) -> dict[str, Any]:
    failed = [result for result in results if result["status"] == "failed"]
    mismatch_counts: dict[str, int] = {}
    for result in failed:
        for item in result["mismatch"]:
            mismatch_counts[item] = mismatch_counts.get(item, 0) + 1
    return {
        "scope": scope,
        "runId": run_id,
        "runDir": str(run_dir),
        "totalCases": len(results),
        "passedCases": len(results) - len(failed),
        "failedCases": len(failed),
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "mismatchCounts": mismatch_counts,
    }


def write_run_artifacts(run_dir: Path, summary: dict[str, Any], results: list[dict[str, Any]]) -> None:
    for result in results:
        write_json(run_dir / "cases" / f"{result['caseId']}.json", result)
    write_json(run_dir / "summary.json", summary)
    (run_dir / "report.md").write_text(build_report(summary, results), encoding="utf-8")


def build_report(summary: dict[str, Any], results: list[dict[str, Any]]) -> str:
    lines = [
        "# Snippet Test Report",
        "",
        f"- Scope: {summary['scope']}",
        f"- Run ID: {summary['runId']}",
        f"- Total cases: {summary['totalCases']}",
        f"- Passed: {summary['passedCases']}",
        f"- Failed: {summary['failedCases']}",
        "",
    ]
    failed = [result for result in results if result["status"] == "failed"]
    if not failed:
        lines.append("All cases passed.")
        return "\n".join(lines) + "\n"

    lines.extend(["## Failed Cases", ""])
    for result in failed:
        lines.append(f"### {result['caseId']}")
        lines.append(f"- Source: {result['sourceFile']}:{result['lineStart']}")
        lines.append(f"- Section: {' > '.join(result['sectionPath'])}")
        lines.append(f"- Classification: {result['classification']}")
        lines.append(f"- Mismatch: {'; '.join(result['mismatch'])}")
        lines.append("")
    return "\n".join(lines) + "\n"


def generate_repair_bundle(run_dir: Path, summary: dict[str, Any], results: list[dict[str, Any]]) -> Path:
    repair_dir = run_dir / "repair-bundle"
    if repair_dir.exists():
        shutil.rmtree(repair_dir)
    ensure_dir(repair_dir)

    failed = [result for result in results if result["status"] == "failed"]
    write_json(repair_dir / "index.json", {"runId": summary["runId"], "failedCases": [case["caseId"] for case in failed]})
    readme_lines = [
        "# Repair Bundle",
        "",
        f"- Scope: {summary['scope']}",
        f"- Run ID: {summary['runId']}",
        f"- Failed cases: {len(failed)}",
        "",
        "Use each JSON file as structured input for an agent-assisted repair step.",
        "",
    ]
    for result in failed:
        readme_lines.append(f"- {result['caseId']}: {result['sourceFile']}:{result['lineStart']}")
        write_json(
            repair_dir / f"{result['caseId']}.json",
            {
                "caseId": result["caseId"],
                "sourceFile": result["sourceFile"],
                "sectionPath": result["sectionPath"],
                "lineStart": result["lineStart"],
                "lineEnd": result["lineEnd"],
                "code": result["code"],
                "contextBefore": result["contextBefore"],
                "contextAfter": result["contextAfter"],
                "expected": result["expected"],
                "actual": result["actual"],
                "mismatch": result["mismatch"],
                "execution": result["execution"],
                "repairHints": result["repairHints"],
                "suggestedTarget": "baseline-or-snippet" if result["analysis"]["usedContextStitching"] else "markdown-snippet",
            },
        )
    (repair_dir / "README.md").write_text("\n".join(readme_lines) + "\n", encoding="utf-8")
    return repair_dir


def create_run_id() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def load_json(path: Path, default: Any | None = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def strip_ansi(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", text)


def unique(items: list[str]) -> list[str]:
    return list(dict.fromkeys(item for item in items if item))


RESERVED_WORDS = {
    "let", "const", "class", "interface", "function", "return", "if", "else", "true", "false",
    "null", "undefined", "number", "string", "boolean", "console", "info", "new", "extends",
    "implements", "void", "typeof", "instanceof", "this", "super", "constructor", "abstract",
    "public", "private", "protected", "readonly", "static", "enum",
    "Number", "Promise", "Set", "Map", "Error", "Object", "Array", "Math", "Date", "String",
}


DEFAULT_VALUES = {
    "number": "0",
    "boolean": "false",
}


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
