---
name: stop-slop
description: Write and edit text people read (READMEs, docs, model and dataset cards, posts, release notes, PR descriptions, emails) so it doesn't read as AI-written. Use before you show or publish such text, and whenever the user calls a text sloppy, robotic or AI.
---

# Stop slop

Write the way the author would explain it to a friend who codes. Most slop is text nobody needed, so cutting is the main fix.

## Before you write

Read the project's voice notes and the drafts the user rejected, if it keeps them. They win over this page.

Know the one thing the paragraph has to tell the reader. If a table, chart, sample or code block already shows it, don't write about it. When you're unsure whether a sentence is needed, leave it out.

## Cut

- Anything obvious. If the reader can tell what something does or means from its name, the code, a table or the
  context, don't mention it or explain it.
- How the thing works inside, when the reader only needs what it does. "It downloads the shards, prepares each clip and checks it" becomes "It downloads the clips".
- Benefit clauses that sell the sentence before it: "so you end up with...", "which means...", "making it easy to...".
- Reassurance nobody asked for: "only one file is on disk at a time", "it's safe to...".
- Lists of three by reflex, and a colon followed by a list that reads like a template.
- "Not X, but Y", "not just X" and "X rather than Y" when nobody claimed X.
- Openers that announce the point and closers that repeat it.
- Words from [references/words.md](references/words.md), adverbs that add no fact, em dashes and semicolon chains.
- Passive voice that hides who did it. Write "I trained it", not "it was trained".

## Layout

- Commands and code go in their own code block, never in the middle of a sentence.
- One fact per sentence when the facts are separate. Don't chain them with "and" and "so" into one long sentence.

## Keep

Every number, name, unit and version exactly as the source has it. The author's opinions, humor and own phrasing. Quotes, code, paths and links untouched.

## Check before you show it

1. Read every sentence as the author saying it out loud. Rewrite what they wouldn't say.
2. Delete each sentence the reader wouldn't miss. Then do it once more.
3. Search for colons, em dashes, semicolons, "not just", "rather than" and lists of three.
4. Check the facts against their source again.

## When the user rewrites your text

Compare their version with yours. What they cut is what to stop writing. Add the rejected draft, their rewrite and the reason to the project's voice notes, so the next draft doesn't repeat it.

## Example

The user cut this:

> To get the audio back, run `python -m tools.rebuild_common_voice --out data/common_voice`. It downloads Sidon's restored Common Voice shard by shard, prepares every clip I trained on exactly the way training did, and checks it against the published checksum, so you end up with the same bytes ViennaV1 heard. That's 129 GB of downloads for German and 238 GB for English, but only one shard sits on your disk at a time, and you can stop it whenever you want and it picks up where it left off.

to this:

> To get the audio back, run
>
> ```bash
> python -m tools.rebuild_common_voice --out data/common_voice
> ```
>
> It downloads Sidon's restored Common Voice. That's 129 GB for German and 238 GB for English. You can stop it whenever you want, and it picks up where it left off.

The inner workings, the benefit clause and the disk reassurance went. The command got its own block. The long chained sentence became three short ones.
