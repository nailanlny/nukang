"""Summarize Claude Code transcripts into a short digest for /nukang.

Usage: python -I digest.py [--days 14] [--out FILE] [--root DIR]

Reads only ~/.claude/projects/*/*.jsonl (main sessions, not subagents).
Nothing leaves the machine: the digest is written locally.
"""
import argparse, collections, datetime as dt, json, re, sys
from pathlib import Path

NOISE = re.compile(r"^<(command-|local-command|system-reminder|task-notification|bash-)")


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(
        c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text"
    )


def project_name(folder):
    # Folder names look like "c--Users-me-code-my-app"; keep the tail.
    return "-".join(folder.split("-")[-3:])[:40]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--out")
    ap.add_argument("--root", default=str(Path.home() / ".claude" / "projects"))
    a = ap.parse_args()
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)

    tools, skills, shell_heads, projects = (collections.Counter() for _ in range(4))
    sessions = []
    for f in Path(a.root).glob("*/*.jsonl"):
        try:  # a file can vanish or be locked mid-run; skip it
            if dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc) < since:
                continue
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        proj = project_name(f.parent.name)
        title, prompts, first_ts = None, [], None
        for line in lines:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("isSidechain"):
                continue
            t = d.get("type")
            if t == "ai-title":
                title = d.get("aiTitle") or d.get("title") or title
            msg = d.get("message") if isinstance(d.get("message"), dict) else {}
            if t == "user" and (d.get("origin") or {}).get("kind", "human") == "human":
                s = text_of(msg.get("content")).strip()
                if s and not NOISE.match(s) and not d.get("isMeta"):
                    first_ts = first_ts or d.get("timestamp", "")[:10]
                    prompts.append(re.sub(r"\s+", " ", s)[:280])
                m = re.match(r"<command-name>/?([\w:-]+)", text_of(msg.get("content")))
                if m:
                    skills["/" + m.group(1)] += 1
            if t == "assistant":
                for c in msg.get("content") or []:
                    if not isinstance(c, dict) or c.get("type") != "tool_use":
                        continue
                    name, inp = c.get("name", "?"), c.get("input") or {}
                    tools[name] += 1
                    if name == "Skill":
                        skills[inp.get("skill", "?")] += 1
                    if name in ("Bash", "PowerShell"):
                        cmd = re.sub(r"^cd [^&;]+(&&|;)\s*", "", (inp.get("command") or "").strip())
                        head = " ".join(cmd.split()[:2])
                        if head:
                            shell_heads[head] += 1
        if prompts:
            projects[proj] += 1
            sessions.append((first_ts or "", proj, title or "-", prompts))

    sessions.sort()
    w = [f"# Digest, last {a.days} days ({len(sessions)} sessions)\n"]
    w.append("## Projects: " + ", ".join(f"{k} ({v})" for k, v in projects.most_common()))
    w.append("## Tools: " + ", ".join(f"{k} {v}" for k, v in tools.most_common(20)))
    w.append("## Skills / slash commands: " + ", ".join(f"{k} {v}" for k, v in skills.most_common(25)))
    w.append("## Top shell commands: " + "; ".join(f"`{k}` {v}" for k, v in shell_heads.most_common(40)))
    w.append("\n## Sessions")
    for ts, proj, title, prompts in sessions:
        w.append(f"\n### {ts} | {proj} | {title}")
        w.extend(f"- {p}" for p in prompts[:15])
        if len(prompts) > 15:
            w.append(f"- (+{len(prompts) - 15} more prompts)")
    text = "\n".join(w)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"written: {a.out} ({len(text)} chars)")
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(text)


if __name__ == "__main__":
    main()
