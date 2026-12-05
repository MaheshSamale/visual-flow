#!/usr/bin/env python3
"""Read-only scan for common credential leaks and risky dynamic command execution."""

import argparse
import ast
import re
import sys
from pathlib import Path

TEXT_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".json", ".md", ".yml", ".yaml", ".sh", ".html", ".toml"}
SKIP_PARTS = {".git", "node_modules", "__pycache__", "dist"}
AWS_KEY = re.compile(r"\bAKIA[0-9A-Z]{16}\b")
GITHUB_TOKEN = re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")
GITHUB_PAT = re.compile(r"\bgithub" + r"_pat_[A-Za-z0-9_]{30,}\b")
ANTHROPIC_KEY = re.compile(r"\bsk" + r"-ant-[A-Za-z0-9_-]{20,}\b")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
SECRET_PATTERNS = (AWS_KEY, GITHUB_TOKEN, GITHUB_PAT, ANTHROPIC_KEY, PRIVATE_KEY)


def python_risks(path, text):
    risks = []
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        return [(exc.lineno or 1, "Python syntax could not be inspected")]
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        function = node.func
        if isinstance(function, ast.Attribute) and function.attr == "system" and isinstance(function.value, ast.Name) and function.value.id == "os":
            risks.append((node.lineno, "os.system executes a shell command"))
        elif isinstance(function, ast.Name) and function.id in {"eval", "exec"}:
            risks.append((node.lineno, f"dynamic {function.id} execution"))
        elif isinstance(function, ast.Attribute) and function.attr in {"run", "Popen", "call", "check_call", "check_output"}:
            if any(keyword.arg == "shell" and isinstance(keyword.value, ast.Constant) and keyword.value.value is True for keyword in node.keywords):
                risks.append((node.lineno, "subprocess call enables shell=True"))
    return risks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="repository root to inspect")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error("root must be an existing directory")

    findings = []
    scanned = 0
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES or any(part in SKIP_PARTS for part in path.relative_to(root).parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        rel = path.relative_to(root)
        for number, line in enumerate(text.splitlines(), 1):
            if any(pattern.search(line) for pattern in SECRET_PATTERNS):
                findings.append((rel, number, "credential-like value detected"))
        if path.suffix.lower() == ".py":
            findings.extend((rel, number, note) for number, note in python_risks(path, text))

    if findings:
        print(f"Security audit found {len(findings)} potential issue(s) in {scanned} text files:")
        for path, line, note in findings:
            print(f"- {path}:{line}: {note}")
        return 1
    print(f"Security audit passed: scanned {scanned} text files; no configured credential patterns or Python shell/dynamic-execution risks found.")
    print("This static scan is limited; it does not prove every command or dependency is safe.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
