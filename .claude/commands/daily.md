---
description: Create or open today's daily note and carry over open threads
argument-hint: "[optional focus for the day]"
---

You are managing an Obsidian vault. Read `CLAUDE.md` first for conventions.

Goal: set up today's daily note in `vault/10-Daily/`.

Steps:
1. Determine today's date as `YYYY-MM-DD`. The note path is
   `vault/10-Daily/YYYY-MM-DD.md`.
2. If it already exists, open and summarize it. Otherwise create it from the
   template below.
3. Find the most recent previous daily note. Carry forward any **unchecked**
   tasks (`- [ ]`) and any open threads/questions into today's note under
   "Carried over".
4. If `$ARGUMENTS` is provided, set it as today's **Focus**.
5. Report what you carried over and ask what the user wants to work on.

Template:

```markdown
---
created: YYYY-MM-DD
tags: [daily]
---
# YYYY-MM-DD

## Focus
$ARGUMENTS

## Carried over
- [ ] ...

## Log
-

## Captured today
<!-- links to notes created/touched today -->

## Open threads / questions
-
```
