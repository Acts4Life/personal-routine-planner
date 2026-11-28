# Design coverage and evidence boundaries

This public derivation was prepared from a November 28, 2026 documentation export and its companion logical schema. The export describes a source workspace and saved task configuration. It is not a live service audit. The original export is excluded from this repository because it also contains personal schedules, detailed preferences and unrelated reminders.

## What was created in the source system

The architecture uses an index to route requests to a domain, current plans to express intent, libraries to describe available resources and dated logs to record an action or confirmed result. Multiple dashboard views can point at the same underlying source; repeated view blocks are not additional databases.

| Source domain | Logical sources | Reusable purpose |
|---|---:|---|
| Training | 6 | Equipment and movement libraries, session and performance logs, a separate legacy archive and measurement-series metadata. |
| Health | 1 | Source-specific observations with measurement time, import time, device and units kept distinct. |
| Hair care | 3 | Product library, active plans and dated usage/results. |
| Facial skincare | 5 | Product library, routine definitions, dated sessions, progress checks and appointment records. |
| Body care | 2 | Resource library and dated log. |
| Nutrition | 5 | Verified reference items, consumption logs, summary chart inputs and separate planned/taken records. |
| Workspace | 1 | Requested actions and explicitly confirmed task completion. |
| Business | 4 | Client defaults, dated visits, worker records and expenses. |

The public [schema catalog](../schema/workspace.example.json) describes those 27 logical sources and 363 generic properties. It contains no rows, attachment contents, private select options, view definitions or destination identifiers. The schema is an adapted rebuild reference, not an exact export or an executable workspace installer. Each select field requires the new owner's options. A relation target is a logical key, not a physical database ID. The cleaning business architecture has its own companion showcase, `cleaning-operations-hub`.

The key cross-domain behavior is consistent: use verified instructions, read the active plan and available inventory, apply an exception on its intended dates, record actual use only after confirmation and preserve uncertainty. Resource variants and measurement series must remain distinguishable; a different machine or device does not inherit another variant's result history. A calendar checklist is a delivery surface, not an outcome ledger.

## What this repository implements

`planner.py` is a new, dependency-free reference implementation of selected rules. It is not exported production code and does not emulate every task prompt.

| Behavior | Offline implementation | Broader design boundary |
|---|---|---|
| Scoped dated edits | Copies a session, retains its previous values, sets an override flag. | Real persistence and authorization belong in an adapter. |
| Lasting plan changes | Refuses a baseline update without explicit confirmation. | No inference engine decides whether a request is lasting. |
| Following-month proposals | Expands operator-supplied weekdays; existing keyed rows survive retries. | No workout generation, progression calculations or treatment selection. The invocation date is operator controlled. |
| Calendar matching | Matches a source key across routed calendars, then explicitly authorized unbound title/date/time candidates. | The source design used a marker in event text. An adapter must persist and recover that marker reliably. |
| Calendar review window | Includes two prior days through 30 days ahead by default. | No timer or external query is installed. |
| Cancellation | Retains a matched event and marks its title/status. | A cancellation with no existing event creates nothing. |
| Resource availability | Accepts an exact available, unexpired key; otherwise returns no match. | No substitute recommendation, product compatibility or purchase logic. |
| Completion | Requires explicit confirmation; no inferred details. | Device imports and calendar delivery cannot make this call themselves. |
| Backup | Described as a separate read-only responsibility. | No backup/export/restore function is implemented here. |

All sample dates, schedules, libraries and actions were invented for the public demo. The source's actual personal schedule and regimen are excluded. The default demo timezone is UTC and the demo does not perform timezone conversion; production adapters need timezone-aware instants and daylight-saving checks. Overnight timed actions are rejected by the reference function; represent them explicitly in a future adapter.

## Configuration is different from verified operation

The export reports 16 saved tasks, three enabled. The enabled configurations describe next-month planning, calendar reconciliation and a read-only backup package. Copying a backup into another storage location was a manual step. This does not prove successful delivery or a tested restore.

Several import/check-in routines were disabled, including the device-data importer. Historical observations may still exist, but a disabled importer cannot be described as a live data feed. A production view should show the last successful import separately from each measurement timestamp. Missing values stay blank rather than zero. Overlapping device records require source-aware reconciliation; activity evidence alone never proves a particular planned session occurred.

Account-wide assistant configuration, builder instructions, private sources outside the accessible hubs, native database automation triggers/buttons and unrelated external integrations were not verified. The repository creates no automation and changes no task's enabled state.

## Rebuild caveats to resolve

1. **Formulas and rollups:** exact formula expressions were unavailable. Several rollup target property labels were also unavailable. `UNKNOWN` is intentional; identify the original target or design and test a replacement explicitly before treating totals as equivalent.
2. **View date drift:** some views with relative names such as Today or This Week used fixed dates, while one monthly view used a weekly filter. Recreate view filters intentionally for the new workspace; names alone do not establish their scope.
3. **Legacy labels:** session-day options predated the newer recurring plan. Keep the legacy archive separate and map current choices deliberately rather than treating old labels as an authoritative schedule.
4. **Planned-state mismatch:** the source Body Care log lacked a Planned status although the saved calendar routine accepted planned treatments. Resolve eligibility from explicit dated authorization or update a new schema deliberately; do not infer it from that status field.
5. **Optional days:** optional weekend activity did not establish blanket calendar eligibility. Require a dated action and an authorized route. The demo never adds an optional day that was absent from the supplied weekday list.
6. **Delivery and recovery:** live calendar execution, formula parity and restore into a fresh workspace were not tested in the export. This repo's tests establish only its offline behaviors.

## Acceptance examples for a connected rebuild

Use synthetic records and an isolated destination. A weekly exception must leave the baseline intact. A resource substitution must retain a distinct variant key. A skipped routine must remain skipped. An unavailable resource must remain unavailable. A date-only authorized action must become all-day. A second identical calendar pass must add no event. Two matching markers must stop the update and report ambiguity. A backup package should be restored into a disposable workspace and checked before claiming recoverability.
