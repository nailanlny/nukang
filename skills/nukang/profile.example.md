# Nukang profile

The installer copies this file to `~/.nukang/profile.md`, shared by every agent you use.
Edit that copy. It is yours: keep it out of any public repo, because it describes how you work.

## Me

- name: Alex                 # how Nukang addresses you
- language: English          # replies, reports, and briefings
- role: product owner who also ships a small internal dashboard

## Standing permissions (L2 steps allowed without asking, `/nukang run` only)

Keep this list short. Leave it empty to approve everything yourself.

- commit on the `develop` branch (no push)
- close informational (FYI) messages that need no action

## Checks for `/nukang run`

One line each: a name, then how to check. Nukang runs them read-only.

checks:
- git: in each repo below, `git status` and commits on develop not yet on main
  - repos: ~/code/my-dashboard
- production: `ssh my-server "pm2 jlist"`; report version and errors from the last 50 log lines
- tickets: open tickets assigned to me (tracker MCP, read only); flag overdue or due in 3 days
- inbox: unread team messages that need my answer
- memory: to-dos in memory that wait on a date or on me

## Thresholds

- disk usage on my-server above 80% → put it in "Needs your decision"

## Style

- briefing fits one phone screen
- every id comes with its meaning, e.g. "#42 (login bug)", never "#42" alone
- end with one status line, e.g. `Status: commit ✅ · deploy ❌ (waiting for OK)`
