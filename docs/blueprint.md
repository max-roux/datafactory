# The data factory blueprint

## Three layers

1. **Value streams: what gets built, in which order.** Each stream starts from a
   trigger and ends at an outcome:

   | Stream | Trigger | Outcome |
   |---|---|---|
   | New data product | New question or new source | Trusted metrics in use |
   | Change to a product | New field, metric or rule | Change is live and nothing downstream broke |
   | Incident | Failed run, wrong or stale number | Data is right again and the root cause is fixed |
   | Ad hoc analysis | A stakeholder question | An answer and a decision |
   | Migration | A tool or platform change | Consumers have moved and the old system is off |

2. **Stations: the work.** Each brick of the functional map below is done by one of:
   - **a skill**, for judgement work such as designing a model or writing a pipeline
   - **a script**, for rule-based checks such as contract checks, dbt tests and row counts
   - **a human gate**, for decisions such as approving the spec, signing off metric
     definitions, approving a prod release or reviewing the PR

3. **Standards: what makes stations composable.** Each output has a fixed format
   (spec, contract, run record), there are tool conventions, and gates are defined in
   `factory.toml`.

## Functional map (level 1 phase → level 2 bricks → output)

| Phase | Bricks | Output handed on |
|---|---|---|
| 1 Specify | questions & KPIs · domain model · data contract · conceptual model · tests first | spec + tickets |
| 2 Discover | existing assets · source docs · profiling · access review · load pattern | source plan |
| 3 Ingest | connectors · incremental / CDC · schema contracts · secrets & auth · raw validation | validated raw tables |
| 4 Transform | staging · business rules · marts · tests & docs · dev to prod | gold layer |
| 5 Serve | semantic layer · metrics · BI datasets · data products · AI agents | trusted metrics |
| 6 Analyse | dashboards · ad hoc SQL · asking questions in plain English · forecasting & ML · decisions | answers + new questions |

Some concerns run across every phase: orchestration, data quality, git and CI/CD,
governance and security, and cost. They become **hooks and CI checks**, not skills.

## When a level-3 task becomes a skill

A task is the right size for a skill when it:

- takes one defined input and produces one defined output
- has a pass/fail check that says it's done
- fits in one agent session

If a task is mostly rules, make it a script. If it's a decision, make it a gate.

## Run records

Every station run writes `runs/<branch>/<timestamp>-<station>.json`
(schema: `docs/standards/run-record.schema.json`). The record carries a
**fingerprint** of the working tree: HEAD, the uncommitted diff and any untracked
files. A gate opens only when the records match the code that's about to ship.

## Metrics, from the records

- **Pass rate per station:** how often the station passes.
- **First-time pass rate:** the share of branches whose first attempt passed. This is
  the rework indicator.
- **Lead time per branch:** time from the first record to the last.
- **Runs by Claude vs people:** how much of the work is delegated.

Use them to retire gates that are always approved and to pick the next skill to
improve.

## Rollout order

1. Get one line working end to end: change to a product, in one repo.
2. Turn the checks you repeat into scripts and gates. Turn the work you repeat into
   skills.
3. Add triggers: a ticket starts a change request, and an Airflow failure callback
   starts an incident on a fresh branch.
4. Copy the pattern to the next stream.
