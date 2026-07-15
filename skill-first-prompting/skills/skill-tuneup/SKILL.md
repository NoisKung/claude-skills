---
name: skill-tuneup
description: This skill should be used when the user runs /skill-tuneup, says "improve this skill", "tune up my skill", "my skill gave a bad output", "the skill missed an edge case", "add this lesson to the skill", or has just hand-corrected output that a skill produced. Audits a skill against the four rules and folds the lesson back into it so it gets smarter every session.
argument-hint: <path-or-name-of-skill> [what went wrong]
version: 0.1.0
---

# Skill Tune-up: Make a Skill Smarter (Rule 4)

Improve an existing skill by diagnosing where it failed and patching the right layer. The skill and optional failure report arrive in `$ARGUMENTS`.

## Step 1: Locate the Skill

Resolve the skill directory from the argument. If given a name instead of a path, search in order:

1. `.claude/skills/<name>/` in the current project
2. `~/.claude/skills/<name>/`
3. Installed plugin `skills/` directories

If multiple matches exist, ask the user which one to tune.

## Step 2: Read Everything

Read the skill's SKILL.md and every bundled resource it references (`scripts/`, `references/`, `assets/`). Do not audit a skill from its SKILL.md alone — tools-layer problems live in the bundled files.

## Step 3: Diagnose the Failing Layer

If the user reported a failure, map it to a layer before touching anything:

| Symptom | Failing layer | Fix type |
|---------|---------------|----------|
| Skill did not trigger, or fired on the wrong task | Description | Add/adjust quoted trigger phrases |
| Wrong steps, wrong order, missing checks | Playbook | Add the step, stop condition, or worked example |
| Slow, inconsistent, re-generates the same code | Tools | Write the missing script; make the step execute it |
| One skill doing several jobs badly | Composability | Propose splitting into chained skills (Rule 3) |

If no specific failure was reported, audit all four rows.

## Step 4: Run the Validator

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/skillify/scripts/validate_skill.py" <skill-dir>
```

Treat every FAIL as mandatory, every WARN as a candidate fix.

## Step 5: Patch the Skill

Apply the smallest edit that prevents the reported failure from recurring:

- Prefer adding a **worked example** of correct output over adding an abstract rule
- Prefer adding a **script** over adding prose describing deterministic work
- Keep SKILL.md lean — push new detail into `references/` when the body grows past ~2,000 words

Append an entry to the skill's `## Edge Cases & Lessons` section (create the section if missing):

```markdown
- <date>: <what went wrong> → <the rule/example/script that now prevents it>
```

## Step 6: Verify and Report

Re-run the validator until PASS. Then summarize for the user:

- Which layer failed and why
- Exactly what changed (diff-level summary)
- The compounding reminder: the next session starts from this improved version

## Companion Skills

- `/skill-first-prompting:four-rules` — the principles this audit checks against
- `/skill-first-prompting:skillify` — scaffold a brand-new skill instead of tuning one
