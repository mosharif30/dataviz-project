"""
export_transcript.py
Convert a Claude Code session file (~/.claude/projects/<project>/<session-id>.jsonl)
into a readable Markdown transcript for ai-conversations/ (one file per conversation, as stated in Exercise 1).

What is kept, in order and with timestamps (UTC):
  - every message written by the student (verbatim)
  - every visible reply written by Claude (verbatim)
  - every tool call Claude made (shell commands, files written or edited) with its full input
  - every tool result (the output Claude saw), cut at MAX_RESULT characters with a note

What is left out, and why:
  - <system-reminder> blocks and harness metadata: context injected by the software,
    not part of the conversation; it includes the student's e-mail address.
  - Claude's internal reasoning: not stored in readable form in the session file.
Home-directory paths are shortened to "~".

Usage (from the repository root):
    python scripts/export_transcript.py <session.jsonl> ai-conversations/<name>.md
"""

import json
import re
import sys
from pathlib import Path

MAX_RESULT = 4000
HOME = str(Path.home())
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def clean(text: str) -> str:
    text = REMINDER.sub("", text).replace(HOME, "~")
    return EMAIL.sub(lambda m: m[0] if m[0].endswith(("anthropic.com", "unimib.it")) else "[email removed]", text).strip()


def fence(text: str, lang: str = "") -> str:
    ticks = "````" if "```" in text else "```"
    return f"{ticks}{lang}\n{text}\n{ticks}"


def result_text(content) -> str:
    if isinstance(content, str):
        return content
    parts = []
    for b in content or []:
        if b.get("type") == "text":
            parts.append(b["text"])
        else:
            parts.append(f"[{b.get('type')} content not exported]")
    return "\n".join(parts)


def main(src: str, dst: str) -> None:
    out = [
        "# Claude Code session transcript",
        "",
        f"- Session file: `{Path(src).name}`",
        "- Exported with `scripts/export_transcript.py` (see its docstring for what is kept and left out).",
        "- Tool: Claude Code (CLI) · Model: Claude Opus 5.5 (`claude-opus-5-5`)",
        "",
    ]
    for line in open(src, encoding="utf-8"):
        o = json.loads(line)
        kind = o.get("type")
        if kind not in ("user", "assistant") or o.get("isMeta"):
            continue
        ts = (o.get("timestamp") or "")[:19].replace("T", " ")
        content = o["message"].get("content")
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content

        for b in blocks:
            t = b.get("type")
            if t == "text" and b.get("text", "").strip():
                text = clean(b["text"])
                if not text:
                    continue
                who = "Student" if kind == "user" else "Claude"
                out += [f"## {who} · {ts} UTC", "", text, ""]
            elif t == "tool_use":
                inp = {k: (clean(v) if isinstance(v, str) else v) for k, v in b["input"].items()}
                out += [f"### Claude → tool `{b['name']}` · {ts} UTC", ""]
                if b["name"] == "Bash":
                    if inp.get("description"):
                        out += [f"*{inp['description']}*", ""]
                    out += [fence(inp.get("command", ""), "bash"), ""]
                elif b["name"] == "Write":
                    out += [f"File: `{inp.get('file_path')}`", "", fence(inp.get("content", "")), ""]
                else:
                    out += [fence(json.dumps(inp, indent=2, ensure_ascii=False), "json"), ""]
            elif t == "tool_result":
                text = clean(result_text(b.get("content")))
                note = ""
                if len(text) > MAX_RESULT:
                    note = f"\n[... output cut: {len(text) - MAX_RESULT:,} more characters ...]"
                    text = text[:MAX_RESULT]
                out += ["**Tool output:**", "", fence(text + note), ""]

    Path(dst).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
