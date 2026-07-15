# skill-first-prompting

A Claude Code plugin that operationalizes the four rules of effective Claude Code prompting, distilled from how Anthropic engineers use Claude Code internally (source video: https://youtu.be/qOvc9IUKEIc).

## The Four Rules

1. **Prompt skills, not Claude** — organize repetitive work into reusable skills instead of re-writing prompts
2. **Skills are more than prompts** — every skill needs three layers: a triggering description, a step-by-step playbook, and bundled tools
3. **Build composable skills, not custom skills** — small, focused skills that chain beat one monolith
4. **Skills get smarter every session** — fold every manual correction back into the skill so improvements compound

Plus two efficiency patterns: **save scripts inside skills** (code over generation for deterministic work) and **control invocations** (`user-invocable: false`, `disable-model-invocation: true`).

## What's Inside

| Skill | Type | Purpose |
|-------|------|---------|
| `four-rules` | Knowledge (auto-triggers) | The principles — loads when discussing prompting strategy or skill design |
| `skillify` | Action (`/skill-first-prompting:skillify`) | Converts a repetitive prompt into a new three-layer skill, scaffolded from a template and linted |
| `skill-tuneup` | Action (`/skill-first-prompting:skill-tuneup`) | Audits an existing skill, diagnoses the failing layer, folds the lesson back in |

Bundled tool: `skills/skillify/scripts/validate_skill.py` — a dependency-free linter that checks frontmatter, description quality, invocation flags, body budget, and that referenced bundled files exist.

The plugin practices what it preaches: three small composable skills, a saved script instead of regenerated code, a template asset, and progressive disclosure (detail lives in `references/`).

## Installation

### From GitHub (recommended)

```
/plugin marketplace add NoisKung/claude-skills
/plugin install skill-first-prompting@claude-skills
```

### From a local clone

```
/plugin marketplace add /Users/supakit-s/Github/claude-skills
/plugin install skill-first-prompting@claude-skills
```

### Quick test without installing

```bash
claude --plugin-dir /Users/supakit-s/Github/claude-skills/skill-first-prompting
```

## Usage

- Ask "should I make this a skill?" or "how do I write a good skill?" → `four-rules` loads automatically
- `/skill-first-prompting:skillify write our weekly release notes from merged PRs` → scaffolds a new skill
- `/skill-first-prompting:skill-tuneup release-notes the output keeps missing breaking changes` → patches the right layer and logs the lesson

Validate any skill directory manually:

```bash
python3 skills/skillify/scripts/validate_skill.py path/to/some-skill
```

## วิธีใช้งาน (Quick Start ภาษาไทย)

1. เพิ่ม marketplace: `/plugin marketplace add /Users/supakit-s/Github/claude-skills`
2. ติดตั้ง: `/plugin install skill-first-prompting@claude-skills`
3. ใช้งาน:
   - ถามเรื่องการเขียน skill / การ prompt → skill `four-rules` โหลดเองอัตโนมัติ
   - พิมพ์ prompt เดิมซ้ำบ่อยๆ → สั่ง `/skill-first-prompting:skillify <งานที่ทำซ้ำ>` เพื่อแปลงเป็น skill
   - skill ให้ผลลัพธ์ไม่ตรงใจ → สั่ง `/skill-first-prompting:skill-tuneup <ชื่อ skill> <อาการ>` เพื่อสอน skill ให้ฉลาดขึ้น

## License

MIT
