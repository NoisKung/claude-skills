---
name: skillify
description: This skill should be used when the user runs /skillify, asks to "turn this prompt into a skill", "make a skill out of this", "skillify this", "convert this workflow into a skill", or keeps re-typing the same prompt and wants it captured as a reusable skill. Scaffolds a new skill with all three layers (description, playbook, tools) following the four rules.
argument-hint: <what the skill should do, or paste the repeated prompt>
version: 0.1.0
---

# Skillify: Turn a Repetitive Prompt into a Skill

Convert a repeated prompt or workflow (given in `$ARGUMENTS` or from conversation context) into a properly structured skill. Follow the steps in order.

## Step 1: Understand the Task

Extract from the user's input:
- The **deliverable** — what the skill produces when done
- The **procedure** — how the user does it today (steps, order, conventions)
- The **trigger phrases** — the exact words the user types when they want this

If the deliverable is unclear, ask one focused question before proceeding. Do not scaffold a skill whose job cannot be stated in one sentence.

## Step 2: Check Composability (Rule 3)

If the input describes more than one distinct deliverable (e.g., "fetch the data, analyze it, and email the report"), propose splitting into multiple small skills that chain, and confirm the split with the user. Scaffold each piece as its own skill; name the chain in each skill's body.

## Step 3: Choose the Destination

- Project-specific workflow → `.claude/skills/<skill-name>/` in the current project (default)
- Used across all projects → `~/.claude/skills/<skill-name>/`
- Part of a plugin the user maintains → that plugin's `skills/<skill-name>/`

Use a kebab-case name that states the job (`release-notes`, not `helper`).

## Step 4: Scaffold from the Template

Copy the bundled template and fill every placeholder:

```bash
mkdir -p <destination>/<skill-name>
cp "${CLAUDE_PLUGIN_ROOT}/skills/skillify/assets/skill-template/SKILL.md" <destination>/<skill-name>/SKILL.md
```

Fill the three layers (Rule 2):

1. **Description** — third person ("This skill should be used when..."), with 3–5 quoted trigger phrases taken from the user's actual words in Step 1
2. **Playbook** — numbered imperative steps from the procedure in Step 1, including stop conditions and one worked example of good output if available
3. **Tools** — for every step that is deterministic (parse, fetch, transform, compute), write a working script into `<skill-name>/scripts/` and change the step to execute that script instead of describing the work. Move schemas or long conventions into `<skill-name>/references/`.

## Step 5: Set Invocation Flags

Apply the Control Invocations pattern only when warranted:

- Skill is an internal chain step with no standalone use → add `user-invocable: false`
- Skill deploys, publishes, sends, deletes, or spends money → add `disable-model-invocation: true`
- Otherwise add neither flag

## Step 6: Validate

Run the bundled validator on the new skill directory:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/skillify/scripts/validate_skill.py" <destination>/<skill-name>
```

Fix every FAIL and every fixable WARN, then re-run until the result is PASS.

## Step 7: Report

Tell the user:
- The path of the new skill and its trigger phrases
- How to test it (start a new session, then say a trigger phrase or run `/<skill-name>`)
- That the skill improves via the Rule 4 loop: whenever its output needs a manual fix, run `/skill-first-prompting:skill-tuneup <skill-name>` to fold the lesson back in

## Bundled Resources

- **`assets/skill-template/SKILL.md`** — the scaffold template with all three layers and an Edge Cases & Lessons log
- **`scripts/validate_skill.py`** — deterministic skill linter (frontmatter, description quality, referenced files, flags)
