#!/usr/bin/env python3
"""Deterministic linter for Claude Code skill directories.

Usage:
    python3 validate_skill.py <skill-dir> [<skill-dir> ...]

Checks each directory's SKILL.md for:
  - valid YAML frontmatter block with name + description
  - description quality (third person, quoted trigger phrases, length)
  - kebab-case name
  - valid invocation flags (user-invocable / disable-model-invocation)
  - body size within progressive-disclosure budget
  - referenced bundled files (scripts/, references/, assets/) actually exist

Exit code 0 when no FAILs, 1 otherwise. No external dependencies.
"""

import re
import sys
from pathlib import Path

MAX_BODY_WORDS = 3000
MIN_DESCRIPTION_CHARS = 60

KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# (?<![\w/-]) keeps mid-path matches out: ${CLAUDE_PLUGIN_ROOT}/skills/x/scripts/y
# is an absolute reference into another skill, not a local bundled file.
BUNDLED_PATH_RE = re.compile(r"(?<![\w/-])((?:scripts|references|assets)/[A-Za-z0-9_\-./{}]+)")
BOOL_FLAGS = ("user-invocable", "disable-model-invocation")


def parse_frontmatter(text):
    """Return (dict, body) or (None, text) when no frontmatter block exists."""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    block = text[3:end]
    body = text[end + 4:]
    fields = {}
    for line in block.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip()] = value.split("#", 1)[0].strip()
    return fields, body


def validate(skill_dir):
    results = []  # list of (level, message)
    ok = lambda m: results.append(("PASS", m))
    warn = lambda m: results.append(("WARN", m))
    fail = lambda m: results.append(("FAIL", m))

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        fail("SKILL.md not found")
        return results
    text = skill_md.read_text(encoding="utf-8")

    fields, body = parse_frontmatter(text)
    if fields is None:
        fail("no YAML frontmatter block (--- ... ---) at top of SKILL.md")
        return results
    ok("frontmatter block present")

    # name
    name = fields.get("name", "")
    if not name:
        fail("frontmatter missing 'name'")
    elif not KEBAB_RE.match(name):
        warn("name '%s' is not kebab-case" % name)
    else:
        ok("name '%s' is kebab-case" % name)

    # description quality (Rule 2, layer 1)
    desc = fields.get("description", "")
    if not desc:
        fail("frontmatter missing 'description' -- the skill can never trigger")
    else:
        desc_warns = 0
        if len(desc) < MIN_DESCRIPTION_CHARS:
            warn("description is only %d chars -- likely too vague to trigger reliably" % len(desc))
            desc_warns += 1
        if '"' not in desc:
            warn("description has no quoted trigger phrases -- add exact phrases users would type")
            desc_warns += 1
        if re.search(r"\byou\b|\byour\b", desc, re.IGNORECASE):
            warn("description uses second person -- rewrite in third person ('This skill should be used when...')")
            desc_warns += 1
        if desc.lower().startswith("use this"):
            warn("description starts with 'Use this' -- rewrite in third person")
            desc_warns += 1
        if desc_warns == 0:
            ok("description has trigger phrases and third-person voice")

    # invocation flags (Control Invocations pattern)
    for flag in BOOL_FLAGS:
        if flag in fields and fields[flag] not in ("true", "false"):
            fail("flag '%s' must be true or false, got '%s'" % (flag, fields[flag]))

    # body budget (progressive disclosure)
    words = len(body.split())
    if words == 0:
        fail("SKILL.md has no body -- the playbook layer is missing")
    elif words > MAX_BODY_WORDS:
        warn("body is %d words (> %d) -- move detail into references/" % (words, MAX_BODY_WORDS))
    else:
        ok("body is %d words (within budget)" % words)

    # referenced bundled files exist (Rule 2, layer 3)
    missing = []
    for ref in set(BUNDLED_PATH_RE.findall(body)):
        if "{{" in ref:  # template placeholder, not a real path
            continue
        candidate = skill_dir / ref.rstrip(".,)")
        if not candidate.exists():
            missing.append(ref)
    if missing:
        for ref in sorted(missing):
            fail("referenced bundled file does not exist: %s" % ref)
    else:
        ok("all referenced bundled files exist")

    return results


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    any_fail = False
    for arg in argv[1:]:
        skill_dir = Path(arg).resolve()
        print("Validating: %s" % skill_dir)
        results = validate(skill_dir)
        for level, message in results:
            print("  [%s] %s" % (level, message))
        fails = sum(1 for level, _ in results if level == "FAIL")
        warns = sum(1 for level, _ in results if level == "WARN")
        verdict = "FAIL" if fails else "PASS"
        print("Result: %s (%d failures, %d warnings)" % (verdict, fails, warns))
        print()
        any_fail = any_fail or fails > 0
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
