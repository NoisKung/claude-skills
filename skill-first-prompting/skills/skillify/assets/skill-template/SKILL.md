---
name: {{skill-name}}
description: This skill should be used when the user asks to "{{trigger phrase 1}}", "{{trigger phrase 2}}", "{{trigger phrase 3}}", or {{describe the situation that should trigger this skill}}. {{One sentence stating what the skill produces.}}
version: 0.1.0
# --- Invocation control (Control Invocations pattern) — uncomment only if needed ---
# user-invocable: false          # internal chain step: hide from the / menu
# disable-model-invocation: true # guarded action: only an explicit user command runs it
---

# {{Skill Title}}

{{One-paragraph purpose: what this skill produces and when to reach for it.}}

## Playbook

1. {{First step — imperative form: "Read X", "Run Y"}}
2. {{Second step}}
3. {{Deterministic step → execute the saved script instead of re-deriving it:}}
   ```bash
   python3 scripts/{{script_name}}.py {{args}}
   ```
4. {{Stop condition: "Do not proceed if ..."}}
5. {{Final step — produce the deliverable}}

## Example of Good Output

{{Paste one real, corrected example of the deliverable. Examples steer more than rules.}}

## Tools

- **`scripts/{{script_name}}.py`** — {{what deterministic work it does}}
- **`references/{{reference_name}}.md`** — {{schema / conventions / style guide it holds}}

## Edge Cases & Lessons

<!-- Rule 4: every time this skill's output needs a manual fix, add the lesson here
     with the date and the rule/example that would have prevented it. -->

- {{YYYY-MM-DD}}: {{lesson learned — what went wrong, what rule now prevents it}}
