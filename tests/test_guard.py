"""Tests for the data-factory guard hook, run against real temporary git repos."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

GUARD = Path(__file__).resolve().parents[1] / "plugins" / "data-factory" / "scripts" / "factory_guard.py"

GATES = """
[[gates]]
name = "prod dbt run"
pattern = 'dbt\\s+(build|run)\\b.*--target[ =]+prod'
requires = ["transform-dev"]
"""


def run_guard(mode: str, payload: dict, project: Path) -> dict | None:
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(project)}
    out = subprocess.run(
        [sys.executable, str(GUARD), mode], input=json.dumps(payload), capture_output=True, text=True, env=env, check=True
    ).stdout.strip()
    return json.loads(out) if out else None


def denied(result: dict | None) -> bool:
    return bool(result) and result["hookSpecificOutput"]["permissionDecision"] == "deny"


def bash(cmd: str) -> dict:
    return {"tool_name": "Bash", "tool_input": {"command": cmd}}


def write(path: str, content: str) -> dict:
    return {"tool_name": "Write", "tool_input": {"file_path": path, "content": content}}


def repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    (tmp_path / "factory.toml").write_text(GATES)
    subprocess.run(["git", "add", "-A"], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init"], cwd=tmp_path, check=True)
    return tmp_path


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True).stdout


def fingerprint(root: Path) -> str:
    h = hashlib.sha256()
    h.update(git(root, "rev-parse", "HEAD").strip().encode())
    h.update(git(root, "diff", "HEAD", "--binary").encode())
    for rel in sorted(git(root, "ls-files", "--others", "--exclude-standard").splitlines()):
        if rel.startswith("runs/"):
            continue
        h.update(rel.encode())
        h.update((root / rel).read_bytes())
    return h.hexdigest()


def add_record(root: Path, station: str, status: str = "passed") -> None:
    d = root / "runs" / "main"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{station}.json").write_text(json.dumps({"station": station, "status": status, "fingerprint": fingerprint(root)}))


# ------------------------------------------------------------------ git safety
def test_blocks_push_to_main(tmp_path):
    assert denied(run_guard("pre-bash", bash("git push origin main"), repo(tmp_path)))


def test_blocks_force_push(tmp_path):
    assert denied(run_guard("pre-bash", bash("git push --force origin feat/x"), repo(tmp_path)))


def test_blocks_reset_hard(tmp_path):
    assert denied(run_guard("pre-bash", bash("git reset --hard HEAD~1"), repo(tmp_path)))


def test_allows_push_feature_branch(tmp_path):
    assert run_guard("pre-bash", bash("git push -u origin feat/orders"), repo(tmp_path)) is None


# ------------------------------------------------------------------ secrets
def test_blocks_commit_with_secret(tmp_path):
    root = repo(tmp_path)
    (root / "conn.py").write_text('password = "S3cretValue99"\n')
    subprocess.run(["git", "add", "conn.py"], cwd=root, check=True)
    assert denied(run_guard("pre-bash", bash("git commit -m 'add conn'"), root))


def test_allows_commit_with_placeholder(tmp_path):
    root = repo(tmp_path)
    (root / "example.toml").write_text('password = "<fill-me>"\n')
    subprocess.run(["git", "add", "example.toml"], cwd=root, check=True)
    assert run_guard("pre-bash", bash("git commit -m 'template'"), root) is None


def test_blocks_staged_secrets_file(tmp_path):
    root = repo(tmp_path)
    (root / ".dlt").mkdir()
    (root / ".dlt" / "secrets.toml").write_text("x = 1\n")
    subprocess.run(["git", "add", "-f", ".dlt/secrets.toml"], cwd=root, check=True)
    assert denied(run_guard("pre-bash", bash("git commit -m oops"), root))


def test_blocks_writing_secrets_file(tmp_path):
    assert denied(run_guard("pre-write", write(".dlt/secrets.toml", "a = 1"), repo(tmp_path)))


def test_blocks_shell_redirect_into_env(tmp_path):
    assert denied(run_guard("pre-bash", bash("echo TOKEN=abc > .env"), repo(tmp_path)))


def test_blocks_secret_in_content(tmp_path):
    key = "-----BEGIN PRIVATE KEY-----\nabc\n-----END PRIVATE KEY-----"
    assert denied(run_guard("pre-write", write("keys/k.pem", key), repo(tmp_path)))


def test_allows_normal_write(tmp_path):
    assert run_guard("pre-write", write("models/a.sql", "select 1"), repo(tmp_path)) is None


def test_blocks_hand_written_run_record(tmp_path):
    assert denied(run_guard("pre-write", write("runs/main/x.json", "{}"), repo(tmp_path)))


# ------------------------------------------------------------------ station gates
def test_gate_blocks_without_record(tmp_path):
    assert denied(run_guard("pre-bash", bash("dbt build --target prod"), repo(tmp_path)))


def test_gate_allows_with_passing_record(tmp_path):
    root = repo(tmp_path)
    add_record(root, "transform-dev")
    assert run_guard("pre-bash", bash("dbt build --project-dir dbt --target prod"), root) is None


def test_gate_blocks_after_code_changes(tmp_path):
    root = repo(tmp_path)
    add_record(root, "transform-dev")
    (root / "model.sql").write_text("select 2")
    assert denied(run_guard("pre-bash", bash("dbt build --target prod"), root))


def test_gate_blocks_failed_record(tmp_path):
    root = repo(tmp_path)
    add_record(root, "transform-dev", status="failed")
    assert denied(run_guard("pre-bash", bash("dbt build --target prod"), root))


def test_dev_runs_are_not_gated(tmp_path):
    assert run_guard("pre-bash", bash("dbt build --target dev"), repo(tmp_path)) is None
