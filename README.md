# Personal Routine Planner

**A plan, a reminder and a completed action are three different records.** This project shows how to connect them without turning a reminder into an invented result.

This showcase translates the author's documented personal workspace into a reusable architecture, generalized schema and working offline reference demo. The original design spans routines, training, resource inventories, nutrition, observations, tasks and business scheduling. Public examples use fictional study cards and maintenance actions.

## The problem it addresses

When plans, reference libraries, dated logs and calendars are disconnected, a small change can have the wrong reach. A one-day substitution can overwrite the recurring baseline. Retrying a calendar sync can produce duplicate reminders. A planned activity can look completed simply because it appears on a calendar.

## The solution

Keep standing intent, available resources, dated actions and confirmed outcomes separate. Resolve the appropriate domain before reading or changing a record. Deliver only eligible dated actions as a short checklist, with a stable source marker linking each event back to its source.

```mermaid
flowchart LR
    A[Standing plans] --> D[Dated actions and overrides]
    B[Resource libraries] --> D
    C[Confirmed past outcomes] --> R[Human review]
    R --> A
    D --> E[Scoped calendar reconciliation]
    E --> F[Phone friendly checklist]
    D --> G[Explicit completion confirmation]
    G --> C
    D --> H[Separate read only backup]
```

The diagram describes the broader design. The Python demo implements the plan/session split and an in-memory calendar reconciliation subset. It has no external connectors, automatic scheduler, AI calls or backup service.

| Situation | Behavior demonstrated here |
|---|---|
| Run the same sync twice | Existing source markers match; the retry adds no duplicate event. |
| A dated action changes | Its existing event updates in place, preserving its permitted calendar. |
| One session needs an exception | Its own details and history change; the baseline remains available to the next monthly build. |
| The recurring baseline changes | An explicit confirmation is required. |
| A date is known but no time is supplied | The event is all-day. A partial or invalid time blocks creation. |
| An action is cancelled | Preserve the event and prefix its title; do not delete it. |
| Completion is unknown | The source stays planned until explicitly confirmed. Missing outcome detail stays absent. |
| Several events match one source | Report ambiguity and leave the candidates unchanged. |

These are design goals and demonstrated behaviors, not measured productivity or health outcomes.

## One-minute demo

Use Python 3.10 or newer. No packages, accounts or credentials are required.

```sh
python -B demo.py
python -B -m unittest discover -s tests -v
```

The fictional scenario reports one created event, two updates and one source with missing information. A second pass reports zero creations and zero updates. It also shows a dated override, an unchanged standing plan and proposed dates for the following month. The JSON output is printed to the terminal; source files remain unchanged.

The example retains an existing practice event on the main calendar, creates an all-day checklist, preserves a cancellation and leaves an unrelated appointment alone. Completed entries and library records do not generate events.

## What the underlying design establishes

The November 28, 2026 source export reported **27 distinct logical sources and 363 properties across eight domains**. It documented **16 saved tasks with three enabled settings**: a monthly planning build, a daily calendar review and a weekly read-only backup. Saved settings establish configuration; they do not establish that a run succeeded. Public files omit original personal schedules, recipients, inventories, readings, photographs, full task prompts and physical connection identifiers.

[The coverage and limitations](docs/DESIGN.md) explain which ideas come from that design and which behaviors are newly implemented for this offline example. [The logical schema](schema/workspace.example.json) preserves generic property definitions and relation targets. It excludes rows and personal select options. Formula expressions and unavailable rollup targets remain `UNKNOWN`.

## Build your own

Start with [BUILD-WITH-AI.md](BUILD-WITH-AI.md) and [template.example.json](template.example.json). Choose your goals and permitted domains, provide your own plans and libraries, then test with synthetic records. The template file is a rebuild brief; it does not configure this demo. The demo reads [sample-data/scenario.json](sample-data/scenario.json).

For real use, implement and authorize separate database and calendar adapters. Bind physical destinations privately; validate formula expressions and view filters in the property editor. Select a local timezone, define which dated actions are eligible, approve any recipients separately and test repeat runs before enabling writes. External APIs, authentication, delivery, conflict detection against overlapping appointments, backup restore and deployment are outside this reference implementation.

## Safety rules

- Read a current plan and its resource library before proposing a dated action. Do not guess missing instructions, quantities, measurements or outcomes.
- A library entry, a device observation or a calendar event cannot confirm completion of a prescribed action.
- A date-specific exception and a lasting preference require different scopes. Preserve prior history.
- Only routed source records are eligible. Unrelated events stay unchanged. An unbound title/date/time fallback requires explicit `authorized: true` on the existing event.
- The offline route set is the entire permitted calendar scope. A production adapter must enforce the same scope and verify ownership of stored markers.
- Keep personal information, source documents and credentials out of the repository and out of shared calendar descriptions. Public examples have no attendees.

The sample does not choose exercises, treatments, products or doses and does not provide health guidance.

## Folder layout

```text
planner.py                       Pure reference functions
demo.py                          Offline fictional demonstration
sample-data/scenario.json        Synthetic actions, events and baseline
schema/workspace.example.json    Generalized logical property catalog
docs/DESIGN.md                   Coverage, evidence boundaries and rebuild caveats
BUILD-WITH-AI.md                 Provider neutral rebuild instructions
template.example.json           Fictional customization brief
tests/test_planner.py            Behavioral checks
LICENSE                         MIT license
```

Licensed under the [MIT License](LICENSE).
