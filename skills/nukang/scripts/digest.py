"""Summarize your agent's session history into a short digest for /nukang.

Usage: python -I digest.py [--source auto|claude|codex|antigravity] [--days 14] [--out FILE]

Sources (read only, nothing leaves the machine):
  claude       ~/.claude/projects/*/*.jsonl
  codex        $CODEX_HOME/sessions/**/rollout-*.jsonl  (CODEX_HOME defaults to ~/.codex)
  antigravity  ~/.gemini/antigravity/conversation_summaries.db
"auto" reads every source that exists and merges them.
"""
import argparse, collections, datetime as dt, json, os, re, sqlite3, sys, urllib.parse
from pathlib import Path

HOME = Path.home()
NOISE = re.compile(r"^<(command-|local-command|system-reminder|task-notification|bash-|environment_context|user_instructions)|^# AGENTS\.md")


class Digest:
    def __init__(self):
        self.tools, self.skills, self.shell, self.projects = (collections.Counter() for _ in range(4))
        self.sessions = []

    def prompt_ok(self, s):
        return s and not NOISE.match(s)

    def shell_cmd(self, cmd):
        cmd = re.sub(r"^cd [^&;]+(&&|;)\s*", "", (cmd or "").strip())
        head = " ".join(cmd.split()[:2])
        if head:
            self.shell[head] += 1

    def add(self, source, day, proj, title, prompts):
        if prompts:
            self.projects[f"{proj} [{source}]"] += 1
            self.sessions.append((day or "", source, proj, title or "-", prompts))


def short(s):
    return re.sub(r"\s+", " ", s)[:280]


def proj_from_path(p):
    p = (p or "").replace("\\", "/").rstrip("/")
    return "/".join(p.split("/")[-2:])[:40] or "-"


def recent(path, since):
    try:
        return dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc) >= since
    except OSError:
        return False


def read_lines(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:  # file vanished or is locked
        return []


# ---------- Claude Code ----------
def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") in ("text", "input_text"))


def claude(d, since):
    root = HOME / ".claude" / "projects"
    for f in root.glob("*/*.jsonl"):
        if not recent(f, since):
            continue
        title, prompts, day = None, [], None
        for line in read_lines(f):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("isSidechain"):
                continue
            t = e.get("type")
            if t == "ai-title":
                title = e.get("aiTitle") or e.get("title") or title
            msg = e.get("message") if isinstance(e.get("message"), dict) else {}
            if t == "user" and (e.get("origin") or {}).get("kind", "human") == "human":
                raw = text_of(msg.get("content"))
                s = raw.strip()
                if d.prompt_ok(s) and not e.get("isMeta"):
                    day = day or e.get("timestamp", "")[:10]
                    prompts.append(short(s))
                m = re.match(r"<command-name>/?([\w:-]+)", raw)
                if m:
                    d.skills["/" + m.group(1)] += 1
            if t == "assistant":
                for c in msg.get("content") or []:
                    if not isinstance(c, dict) or c.get("type") != "tool_use":
                        continue
                    name, inp = c.get("name", "?"), c.get("input") or {}
                    d.tools[name] += 1
                    if name == "Skill":
                        d.skills[inp.get("skill", "?")] += 1
                    if name in ("Bash", "PowerShell"):
                        d.shell_cmd(inp.get("command"))
        d.add("claude", day, "-".join(f.parent.name.split("-")[-3:])[:40], title, prompts)


# ---------- Codex ----------
def codex(d, since):
    root = Path(os.environ.get("CODEX_HOME") or HOME / ".codex") / "sessions"
    for f in root.rglob("rollout-*.jsonl"):
        if not recent(f, since):
            continue
        proj, prompts, day, seen = "-", [], None, set()
        for line in read_lines(f):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            p = e.get("payload") if isinstance(e.get("payload"), dict) else {}
            kind, ptype = e.get("type"), p.get("type")
            if kind == "session_meta":
                proj = proj_from_path(p.get("cwd"))
                day = day or (p.get("timestamp") or e.get("timestamp") or "")[:10]
            s = None
            if kind == "response_item" and ptype == "message" and p.get("role") == "user":
                s = text_of(p.get("content")).strip()
            elif kind == "event_msg" and ptype == "user_message":
                s = (p.get("message") or "").strip()
            if s and d.prompt_ok(s) and s not in seen:  # the same prompt is logged twice
                seen.add(s)
                day = day or (e.get("timestamp") or "")[:10]
                prompts.append(short(s))
            if kind == "response_item" and ptype in ("function_call", "custom_tool_call"):
                name = p.get("name", "?")
                d.tools[name] += 1
                if name in ("shell", "local_shell", "exec_command", "shell_command"):
                    try:
                        args = json.loads(p.get("arguments") or "{}")
                    except ValueError:
                        args = {}
                    cmd = args.get("command") or args.get("cmd")
                    if isinstance(cmd, list):  # ["bash", "-lc", "git status"]
                        cmd = cmd[-1] if len(cmd) >= 3 and cmd[1] in ("-lc", "-c") else " ".join(cmd)
                    d.shell_cmd(cmd)
        d.add("codex", day, proj, None, prompts)


# ---------- Antigravity ----------
def antigravity(d, since):
    db = HOME / ".gemini" / "antigravity" / "conversation_summaries.db"
    if not db.exists():
        return
    try:
        con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        meta = {r[0]: r[1:] for r in con.execute(
            "select conversation_id, title, last_modified_time, workspace_uris from conversation_summaries")}
        bodies = collections.defaultdict(list)
        for cid, idx, body in con.execute(
                "select conversation_id, chunk_index, user_body from conversations_fts where archived = 0 or archived is null"):
            if body:
                bodies[cid].append((idx, body))
    except sqlite3.Error as err:
        print(f"antigravity: cannot read ({err})", file=sys.stderr)
        return
    for cid, (title, modified, ws) in meta.items():
        day = str(modified or "")[:10]
        if day and day < since.date().isoformat():
            continue
        text = "\n".join(b for _, b in sorted(bodies.get(cid, [])))
        prompts = [short(s) for s in re.split(r"\n\s*\n", text) if d.prompt_ok(s.strip())]
        d.add("antigravity", day, proj_from_path(urllib.parse.unquote(str(ws or "").strip("[]\"' ").replace("file:///", ""))), title, prompts)


SOURCES = {"claude": claude, "codex": codex, "antigravity": antigravity}


def render(d, days):
    d.sessions.sort()
    w = [f"# Digest, last {days} days ({len(d.sessions)} sessions)\n"]
    w.append("## Projects: " + ", ".join(f"{k} ({v})" for k, v in d.projects.most_common()))
    w.append("## Tools: " + ", ".join(f"{k} {v}" for k, v in d.tools.most_common(20)))
    w.append("## Skills / slash commands: " + ", ".join(f"{k} {v}" for k, v in d.skills.most_common(25)))
    w.append("## Top shell commands: " + "; ".join(f"`{k}` {v}" for k, v in d.shell.most_common(40)))
    w.append("\n## Sessions")
    for day, src, proj, title, prompts in d.sessions:
        w.append(f"\n### {day} | {src} | {proj} | {title}")
        w.extend(f"- {p}" for p in prompts[:15])
        if len(prompts) > 15:
            w.append(f"- (+{len(prompts) - 15} more prompts)")
    return "\n".join(w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="auto", choices=["auto", *SOURCES])
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--out")
    a = ap.parse_args()
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)
    d = Digest()
    for name, fn in SOURCES.items():
        if a.source in ("auto", name):
            fn(d, since)
    text = render(d, a.days)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"written: {a.out} ({len(d.sessions)} sessions, {len(text)} chars)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
