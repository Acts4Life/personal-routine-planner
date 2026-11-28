# Build this pattern with your preferred AI

Use this brief with ChatGPT, Codex, Claude or another development assistant. Choose the provider separately from the example brand. No model is required to run the included demo.

## Inputs to gather

- The new owner's goals, permitted domains and explicit authorization boundaries.
- Standing plans, user-selected days, available resources and variants, and the distinction between a dated exception and a lasting change.
- Logical source definitions, user-selected select options, confirmed formula expressions and rollup targets.
- Intended calendars, timezone and allowed event recipients, supplied privately at integration time.
- A small synthetic scenario covering an ordinary action, an override, a cancellation, missing information and a retry.
- Expected backup scope, secure storage destination and a disposable restore target.

## Rebuild prompt

> Build a personal planning system that keeps standing plans, resource libraries, dated actions and confirmed outcomes separate. Use this repository's generalized schema as a starting point, not as an exact production export. Populate only information the new owner supplies. Leave absent facts unknown. Ask for confirmation before lasting changes. One-session edits must stay on the selected dates and retain previous values. Only explicit planned/scheduled actions may create calendar checklists. Use stable source markers and search permitted destinations before creating an event. An existing authorized event may remain in its current permitted calendar. Refuse ambiguous matches, preserve cancellations and leave unrelated events unchanged. Calendar presence and device observations must never confirm a planned action. Keep backup read-only and test recovery separately. First implement pure offline functions and synthetic acceptance cases. Add external adapters only after the owner supplies destinations and authorizes the connection. Never place personal records, credentials, source documents, actual recipients or private identifiers in the repository.

## Build steps

1. Read `docs/DESIGN.md` and choose the subset the new owner needs. Preserve design limitations instead of claiming missing integrations already exist.
2. Copy `template.example.json` into a local private customization brief. Supply branding, services, chosen schedules/timezone and AI provider/model. The current Python demo does not read this file.
3. Review `schema/workspace.example.json`. Create plain properties first, then bind logical relations. Define new-owner select options. Reconcile formulas and rollup targets marked `UNKNOWN`; do not guess that they match a prior workspace.
4. Create deliberate dashboard views with tested relative-date filters. Keep legacy sources separately named. Align planned-state options with authorized calendar eligibility.
5. Adapt the offline functions and synthetic scenario. Define an explicit baseline and exact resource variants. A generated next-month row is a proposal until reviewed; it is never a result.
6. Run the tests. Add only behavior-driven checks needed for your changes. Inspect the demonstration's first run and retry.
7. If connected operation is required, implement database/calendar adapters, authenticated destination checks and timezone-aware timestamps. Configure secrets outside the repo and never include their values in logs. Independently authorize recipients.
8. Run against an isolated destination. Verify source markers, ambiguity handling, cancellations, unrelated events and missing-data reporting. Test recovery separately before enabling an unattended schedule.

## Use this for another company

Copy `template.example.json`, replace the fictional company/brand/services/schedules and choose an AI provider and model. A training studio could adapt the plan/library/session pattern to its own user-supplied checklists; another business could use it for recurring staff procedures. Treat each operator's records and recipients as private. Adapt the config and run the tests before adding connectors.

The company, brand, services, schedules, AI fields and logical calendars in `template.example.json` are **documentation inputs for a rebuild**. They are not runtime settings. `demo.py` reads only `sample-data/scenario.json`, whose `today`, `routes`, `items`, `events` and `baseline` keys are consumed by the reference functions. The schema catalog is read by a person or future installer; the demo does not provision it. Provider selection does not change the branding, and this implementation never calls a provider.

## Acceptance checks

- A second identical sync creates and changes nothing.
- A permitted existing event is updated in place, while an unrelated event survives unchanged.
- Ambiguous source markers stop the affected update.
- Completed, skipped and library-only entries cannot create events.
- Cancelled events remain present and are not repeatedly prefixed.
- A date without a time creates an all-day action; partial or invalid times block it.
- A dated exception leaves the recurring plan intact; a lasting plan edit needs confirmation.
- Next-month generation handles leap years and year rollover, preserves keyed exceptions and never invents actual results.
- Missing outcome detail stays missing and completion requires a confirmation.
- A disabled importer is labeled disabled; no live-delivery or restore claim is made without testing it.
