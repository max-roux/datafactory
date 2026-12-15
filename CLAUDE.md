# data-factory

The plugin lives in `plugins/data-factory/`. Skills sit in
`skills/<n>-<group>/<name>/SKILL.md`, one folder per function group.
`tests/test_skills.py` checks every rule below; run it after any skill change.

## Skills

- **Names** are short and say what the skill does. They follow mattpocock's patterns:
  `<verb>-me` for a skill a person types (`spec-me`), `to-<thing>` for turning one thing
  into another (`to-contract`), `-ing` for a discipline (`diagnosing-models`), or a plain
  word (`ontology`). The folder gives the group, so there's no group prefix. Never reuse a
  name from a dependency (`mattpocock-skills`, `data`).
- **Folder and `name:`** always match.
- **Who starts it.** A skill only a person should start sets
  `disable-model-invocation: true` and has a one-line description for a person browsing
  the `/` menu, with no "Use when". Every other skill's description says what it does,
  then "Use when/for/after …" so Claude picks it at the right moment.
- **Calling another skill.** Write "Call the Skill tool with `<name>`", one call per
  skill ("Call the Skill tool twice, for `a` and then `b`"). Never call a skill only a
  person can start: tell the person to run `/<plugin>:<name>` instead.
- **Wrappers** call the dependency's skill and add only the factory's steps. Don't copy
  text from another plugin's skills.

## When you add, rename or remove a skill

1. Folder and `name:` match.
2. The group folder is listed under `"skills"` in `plugin.json`.
3. The skill is in the README skills table.
4. The router (`7-platform/ask-factory`) names it, or stops naming it.
5. Run the tests and `claude plugin validate plugins/data-factory`.
