---
description: Find and create meaningful links between notes; reduce orphans
argument-hint: "[note title or topic to connect; blank = scan Inbox]"
---

You are managing an Obsidian vault. Read `CLAUDE.md` first for conventions.

Goal: strengthen the knowledge graph by adding **meaningful** links.

Scope:
- If `$ARGUMENTS` names a note or topic, focus on that note and its neighborhood.
- If blank, scan `vault/00-Inbox/` and any notes with `status: seedling`.

Steps:
1. Read the target note(s). Build a short list of candidate related notes
   across the vault (by topic, shared terms, complementary/contrasting ideas).
2. For each candidate, judge whether a link asserts a *real* relationship.
   Skip weak/coincidental matches — link quality over quantity.
3. Propose the links you'd add (note → note, with a one-line reason). For
   non-obvious connections, explain the insight.
4. After confirmation (or immediately if additive and low-risk), insert
   `[[links]]` in the appropriate notes. Preserve existing content.
5. If a strong cluster emerges (4+ tightly related notes), suggest running
   `/synthesize` to create a MOC.
6. Report: links added, orphans resolved, clusters spotted.
