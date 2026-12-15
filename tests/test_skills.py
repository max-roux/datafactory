"""Checks the skill rules in CLAUDE.md so the manifest, README and router never drift."""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "data-factory"
SKILLS = PLUGIN / "skills"
ROUTER = "ask-factory"
EXTERNAL = re.compile(r"^(mattpocock-skills|data):[a-z0-9-]+$|^developing-with-streamlit$")
EXTERNAL_PERSON_ONLY = {"mattpocock-skills:to-tickets"}
DEPENDENCY_NAMES = {
    "grilling", "grill-me", "grill-with-docs", "domain-modeling", "tdd", "to-tickets", "to-spec",
    "analyze", "explore-data", "build-dashboard", "validate-data", "write-query", "sql-queries",
}
TRIGGER = re.compile(r"\bUse (when|for|after|before|at|in|whenever)\b")
CALL = re.compile(r"[Cc]all(?:ing)?\s+the\s+Skill\s+tool\s+(?:with|twice,\s+for)\s+((?:[^.`]|`[^`]*`)*)")


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, f"{path}: no frontmatter block"
    data = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(": ")
        assert sep, f"{path}: frontmatter line is not 'key: value': {line!r}"
        if value.startswith('"'):
            assert value.endswith('"'), f"{path}: unterminated quoted {key}"
            value = json.loads(value)
        else:
            assert ": " not in value and not value.startswith(("'", "[", "{", "&", "*", "!", "|", ">", "%", "@", "`")), (
                f"{path}: quote the {key} value, it would not parse as plain YAML"
            )
        data[key] = value
    return data


def skill_files() -> list[Path]:
    return sorted(SKILLS.glob("*/*/SKILL.md"))


SKILL_META = {p.parent.name: (p, frontmatter(p)) for p in skill_files()}
PERSON_ONLY = {n for n, (_, fm) in SKILL_META.items() if fm.get("disable-model-invocation") == "true"}


@pytest.mark.parametrize("path", skill_files(), ids=lambda p: p.parent.name)
def test_frontmatter(path):
    fm = frontmatter(path)
    assert fm.get("name") == path.parent.name, "folder and name: must match"
    assert fm.get("description", "").strip(), "description is missing"
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", fm["name"]), "name must be lowercase-hyphenated"
    assert fm["name"] not in DEPENDENCY_NAMES, "name reuses a dependency's skill name"
    assert not re.match(r"(specify|discover|ingest|transform|serve|analyse|platform)-", fm["name"]), "no group prefix"


@pytest.mark.parametrize("name", sorted(SKILL_META))
def test_description_matches_who_starts_it(name):
    desc = SKILL_META[name][1]["description"]
    if name in PERSON_ONLY:
        assert not TRIGGER.search(desc), "a person-only skill's description is a one-line summary, no 'Use when'"
    else:
        assert TRIGGER.search(desc), "Claude-invoked skill needs 'Use when/for/after ...' in its description"


def test_names_are_unique():
    names = [p.parent.name for p in skill_files()]
    assert len(names) == len(set(names))


def test_plugin_json_lists_exactly_the_group_folders():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    listed = {Path(p.rstrip("/")).name for p in manifest["skills"]}
    on_disk = {d.name for d in SKILLS.iterdir() if d.is_dir() and any(d.glob("*/SKILL.md"))}
    assert listed == on_disk


def test_readme_table_lists_every_skill():
    readme = (ROOT / "README.md").read_text()
    table = "\n".join(line for line in readme.splitlines() if re.match(r"\| \w+ \(`skills/\d-", line))
    in_table = set(re.findall(r"`([a-z0-9-]+)`", table))
    assert in_table == set(SKILL_META), f"missing: {set(SKILL_META) - in_table}, stale: {in_table - set(SKILL_META)}"


def test_router_names_every_skill():
    router = SKILL_META[ROUTER][0].read_text()
    named = set(re.findall(r"`([a-z0-9-]+)`", router))
    missing = set(SKILL_META) - {ROUTER} - named
    assert not missing, f"router does not mention {sorted(missing)}"


@pytest.mark.parametrize("name", sorted(SKILL_META))
def test_skill_tool_calls_resolve(name):
    body = SKILL_META[name][0].read_text()
    for m in CALL.finditer(body):
        for target in re.findall(r"`([a-z0-9:-]+)`", m.group(1)):
            if target in {"transform-dev"}:
                continue
            assert target in SKILL_META or EXTERNAL.match(target), f"calls unknown skill {target}"
            assert target not in PERSON_ONLY | EXTERNAL_PERSON_ONLY, f"calls {target}, which only a person can start"


@pytest.mark.parametrize("name", sorted(SKILL_META))
def test_no_old_style_handoffs(name):
    body = SKILL_META[name][0].read_text()
    assert not re.search(r"\b(Run|Follow|hand off to|Hand off to) `[a-z0-9:-]+`", body), (
        "write 'Call the Skill tool with `<name>`'"
    )
