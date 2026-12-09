<p align="center"><img src="assets/nukang-banner.gif" alt="Nukang, a pixel-art craftsman hammering a little robot together" width="520"></p>

# Nukang

**An agent skill that learns your work habits and builds bots for them.**

Works with **Claude Code**, **Codex**, and **Antigravity**.

*Nukang* comes from Indonesian slang for "doing the craftsman's work" (*tukang* = craftsman).
You keep working as usual. Nukang reads what you already did, notices what you keep repeating,
and offers to build a small tool for it. It only does that after you say yes.

<p align="center"><img src="assets/flow.svg" alt="Your sessions, find habits, you approve, build bot, daily run" width="760"></p>

## Why

After a few weeks with an AI coding agent you probably:

- type the same correction again and again ("answer in Indonesian", "don't bump the version"),
- run the same 5-step routine every morning,
- ask the agent to "act like QA" or "act like a reviewer" in session after session.

Each of those is a bot waiting to be written. Nukang finds them for you.

## What it does

| Command | Result |
|---|---|
| `/nukang` | Reads the last 14 days of sessions (from every agent you use) and proposes bots, each with evidence |
| `/nukang build N-3` | Builds proposal N-3 (only after you approved it) |
| `/nukang list` | Shows every bot proposed, built, or rejected |
| `/nukang run` | Runs your daily checks in parallel and gives you **one** briefing |
| `/nukang status` | What is running, what is waiting for your OK |

Nukang picks the lightest bot that solves the problem:

| Pattern | Bot |
|---|---|
| A small correction you repeat everywhere | One line in your instruction file (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) |
| A multi-step flow you trigger with one sentence | A new **skill** |
| A specialist role or heavy job | A **subagent** (Claude Code) or a skill |
| Routine work at fixed times | A **scheduled run** |

## Example

```text
> /nukang

Found 3 patterns in 41 sessions (25 Nov – 9 Dec):

| Id  | Name           | Form       | Why                                              |
|-----|----------------|------------|--------------------------------------------------|
| N-1 | reply language | rule       | You asked for Indonesian replies in 9 sessions   |
| N-2 | release        | skill      | Same test → merge → deploy → tag flow, 6 times   |
| N-3 | qa-reviewer    | subagent   | "act like QA" in 5 sessions                      |

Which ones should I build?

> build N-2
```

## Install

Requirements: Python 3.8+ and at least one of Claude Code, Codex, or Antigravity.

**macOS / Linux / Git Bash**

```sh
git clone https://github.com/nailanlny/nukang.git
cd nukang
sh install.sh
```

**Windows PowerShell**

```powershell
git clone https://github.com/nailanlny/nukang.git
cd nukang
.\install.ps1
```

The installer finds the agents on your machine and copies the skill into each one.
To install for one agent only: `sh install.sh codex` or `.\install.ps1 antigravity`.
Your personal files live in one place, `~/.nukang/` (profile, ledger, reports), shared by
every agent, so a bot proposed in Claude Code is also known in Codex and Antigravity.
Running the installer again updates the skill and never touches `~/.nukang/`.
Set `NUKANG_HOME` to use another folder.

| Agent | Installed to | Reads history from |
|---|---|---|
| Claude Code | `~/.claude/skills/nukang/` | `~/.claude/projects/` |
| Codex | `~/.codex/skills/nukang/` | `~/.codex/sessions/` |
| Antigravity | `~/.gemini/config/skills/nukang/` | `~/.gemini/antigravity/conversation_summaries.db` |

Then:

1. Open `~/.nukang/profile.md` and set your name, language, and daily checks.
2. Start your agent and type `/nukang`.

### Compatibility

| | Claude Code | Codex | Antigravity |
|---|---|---|---|
| Read history (`digest.py`) | ✅ tested on real sessions | ✅ tested on a sample session ([fixture](tests/fixtures/codex)) | ✅ tested on a real conversation |
| Propose and build bots | ✅ | ✅ skills and `AGENTS.md` rules | ✅ skills and `GEMINI.md` rules |
| Subagents | ✅ | – (built as skills) | – (built as skills) |
| `/nukang run` in parallel | ✅ | runs one step at a time | runs one step at a time |

Using another agent that loads `SKILL.md` files? Copy `skills/nukang/` into its skills
folder. A pull request with a new history reader is very welcome.

## Configure

Everything personal lives in `~/.nukang/profile.md`, so the skill itself stays generic.
See [profile.example.md](skills/nukang/profile.example.md):

- **Me**: name, language, role
- **Standing permissions**: the few actions Nukang may take without asking (can be empty)
- **Checks**: what `/nukang run` looks at (git, server health, tickets, inbox, …)
- **Thresholds and style**: when to warn you, how the briefing should look

## Safety

Nukang works in three levels:

| Level | Examples | Without your OK? |
|---|---|---|
| L0 read & report | logs, git status, memory | Yes |
| L1 prepare | drafts, analyses, proposals | Yes, never sent or installed |
| L2 act | send, commit, push, deploy, install a bot | **No**, unless it is in your standing permissions |

- Your transcripts and memory never leave your machine. `digest.py` only reads local files.
- Scheduled runs only read and report.
- Every bot Nukang builds gets the same guardrails.
- Keep `~/.nukang/` out of public repos.

## Use cases

Real setups, added one by one in [examples/](examples/):

- [ ] Product owner: inbox triage, ticket check, spec updates
- [ ] Solo developer: release flow, server health, dependency updates
- [ ] Ops: stock and capacity thresholds, daily report

## How it started

Nukang began as a personal skill used every day by a product owner who also builds and runs
an internal dashboard. In its first month it proposed 37 bots; more than 20 were built and are
still in use. This repo is the generic core of that skill.

## License

[MIT](LICENSE)
