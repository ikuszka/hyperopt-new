---
description: Maintain the vault — triage inbox, fix links, promote notes
argument-hint: "[area to focus, e.g. 'inbox' or a tag; blank = full sweep]"
---

You are managing an Obsidian vault. Read `CLAUDE.md` first for conventions.
This is the maintenance pass — the upkeep that keeps the graph healthy.

Scope: `$ARGUMENTS` if given, otherwise a full sweep.

Run these checks and report findings as a checklist before making changes.
Apply additive/safe fixes directly; ask before deletes, merges, or mass renames.

1. **Inbox triage** — for each note in `vault/00-Inbox/`: develop & file it into
   `20-Notes/` (or `30-MOCs/`), or archive it. Empty the inbox where reasonable.
2. **Orphans** — find permanent notes with no incoming or outgoing links.
   Propose links (or run the `/connect` logic) to wire them in.
3. **Broken links** — find `[[links]]` whose target note doesn't exist. Either
   create a stub for genuine concepts or fix the link text.
4. **Ghost notes** — list frequently-referenced-but-missing notes; offer to
   draft the most-linked ones.
5. **Promotion** — bump `status` of well-developed, well-linked notes
   (seedling → budding → evergreen) and update their `updated` date.
6. **Staleness** — flag `90-Archive` candidates: superseded or long-dead notes.
7. **Duplicates** — surface near-duplicate notes and propose merges.

End with a short health report: counts (notes, orphans fixed, links added,
inbox remaining) and the top 3 things to do next session.
