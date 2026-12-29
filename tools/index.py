#!/usr/bin/env python3
"""Generate INDEX.md from the rule files (--write), or check the knowledge base (--check)."""

import re
import sys
from pathlib import Path

INTRO = """\
# Index of rule files

One row per file in `rules/`. Compare each row with the project (`METHOD.md` step 2) and load only the files that apply. `core.md` always applies.

The names under "Look for" are examples, many from JavaScript projects. Search for the same kind of thing in the project's own stack.

Severity is the default for a broken rule in that file: C critical, H high, M medium. This file is generated from the first lines of each rule file by `tools/index.py --write`; edit the rule file, not this table.

| Rule file | Topic | IDs | Severity | Applies when | Look for | Skip when |
|---|---|---|---|---|---|---|
"""
SEVERITY_ORDER = {"-": 0, "C": 1, "H": 2, "M": 3, "L": 4}
TITLE = re.compile(r"# (.*?) \(([A-Z0-9, ]+)\)(?: \[([CHML])\])?")
RULE_LINE = re.compile(r"\s*[-*] ([A-Z][A-Z0-9]*)-(\d+)\b")
FENCE = re.compile(r"\s*(`{3,}|~{3,})")
LINK = re.compile(r"\]\(\s*([^)\s]+)[^)]*\)")


def read_lines(path):
    return path.read_text(encoding="utf-8").split("\n")


def prose_lines(path):
    """Yield (line number, line) for every line outside fenced code blocks."""
    fence = None
    for number, line in enumerate(read_lines(path), 1):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and line.strip() == marker[1]:
                fence = None
        elif marker:
            fence = marker[1]
        else:
            yield number, line


def rule_files(root):
    return sorted((root / "rules").glob("*.md"))


def render(root):
    """Return (INDEX.md text, header problems). The text is None if there are problems."""
    rows, problems = [], []
    for path in rule_files(root):
        name = path.name
        lines = read_lines(path)
        title = TITLE.fullmatch(lines[0])
        if not title or (name != "core.md" and not title[3]):
            problems.append(f"rules/{name}:1: malformed title: {lines[0]!r}")
        header = {}
        for line in lines[1:8]:
            key, separator, value = line.partition(": ")
            if separator:
                header[key] = value.replace("|", "\\|")
        required = ["Applies when", "Skip when"]
        if name != "core.md":
            required.append("Look for")
        missing = [key for key in required if key not in header]
        problems += [f"rules/{name}: missing line: '{key}: '" for key in missing]
        if title and not missing:
            topic, prefixes, severity = title[1], title[2], title[3] or "-"
            row = (
                f"| [`{name}`](rules/{name}) | {topic} | {prefixes} | {severity} "
                f"| {header['Applies when']} | {header.get('Look for', '-')} | {header['Skip when']} |\n"
            )
            rows.append((SEVERITY_ORDER[severity], name, row))
    if problems:
        return None, problems
    return INTRO + "".join(row for _, _, row in sorted(rows)), []


def write(root):
    text, problems = render(root)
    if not problems:
        (root / "INDEX.md").write_bytes(text.encode("utf-8"))
    return problems


def check_index(root, expected):
    path = root / "INDEX.md"
    if not path.is_file():
        return ["INDEX.md: file is missing (run --write)"]
    actual = path.read_bytes()
    if actual == expected.encode("utf-8"):
        return []
    old = actual.split(b"\n")
    new = expected.encode("utf-8").split(b"\n")
    number = next((i for i, (a, b) in enumerate(zip(old, new)) if a != b), min(len(old), len(new)))
    bad = old[number].decode("utf-8", "replace") if number < len(old) else "<end of file>"
    return [f"INDEX.md:{number + 1}: out of date (run --write): {bad!r}"]


def check_rule_ids(root):
    """Return (defined IDs, known prefixes, problems)."""
    defined, prefixes, problems = {}, set(), []
    for path in rule_files(root):
        title = TITLE.fullmatch(read_lines(path)[0])
        named = set(title[2].split(", ")) if title else set()
        prefixes |= named
        for number, line in prose_lines(path):
            rule = RULE_LINE.match(line)
            if not rule:
                continue
            prefix, rule_id = rule[1], f"{rule[1]}-{rule[2]}"
            where = f"rules/{path.name}:{number}"
            prefixes.add(prefix)
            if title and prefix not in named:
                problems.append(f"{where}: prefix {prefix} of {rule_id} is not named in the title")
            if rule_id in defined:
                problems.append(f"{where}: {rule_id} is already defined at {defined[rule_id]}")
            else:
                defined[rule_id] = where
    return defined, prefixes, problems


def check_citations(root, documents, defined, prefixes):
    if not prefixes:
        return []
    cited = re.compile(rf"(?<![A-Za-z0-9-])(?:{'|'.join(sorted(prefixes))})-\d+(?![A-Za-z0-9])")
    return [
        f"{path.relative_to(root)}:{number}: cited rule does not exist: {rule_id}"
        for path in documents
        for number, line in prose_lines(path)
        for rule_id in cited.findall(line)
        if rule_id not in defined
    ]


def check_links(root, documents):
    problems = []
    for path in documents:
        for number, line in prose_lines(path):
            for target in LINK.findall(line):
                if target.startswith(("http:", "https:", "mailto:", "#")):
                    continue
                if not (path.parent / target.partition("#")[0]).exists():
                    problems.append(f"{path.relative_to(root)}:{number}: broken link: {target}")
    return problems


def check(root):
    text, problems = render(root)
    if text is not None:
        problems = check_index(root, text)
    documents = [root / "README.md", root / "SKILL.md", root / "METHOD.md", *rule_files(root)]
    checklists = sorted((root / "checks").glob("*.md"))
    defined, prefixes, id_problems = check_rule_ids(root)
    problems += id_problems
    problems += check_citations(root, documents + checklists, defined, prefixes)
    index = [root / "INDEX.md"] if (root / "INDEX.md").is_file() else []
    return problems + check_links(root, documents + checklists + index)


def main(arguments):
    root = Path(__file__).resolve().parent.parent
    if arguments == ["--write"]:
        problems, done = write(root), "INDEX.md written"
    elif arguments == ["--check"]:
        problems, done = check(root), "OK: index, rule files, rule IDs and links are consistent"
    else:
        print("usage: index.py --write | --check", file=sys.stderr)
        return 2
    print("\n".join(problems or [done]))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
