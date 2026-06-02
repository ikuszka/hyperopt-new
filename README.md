# Claude Code + Obsidian — the Karpathy Method

A starter kit for using **Claude Code as the maintainer of an Obsidian vault**.
Inspired by the framing popularized by Andrej Karpathy and the
[buildwithneej Obsidian v2](https://www.buildwithneej.com/obsidianv2) guide:

> **Obsidian is the IDE. The LLM is the programmer. The wiki is the codebase.**

The point: stop treating each Claude session as a blank slate. Your notes are a
persistent codebase that Claude reads from and writes to, so knowledge compounds
instead of being re-derived every time.

## What's in this kit

| File / dir              | What it does                                              |
|-------------------------|-----------------------------------------------------------|
| `CLAUDE.md`             | The vault's operating manual — Claude reads it every session. Conventions, folder layout, linking rules, and how Claude should maintain the graph. |
| `.claude/commands/`     | Five slash commands (below).                              |
| `vault/`                | The Obsidian vault. Open this folder in Obsidian.         |

### The five slash commands

| Command       | When you use it        | What it does                                          |
|---------------|------------------------|-------------------------------------------------------|
| `/daily`      | Morning                | Opens today's daily note, carries over open threads.  |
| `/capture`    | Any time an idea hits  | Drops an atomic note into the Inbox, low friction.    |
| `/connect`    | After capturing        | Weaves new notes into the graph with meaningful links.|
| `/synthesize` | Deep work              | Distills a cluster of notes into a Map of Content.    |
| `/review`     | Weekly                 | Triages inbox, fixes orphans/broken links, promotes notes.|

## Setup

1. **Clone this repo** (or copy `CLAUDE.md`, `.claude/`, and `vault/` into an
   existing repo/vault).
2. **Open `vault/` as a vault in Obsidian** (Open folder as vault). The
   `00-Inbox / 10-Daily / 20-Notes / 30-MOCs / 90-Archive` structure is ready.
3. **Run Claude Code from the repo root** (the directory containing `CLAUDE.md`)
   so the slash commands and the operating manual are picked up automatically.
4. Try it: `/daily`, then `/capture <an idea>`, then `/connect`.

> Tip: Obsidian's *Community plugins* aren't required, but **Dataview** and the
> **graph view** pair nicely with this structure.

## The daily rhythm

```
Morning   →  /daily        set today's focus, carry over loose threads
All day   →  /capture …    dump ideas into the Inbox, don't overthink titles
Midday    →  /connect      wire fresh captures into the existing graph
Deep work →  /synthesize … turn a topic cluster into a MOC
Weekly    →  /review       triage, fix links, promote seedlings → evergreen
```

## Note maturity

Notes carry a `status` in frontmatter that tracks how developed they are:

`seedling` (rough capture) → `budding` (developed & linked) → `evergreen`
(stable, well-connected). `/review` promotes notes as they mature.

---

This kit is a faithful, working reconstruction of the method described on the
buildwithneej page (whose exact materials are gated behind signup). Adapt the
conventions in `CLAUDE.md` to taste — it's meant to be edited.
