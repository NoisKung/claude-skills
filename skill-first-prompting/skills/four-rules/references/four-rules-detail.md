# The Four Rules — Expanded Guidance

Source: "4 Rules for Prompting Claude Code" (https://youtu.be/qOvc9IUKEIc), distilled from how Anthropic engineers use Claude Code internally.

## Rule 1: Prompt Skills, Not Claude (video 0:18–2:05)

The core shift: stop treating each session as a blank slate that needs a hand-crafted prompt, and start treating repeated work as *infrastructure*.

### The cost of prompting Claude directly

Every hand-written prompt for a recurring task pays three taxes:

1. **Re-derivation tax** — the conventions, constraints, and gotchas must be re-typed or half-remembered each time
2. **Drift tax** — each re-typing is slightly different, so outputs drift between sessions
3. **Onboarding tax** — nobody else on the team benefits from a prompt that lives in one person's head

A skill pays all three taxes once, then amortizes them to zero.

### Decision checklist: skill vs. one-off prompt

Create a skill when **two or more** of these are true:

- [ ] The task has occurred (or will occur) 3+ times
- [ ] The task has project- or team-specific conventions that a fresh Claude would not know
- [ ] The output was corrected the same way more than once
- [ ] The task would benefit teammates, not just one person
- [ ] Part of the task is deterministic (could be a script)

Keep it as a one-off prompt when the task is genuinely novel, exploratory, or will never repeat.

## Rule 2: Skills Are More Than Prompts (video 2:05–4:36)

A skill that is "just a prompt in a file" captures only a third of the value. The three layers:

### Layer 1 — Description (the trigger)

The frontmatter `description` is the only part the model always sees. It decides whether the skill fires at all.

- Write in third person: "This skill should be used when..."
- Include 3–5 *verbatim* phrases a user would actually type, in quotes
- Name the situations, not just the topic ("after a release is tagged", not "release-related tasks")

### Layer 2 — Playbook (the procedure)

Write the body as the checklist a competent new teammate would need on day one:

- Numbered steps in imperative form ("Run X", "Check Y before Z")
- State the *order* and the *stop conditions* ("do not proceed if tests fail")
- Include 1–2 worked examples of good output — examples steer more than rules

### Layer 3 — Tools (the leverage)

External tools are what separate a skill from a prompt:

- Scripts in `scripts/` for anything deterministic
- Templates in `assets/` for anything with fixed structure
- Reference docs in `references/` for schemas, API docs, style guides

A useful heuristic: read each playbook step and ask "could a script do this step with zero judgment?" If yes, write the script once and have the step execute it.

## Rule 3: Build Composable Skills, Not Custom Skills (video 4:36–6:30)

### Why monoliths fail

A single "do-everything" skill (e.g., "weekly-report" that fetches data, analyzes it, formats it, and emails it) fails in opaque ways:

- When output is wrong, the broken *stage* is hidden inside one giant run
- No stage can be re-run independently
- No stage can be reused in another workflow

### The composable alternative

Split by deliverable:

```
/fetch-metrics      → produces metrics.json
/analyze-metrics    → produces findings.md from metrics.json
/format-report      → produces report.md from findings.md
/send-report        → emails report.md   (disable-model-invocation: true)
```

Each skill has one input shape and one output shape. Chains are debuggable link by link, and `/fetch-metrics` gets reused by dashboards, ad-hoc questions, and future workflows that don't exist yet.

### Splitting heuristics

- More than one distinct deliverable in the description → split
- A step that another workflow could plausibly want → split it out
- The playbook exceeds ~15 steps → look for a seam

## Rule 4: Skills Get Smarter Every Session (video 8:51–10:46)

Prompts are consumed; skills compound. The improvement loop:

1. **Use** the skill on a real task
2. **Notice** any output that needed manual correction
3. **Diagnose** which layer failed:
   - Didn't trigger → Description layer
   - Wrong procedure/order → Playbook layer
   - Slow, inconsistent, re-generated code → Tools layer
4. **Patch** the skill immediately — add the edge case, example, or rule while the failure is fresh in context
5. **Log** the lesson in the skill's "Edge Cases & Lessons" section so future editors know why each rule exists

Anthropic engineers treat this as non-optional: an output fixed by hand without updating the skill is a bug left in production.

## Efficiency Pattern: Save Scripts Inside Skills (video 6:30–7:35)

Generation is for judgment; code is for repetition.

| Task type | Use |
|-----------|-----|
| Parse/transform files, call APIs, compute stats | Saved script (deterministic, fast, cheap) |
| Interpret results, write prose, make trade-offs | Model generation |

Concretely: instead of a playbook step "extract all TODO comments from the codebase" (which makes Claude write a new grep pipeline every run), ship `scripts/extract_todos.sh` and make the step "Run `scripts/extract_todos.sh`".

## Efficiency Pattern: Control Invocations (video 7:35–8:51)

Two frontmatter flags shape who can fire a skill:

```yaml
user-invocable: false          # internal helper — hidden from the / menu,
                               # only the model invokes it as part of a chain

disable-model-invocation: true # guarded action — the model can never fire it;
                               # only an explicit user command runs it
```

Guidance:

- Sub-steps of a chain that make no sense standalone → `user-invocable: false`
- Anything that deploys, publishes, sends, deletes, or spends money → `disable-model-invocation: true`
- Ordinary skills need neither flag
