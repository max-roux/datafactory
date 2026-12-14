"""Data factory guard: Claude Code PreToolUse hook.

Reads the hook payload on stdin and denies tool calls that break the
factory's control rules:

* git safety      - no push to main/master, no force push, no reset --hard,
                    no clean -f, no branch -D
* secret scan     - no commit whose staged diff contains a secret, and no
                    Write/Edit that puts a secret in a file
* protected files - Claude never writes .dlt/secrets.toml, .env or run records
* station gates   - a command that matches a gate in factory.toml needs a
                    passing run record for the current working tree

Stdlib only (Python 3.11+), so it runs on a locked-down Windows laptop.
Exit 0 with a JSON "deny" decision blocks the call; exit 0 with no output
lets the normal permission flow decide.

Usage (from hooks.json):  python factory_guard.py pre-bash | pre-write
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11
    tomllib = None

# --------------------------------------------------------------------------
# Secret patterns. Kept conservative: a false positive costs one retry,
# a false negative can leak a credential.
# --------------------------------------------------------------------------
SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    (
        "password/token literal",
        re.compile(
            r"""(?ix)
            \b(password|passwd|pwd|secret|token|api_key|apikey|private_key_passphrase)\b
            \s*[:=]\s*
            ["']([^"'\s]{6,})["']
            """
        ),
    ),
]
# Values that are clearly placeholders, not secrets.
PLACEHOLDER = re.compile(
    r"(?i)(fill[-_ ]?me|<[^>]*>|\$\{|\{\{|env_var|changeme|example|placeholder|xxx+|\*{3,}|dummy|your[-_])"
)

PROTECTED_FILES = [
    re.compile(r"(^|[\\/])\.dlt[\\/]secrets\.toml$"),
    re.compile(r"(^|[\\/])\.env(\.[\w-]+)?$"),
]
RUN_RECORDS = re.compile(r"(^|[\\/])runs[\\/].+\.json$")
# A shell command that writes into a secrets file (redirect, tee, cp, mv, PowerShell).
WRITES_SECRETS_FILE = re.compile(
    r"(>>?|\btee\b|\bcp\b|\bmv\b|\bcopy\b|Set-Content|Add-Content|Out-File)[^|;&]*"
    r"(\.dlt[\\/]secrets\.toml|(^|[\s\\/'\"])\.env(\.[\w-]+)?(\s|$|['\"]))"
)

GIT_RULES = [
    (re.compile(r"\bgit\s+push\b.*(\s--force\b|\s-f\b|\s--force-with-lease\b)"), "force push"),
    (re.compile(r"\bgit\s+push\b(?:\s+\S+)?\s+(?:\S+:)?(main|master)\b"), "push to main/master"),
    (re.compile(r"\bgit\s+reset\s+--hard\b"), "git reset --hard"),
    (re.compile(r"\bgit\s+clean\s+-[a-z]*f"), "git clean -f"),
    (re.compile(r"\bgit\s+branch\s+-D\b"), "git branch -D"),
]


def deny(reason: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            }
        )
    )
    sys.exit(0)


def project_dir(payload: dict) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd())


def git(root: Path, *args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, check=False, timeout=20
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


# --------------------------------------------------------------------------
# Secret scanning
# --------------------------------------------------------------------------
def find_secrets(text: str) -> list[str]:
    hits = []
    for name, pattern in SECRET_PATTERNS:
        for m in pattern.finditer(text):
            value = m.group(m.lastindex) if m.lastindex else m.group(0)
            if PLACEHOLDER.search(value) or PLACEHOLDER.search(m.group(0)):
                continue
            hits.append(name)
    return sorted(set(hits))


def added_lines(diff: str) -> str:
    return "\n".join(
        line[1:] for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")
    )


# --------------------------------------------------------------------------
# Working-tree fingerprint: must match tools/factory.py exactly.
# --------------------------------------------------------------------------
def fingerprint(root: Path) -> str:
    h = hashlib.sha256()
    h.update(git(root, "rev-parse", "HEAD").strip().encode())
    h.update(git(root, "diff", "HEAD", "--binary").encode())
    for rel in sorted(git(root, "ls-files", "--others", "--exclude-standard").splitlines()):
        if RUN_RECORDS.search(rel):
            continue
        p = root / rel
        h.update(rel.encode())
        try:
            h.update(p.read_bytes())
        except OSError:
            pass
    return h.hexdigest()


def load_config(root: Path) -> dict:
    cfg = root / "factory.toml"
    if not cfg.exists() or tomllib is None:
        return {}
    try:
        return tomllib.loads(cfg.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def passing_stations(root: Path, fp: str) -> set[str]:
    runs = root / "runs"
    ok = set()
    if not runs.is_dir():
        return ok
    for f in runs.rglob("*.json"):
        try:
            rec = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if rec.get("status") == "passed" and rec.get("fingerprint") == fp:
            ok.add(rec.get("station"))
    return ok


# --------------------------------------------------------------------------
# Handlers
# --------------------------------------------------------------------------
def pre_bash(payload: dict) -> None:
    cmd = (payload.get("tool_input") or {}).get("command", "") or ""
    root = project_dir(payload)

    for pattern, label in GIT_RULES:
        if pattern.search(cmd):
            deny(f"Blocked by data-factory guard: {label}. Ask the user to do this themselves if it is really needed.")

    if WRITES_SECRETS_FILE.search(cmd):
        deny("Blocked: Claude never writes secrets files. The user fills .dlt/secrets.toml or .env themselves.")

    if re.search(r"\bgit\s+commit\b", cmd):
        staged = git(root, "diff", "--cached", "--no-color", "-U0")
        hits = find_secrets(added_lines(staged))
        names = git(root, "diff", "--cached", "--name-only").splitlines()
        bad_files = [n for n in names if any(p.search(n) for p in PROTECTED_FILES)]
        if bad_files:
            deny(f"Blocked commit: secrets file staged ({', '.join(bad_files)}). Unstage it and check .gitignore.")
        if hits:
            deny(f"Blocked commit: staged changes look like they contain a secret ({', '.join(hits)}). Remove it, then commit.")

    cfg = load_config(root)
    gates = cfg.get("gates", [])
    matched = [g for g in gates if re.search(g.get("pattern", r"$^"), cmd)]
    if matched:
        fp = fingerprint(root)
        have = passing_stations(root, fp)
        for gate in matched:
            missing = [s for s in gate.get("requires", []) if s not in have]
            if missing:
                stations = " ".join(missing)
                deny(
                    f"Blocked by station gate '{gate.get('name', gate.get('pattern'))}': no passing run record "
                    f"for {', '.join(missing)} on the current working tree. Run "
                    f"`uv run python tools/factory.py run {stations}` first; if it fails, fix the cause."
                )


def pre_write(payload: dict) -> None:
    ti = payload.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if any(p.search(path) for p in PROTECTED_FILES):
        deny("Blocked: Claude never writes secrets files. Write the .example template and let the user fill the real file.")
    if RUN_RECORDS.search(path):
        deny("Blocked: run records are written only by tools/factory.py, never by hand.")
    text = "\n".join(str(ti.get(k, "")) for k in ("content", "new_string", "new_source"))
    for edit in ti.get("edits", []) or []:
        text += "\n" + str(edit.get("new_string", ""))
    hits = find_secrets(text)
    if hits:
        deny(f"Blocked: the new content looks like it contains a secret ({', '.join(hits)}). Use a placeholder or an env var.")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        deny("data-factory guard could not read its input.")
        return
    if mode == "pre-bash":
        pre_bash(payload)
    elif mode == "pre-write":
        pre_write(payload)
    sys.exit(0)


if __name__ == "__main__":
    main()
