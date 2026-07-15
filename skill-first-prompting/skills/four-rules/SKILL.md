---
name: four-rules
description: This skill should be used when the user asks "how should I prompt Claude Code", "should I make this a skill", "how do I write a good skill", "why does my skill keep failing", mentions repeating the same prompt over and over, or is designing/reviewing a skill and needs the guiding principles. Provides the four rules of effective Claude Code prompting from Anthropic engineers.
version: 0.1.0
---

# The Four Rules of Effective Claude Code Prompting

Apply these four rules whenever deciding how to instruct Claude Code, whether to create a skill, or how to structure one. They come from how Anthropic engineers use Claude Code internally.

## Rule 1: Prompt Skills, Not Claude

Stop writing custom prompts for every task. When the same kind of request appears more than twice, capture it as a skill — a reusable collection of instructions and procedural knowledge.

**Detection signals** — recommend creating a skill when any of these appear:
- The user re-types a similar prompt across sessions ("write the release notes again, remember to...")
- A prompt contains a long list of project-specific conventions
- The user corrects the same mistake repeatedly

**Action:** offer to run `/skill-first-prompting:skillify` to convert the repeated prompt into a skill.

## Rule 2: Skills Are More Than Prompts

An effective skill has three layers. A skill missing a layer underperforms:

| Layer | What it is | Failure mode when missing |
|-------|-----------|---------------------------|
| **Description** | Frontmatter that tells the model *when* to use the skill, with concrete trigger phrases | Skill never triggers, or triggers on the wrong tasks |
| **Playbook** | Step-by-step instructions — the procedure a new teammate would need | Output is inconsistent between runs |
| **Tools** | Bundled scripts, API calls, templates that do deterministic work | Claude re-generates the same code every run: slow, token-hungry, nondeterministic |

When writing a skill, fill all three layers deliberately. The tools layer is where the real leverage is — see "Save Scripts Inside Skills" below.

## Rule 3: Build Composable Skills, Not Custom Skills

Create small, focused skills that chain together instead of one monolith.

- One skill = one job (extract data ≠ format report ≠ publish)
- Chain skills in a workflow: `/extract-metrics` → `/format-report` → `/publish`
- When a chain breaks, the failing link is obvious; a monolith fails opaquely
- Small skills get reused in workflows they were never designed for

**Smell test:** if a SKILL.md describes more than one distinct deliverable, split it.

## Rule 4: Skills Get Smarter Every Session

A prompt is disposable; a skill is persistent. Treat every unsatisfying output as a skill bug:

1. Notice the output needed manual correction
2. Identify the missing rule, edge case, or example that would have prevented it
3. Add it to the skill *immediately*, while context is fresh
4. Next session starts from the improved version — improvements compound

**Action:** after fixing a skill's output by hand, offer to run `/skill-first-prompting:skill-tuneup` on that skill to fold the lesson back in.

## Key Efficiency Patterns

### Save Scripts Inside Skills

Prefer code over generation. When a skill step is deterministic (parse a file, call an API, transform data), save a working script in the skill's `scripts/` directory and instruct the skill to *execute* it, not re-derive it. Scripts are faster, cheaper, and give identical output every run.

### Control Invocations

Use frontmatter flags to control who can trigger a skill:

- `user-invocable: false` — hide internal helper skills from the `/` menu; only the model calls them
- `disable-model-invocation: true` — sensitive or state-changing actions (deploy, publish, bulk-edit) run only when the user explicitly types the command

## Additional Resources

- **`references/four-rules-detail.md`** — expanded guidance per rule, worked examples, and the decision checklist for skill vs. one-off prompt

## Companion Skills

- `/skill-first-prompting:skillify` — convert a repetitive prompt into a new skill following these rules
- `/skill-first-prompting:skill-tuneup` — audit and improve an existing skill against these rules
