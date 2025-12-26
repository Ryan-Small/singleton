---
description: Generate a conventional commit message based on staged changes
---

## User Input

```text
$ARGUMENTS
```

Consider user input for additional context (e.g., ticket number, specific focus area).

## Goal

Generate a well-crafted git commit message following the project's conventional commit format. The message should be concise, focus on "why" over "what", and match the repository's existing commit style.

## Operating Constraints

**READ-ONLY ANALYSIS**: Analyze changes and output a commit message. Do NOT execute git commit unless explicitly requested.

**Project Convention**: Follow the commit format defined in CLAUDE.md:
- Format: `type(scope): description`
- Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`
- Description: Imperative mood, lowercase, no period, max 72 chars

## Execution Steps

### 1. Gather Context

Run these commands to understand the change:

```bash
git status --short
git diff --staged --stat
git diff --staged
git log --oneline -5
```

If nothing is staged, check for unstaged changes and inform the user.

### 2. Analyze Changes

From the diff, identify:

- **Files modified**: Which modules/areas are affected
- **Change nature**: Addition, modification, deletion, refactor
- **Scope**: Single component or cross-cutting

Build a mental model:
- What capability is added/changed/fixed?
- Why would someone make this change?
- What problem does it solve?

### 3. Determine Commit Type

Select the most appropriate type:

| Type | Use When |
|------|----------|
| `feat` | New feature or capability |
| `fix` | Bug fix |
| `refactor` | Code restructuring without behavior change |
| `test` | Adding or modifying tests |
| `docs` | Documentation only |
| `chore` | Build, config, dependencies, tooling |

### 4. Determine Scope

Scope should reflect the primary area affected:
- Module name (e.g., `llm`, `agent`, `config`)
- Feature area (e.g., `auth`, `api`)
- Use `init` for initial setup commits
- Omit scope if change is truly cross-cutting

### 5. Craft Description

Write a concise description:
- Start with imperative verb (add, fix, update, remove, refactor)
- Focus on the "why" or user-facing impact
- Keep under 50 chars if possible, max 72
- No period at end

**Good**: `add error handling for LLM timeouts`
**Bad**: `Updated the ollama.py file to handle errors`

### 6. Consider Body (Optional)

Add a body only if:
- The "why" isn't obvious from the description
- Breaking changes need explanation
- Multiple related changes need enumeration

Format:
```
type(scope): description

- Bullet point for additional context
- Another point if needed
```

### 7. Output Copy-Pasteable Command

Output a ready-to-use `git commit` command that the user can copy and paste directly into their terminal.

**For single-line message:**
```bash
git commit -m "type(scope): description"
```

**For multi-line message (with body):**
```bash
git commit -m "type(scope): description" -m "- Detail one
- Detail two"
```

### 8. Offer Execution

Ask: "Would you like me to run this command?"

## Examples

### Single File Feature
```
feat(llm): add Ollama client with structured logging
```

### Bug Fix
```
fix(agent): handle LLM timeout with user-friendly error
```

### Multiple Related Changes
```
feat(config): add LLM provider settings

- Add LLM_PROVIDER, OLLAMA_HOST, OLLAMA_MODEL env vars
- Support provider switching via factory pattern
```

### Refactor
```
refactor(tests): remove low-value lifecycle smoke tests
```

### Documentation
```
docs: update README with Ollama setup instructions
```

## Operating Principles

- **Concise over verbose**: Commit messages are scanned, not read
- **Why over what**: The diff shows what; the message explains why
- **Match existing style**: Review recent commits for tone/convention
- **One concern per commit**: If changes span unrelated concerns, suggest splitting
- **Never fabricate**: Base message solely on actual staged changes
