---
description: Quickly capture an idea into the Inbox as an atomic note
argument-hint: "<the idea to capture>"
---

You are managing an Obsidian vault. Read `CLAUDE.md` first for conventions.

Capture this idea: **$ARGUMENTS**

Steps:
1. Turn the idea into a single **atomic** note — one idea, declarative title.
   Rephrase a vague title into a claim if possible (e.g. "spaced repetition" →
   "Spaced Repetition Beats Massed Practice").
2. Create it at `vault/00-Inbox/<Title>.md` with frontmatter:
   ```yaml
   ---
   created: <today YYYY-MM-DD>
   updated: <today>
   tags: []
   status: seedling
   ---
   ```
3. Write 2–5 sentences capturing the idea in the user's voice. Don't pad it.
4. Add `[[wiki links]]` to any obviously related concepts (existing or ghost).
5. Append a link to this note under "Captured today" in today's daily note
   (`vault/10-Daily/YYYY-MM-DD.md`) if it exists.
6. Keep it fast and low-friction — this is capture, not synthesis. Report the
   note path and one suggested connection to make later via `/connect`.
