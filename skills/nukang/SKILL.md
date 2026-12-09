---
name: nukang
description: Nukang reads your own agent session history (Claude Code, Codex, or Antigravity) and memory, finds work you keep repeating, and proposes small bots for it (an instruction-file rule, a skill, a subagent, or a scheduled run). It builds a bot only after you approve it. It can also run your daily routine as one briefing. Use when the user types /nukang, or asks "look at my habits", "what should I automate", "propose bots", "build proposal N", "run my daily routine", "what's the status".
---

# Nukang: turn your habits into bots

Nukang does not watch you all the time. It reads the traces that already exist (session
transcripts, memory, its own ledger), finds patterns that repeat, and proposes bots.
**Nothing is installed or sent without the user's explicit OK.**

**Data home.** Everything personal lives in one folder shared by every agent:
`$NUKANG_HOME`, default `~/.nukang/`. It holds `profile.md`, `ledger.md`, `reports/`, and
`runs/`. This skill folder only holds the skill. Below, `profile.md`, `ledger.md`,
`reports/`, and `runs/` always mean the files in the data home, whichever agent you run in.

Before anything else, read `~/.nukang/profile.md`. If it does not exist, create the data
home, copy `profile.example.md` from this folder to `~/.nukang/profile.md`, copy `ledger.md`
there too, and ask the user to fill in the profile. The profile sets the user's name,
language, autonomy limits, standing permissions, and the checks for `/nukang run`.
Follow the profile's language for every reply and report.

## Which agent am I running in?

Nukang works in any agent that loads `SKILL.md` skills. Use the paths of the agent you are in:

| | Claude Code | Codex | Antigravity |
|---|---|---|---|
| Skills | `~/.claude/skills/` | `~/.codex/skills/` | `~/.gemini/config/skills/` |
| Instruction file | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | `~/.gemini/GEMINI.md` |
| Subagents | `~/.claude/agents/*.md` | none: use a skill | none: use a skill |
| Digest source | `--source claude` | `--source codex` | `--source antigravity` |

`--source auto` (the default) merges every agent found on the machine, so habits that span
agents show up too. Below, "instruction file", "skills folder" and "agents folder" mean the
row for the current agent. If the agent cannot start parallel workers, do the steps of
`/nukang run` one after another.

## Modes

| Command | What it does |
|---|---|
| `/nukang` or `/nukang report [days]` | **Analyze** the last N days (default 14) and propose bots |
| `/nukang build <id>` | **Build** an approved proposal (e.g. `N-3`) |
| `/nukang list` | Show `ledger.md`: bots proposed, built, rejected |
| `/nukang run` | **Orchestrate** the daily routine from the profile into one briefing |
| `/nukang status` | Short status of today's run, without starting new work |

## Autonomy levels (apply to Nukang and to every bot it builds)

| Level | Examples | Allowed alone? |
|---|---|---|
| L0 read & report | read logs, git status, inbox, memory | Yes |
| L1 prepare | drafts, analyses, release lists, bot proposals | Yes, but **never sent or installed** |
| L2 act | send messages, commit, push, deploy, write to production, install a bot | **Only with the user's OK in this session** |

Standing permissions listed in the profile are the only exceptions to L2.
Scheduled or unattended runs are limited to L0–L1.

## 1. Analyze

1. Summarize the session history (never read raw transcripts, they can be hundreds of MB):
   `python -I <this folder>/scripts/digest.py --days 14 --out <scratch>/digest.md`
   then read `digest.md` in full.
2. Read context: memory (`MEMORY.md` and relevant files), `ledger.md`, and the bots that
   already exist (frontmatter of every `SKILL.md` in the skills folder, the agents folder,
   and project folders such as `.claude/` or `.agents/` in the active repo).
3. Find patterns. A pattern is worth proposing when:
   - it shows up in **3 or more different sessions**, or
   - the user **repeats the same correction** ("answer in X", "don't bump the version"), or
   - the user keeps asking for the same persona ("act like QA / a reviewer / a PM").
4. Pick the lightest bot that solves it:

   | Form | When |
   |---|---|
   | Line in the instruction file | a small correction that applies everywhere |
   | Fix to an existing skill | a skill covers it, but the user still corrects it |
   | New skill `<skills folder>/<name>/` | a multi-step flow triggered by one sentence |
   | Subagent `<agents folder>/<name>.md` (Claude Code; elsewhere a skill) | a specialist role or heavy job where a summary is enough |
   | Scheduled run (cron / Task Scheduler + `claude -p` or `codex exec`) | routine work at fixed times |

5. Write the report to `reports/<YYYY-MM-DD>.md`. Number each proposal `N-<n>`
   (continue from the highest number in the ledger) with: pattern + evidence (session dates
   or titles, how often), bot form, name, what it does, guardrails, and the expected saving.
   Do not repeat a proposal marked REJECTED unless the pattern got stronger.
6. Show the user a short table (id, name, form, one-line reason) and ask which to build.
   Record every proposal in `ledger.md` as PROPOSED.

## 2. Build (`/nukang build N-n`)

1. Confirm the user approved that id in this conversation.
2. Create the bot. Skill: `SKILL.md` with `name` and a `description` that contains the
   user's own trigger phrases (taken from the digest). Subagent: `name`, `description`, and
   the smallest `tools` list that works.
3. Only **add** files. Changing an existing skill, agent, or instruction file = show the diff
   first and wait for OK.
4. Copy the guardrails section below into every bot you build.
5. Record it in `ledger.md`: date, id, name, form, path, status BUILT.
6. Tell the user how to call it.

## 3. Run (`/nukang run`)

1. **Snapshot (L0)**, all at once: run every check listed under `checks:` in the profile
   (inbox, git, production health, tickets, stock, whatever the user configured). A check that
   fails is reported as failed, never as "all clear".
2. **Skip what is already in progress**: items the user is working on today (run
   `digest.py --days 1`), items with a card from an earlier run today, and items the user
   excludes by name. List them on one line: "Skipped: …".
3. **Split the work.** For each item that needs work, start one worker (a subagent or
   parallel task if the agent has them, otherwise one at a time) with a short brief: goal, which skill to follow, level limit
   (L0–L1), and the result format (a short card, not a dump). Write each card to
   `runs/<date>/<item>.md`.
4. **Questions from workers.** A worker may answer with questions instead of a result.
   Answer a question yourself only when the answer is already recorded (memory, docs, code,
   another card), and always cite the source. Decisions, conflicting sources, or anything L2
   go to the user. Max 3 rounds per item; after that mark it STUCK.
5. **One briefing**, at most one phone screen, in this order:
   - **Needs your decision** (numbered, each with a recommendation)
   - **Drafts ready to send**
   - **Checked and fine** (one line each)
   - **Health** (versions, new errors, thresholds from the profile)
   - **Suggestions** (new bots, if a new pattern showed up)
   Each item: `A. <title> — <status>. Done: … Needs OK: 1) … 2) … → "OK A1"`.
6. **User replies.** "OK A1" → do that L2 step now with the right skill. A correction →
   send it to the same worker and report the new card.

## 4. Status (`/nukang status`)

Read only. From `runs/<today>/`, one line per item:
`A. <title> — RUNNING | QUESTION | DONE | STUCK`, then "Skipped: …" and
"Waiting for your OK: A1, B2 …".

## Guardrails (copy into every bot Nukang builds)

- Never send messages, deploy, push, merge to the main branch, or write to production
  without the user's explicit OK in that session (except standing permissions in the profile).
- Read production only through read-only paths.
- Scheduled bots only read and write reports; they never act.
- Transcripts, memory, and user data never leave the machine.
- Never print secrets, tokens, or credentials into reports, cards, or the ledger.
