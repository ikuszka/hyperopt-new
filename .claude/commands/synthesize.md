---
description: Distill a topic or cluster of notes into a Map of Content or summary
argument-hint: "<topic or note title to synthesize>"
---

You are managing an Obsidian vault. Read `CLAUDE.md` first for conventions.

Synthesize: **$ARGUMENTS**

Goal: turn scattered notes into structured, durable understanding.

Steps:
1. Gather all notes relevant to the topic (search titles, tags, link
   neighborhoods, full text). List what you found.
2. Identify the through-line: the key claims, tensions, and open questions
   across those notes.
3. Create or update a **Map of Content** at `vault/30-MOCs/<Topic> MOC.md`:
   ```yaml
   ---
   created: <today>
   updated: <today>
   tags: [moc]
   status: budding
   ---
   ```
   - A 2–4 sentence overview of the topic in the user's voice.
   - A structured outline that links (`[[...]]`) the underlying notes in a
     logical order, grouped by sub-theme.
   - An "Open questions" section for gaps worth filling.
4. Add backlinks from the underlying notes to the MOC where missing.
5. If you find duplicate or overlapping notes, flag them for merge (don't merge
   silently). If you find a missing key note, offer to draft it.
6. Report the MOC path, what it ties together, and the biggest gap.

Do not invent facts. Synthesize only what the notes (and the user) actually say;
mark inferences as inferences.
