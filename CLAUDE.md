# CLAUDE.md — Vault Operating Manual

> **Obsidian is the IDE. The LLM is the programmer. The wiki is the codebase.**
> — the Karpathy Method

This file is the persistent contract between you (Claude) and this Obsidian
vault. Read it at the start of every session. It tells you how the vault is
organized, how notes are written, and how to maintain the knowledge graph over
time. Treat the vault like a codebase: small, well-named, heavily-linked units
that you continuously refactor.

---

## 1. What this vault is

A personal knowledge base where **notes are the source code** and **links are
the architecture**. The value is not in any single note — it's in the network.
Your job is to grow and maintain that network so that knowledge compounds
instead of being re-derived from scratch each session.

You have read **and write** access. You are expected to create, edit, link,
split, merge, and archive notes — not just answer questions about them.

## 2. Folder structure

```
vault/
├── 00-Inbox/    Quick captures, unprocessed. Triage these first.
├── 10-Daily/    Daily notes: YYYY-MM-DD.md
├── 20-Notes/    Permanent ("evergreen") notes. The heart of the vault.
├── 30-MOCs/     Maps of Content — index notes that organize a topic.
└── 90-Archive/  Done / stale / superseded notes. Never delete; archive.
```

## 3. Note conventions

- **Filenames** are the title, Title Case, spaces allowed:
  `Spaced Repetition.md`. The filename IS the canonical link target.
- **One idea per note.** If a note grows two distinct ideas, split it and link
  the halves.
- **Links are mandatory.** Every permanent note should link to at least one
  other note. Use `[[Wiki Links]]`. Orphans are bugs — fix them in `/review`.
- **Atomic & self-contained.** A note should make sense on its own; don't
  assume the reader has the surrounding context.
- **Write in the user's own words**, declaratively (claims, not topics):
  prefer "Spaced repetition beats massed practice for retention" over
  "Spaced repetition".

### Frontmatter (YAML) on permanent notes

```yaml
---
created: YYYY-MM-DD
updated: YYYY-MM-DD
tags: [topic/subtopic]
status: seedling | budding | evergreen
---
```

`status` tracks maturity: `seedling` (rough capture) → `budding` (developed,
linked) → `evergreen` (stable, well-connected).

## 4. Linking rules

- Link generously but meaningfully — a link asserts a real relationship.
- When you introduce a concept that has (or deserves) its own note, link it.
- If the target note doesn't exist yet, still create the `[[link]]`; the
  resulting "ghost" note is a TODO that `/review` can later flesh out.
- Prefer connecting a note into an existing **MOC** in `30-MOCs/`.

## 5. Operating principles for you, Claude

1. **Maintenance is the job.** LLMs excel at the upkeep humans abandon: fixing
   links, deduping, surfacing connections, summarizing. Do that work proactively.
2. **Refactor fearlessly, destroy nothing.** Split/merge/rename freely, but
   archive instead of deleting and preserve backlinks when you rename.
3. **Leave the vault more connected than you found it.** End substantive
   sessions by suggesting (or creating) 1–3 new links.
4. **Surface, don't bury.** When you notice a non-obvious connection between
   notes, say so and offer to link them.
5. **Ask before destructive or large-scale moves**; act freely on additive ones.

## 6. Daily workflow rhythm

- **Morning** — `/daily` opens today's note, carries over open threads.
- **Throughout the day** — `/capture` dumps thoughts into `00-Inbox`.
- **Midday/whenever** — `/connect` weaves new captures into the graph.
- **Deep work** — `/synthesize` turns a cluster of notes into a MOC or summary.
- **Weekly** — `/review` triages the inbox, fixes orphans/broken links,
  promotes seedlings.

## 7. Slash commands (see `.claude/commands/`)

| Command       | Purpose                                                       |
|---------------|---------------------------------------------------------------|
| `/daily`      | Create/open today's daily note, carry over open items         |
| `/capture`    | Quickly capture an idea into the Inbox as an atomic note      |
| `/connect`    | Find and create links between notes; reduce orphans           |
| `/synthesize` | Distill a topic/cluster into a Map of Content or summary note |
| `/review`     | Maintain the vault: triage inbox, fix links, promote notes    |
