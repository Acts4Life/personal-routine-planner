from copy import deepcopy
import json
from pathlib import Path
import unittest

from planner import (available_resource, checklist, next_month, override_session,
                     reconcile, record_completion, update_baseline)


TODAY = "2030-01-14"
ROUTES = {"practice": "practice-calendar", "routines": "main-calendar"}


def action(**changes):
    row = {"key": "example-a", "kind": "action", "domain": "practice", "status": "planned",
           "title": "Read reference cards", "date": TODAY, "start": "14:00", "end": "14:20",
           "timezone": "UTC", "steps": ["Open the cards.", "Record a confirmed observation."]}
    row.update(changes)
    return row


class CalendarTests(unittest.TestCase):
    def run_sync(self, rows=None, events=None):
        return reconcile(rows if rows is not None else [action()], events or [], ROUTES, TODAY)

    def test_retry_is_idempotent_and_does_not_complete_source(self):
        sources = [action()]
        before = deepcopy(sources)
        first, initial = self.run_sync(sources)
        second, repeated = self.run_sync(sources, first)
        self.assertEqual(initial["created"], 1)
        self.assertEqual(repeated["created"], 0)
        self.assertEqual(repeated["already_current"], 1)
        self.assertEqual(first, second)
        self.assertEqual(sources, before)

    def test_marker_finds_existing_event_on_other_permitted_calendar(self):
        existing = [{"source_key": "example-a", "title": "Old title", "calendar": "main-calendar", "color": "blue"}]
        before = deepcopy(existing)
        events, report = self.run_sync(events=existing)
        self.assertEqual(report["updated"], 1)
        self.assertEqual(events[0]["calendar"], "main-calendar")
        self.assertEqual(events[0]["color"], "blue")
        self.assertEqual(existing, before)

    def test_date_only_action_is_all_day(self):
        events, _ = self.run_sync([action(start=None, end=None)])
        self.assertTrue(events[0]["all_day"])
        self.assertIsNone(events[0]["start"])

    def test_missing_or_invalid_timing_blocks_creation(self):
        for changes in ({"end": None}, {"start": "15:00"}, {"date": "not-a-date"}, {"date": None}):
            with self.subTest(changes=changes):
                events, report = self.run_sync([action(**changes)])
                self.assertEqual(events, [])
                self.assertEqual(report["missing_information"], 1)

    def test_completed_partial_skipped_and_library_entries_do_not_create_events(self):
        rows = [action(key=status, status=status) for status in ("completed", "partial", "skipped", "unknown")]
        rows.append(action(key="library-a", kind="library"))
        events, report = self.run_sync(rows)
        self.assertEqual(events, [])
        self.assertEqual(report["ignored"], 5)

    def test_cancel_preserves_event_and_is_idempotent(self):
        existing, _ = self.run_sync()
        cancelled = [action(status="cancelled")]
        first, report = self.run_sync(cancelled, existing)
        self.assertEqual(len(first), 1)
        self.assertEqual(first[0]["title"], "Cancelled - Read reference cards")
        self.assertEqual(report["updated"], 1)
        second, repeated = self.run_sync(cancelled, first)
        self.assertEqual(second, first)
        self.assertEqual(repeated["already_current"], 1)

    def test_cancel_without_event_never_creates_one(self):
        events, report = self.run_sync([action(status="cancelled")])
        self.assertEqual(events, [])
        self.assertEqual(report["ignored"], 1)

    def test_ambiguous_markers_are_reported_without_modification(self):
        existing, _ = self.run_sync()
        existing.append(dict(existing[0], calendar="main-calendar"))
        before = deepcopy(existing)
        events, report = self.run_sync(events=existing)
        self.assertEqual(events, before)
        self.assertEqual(len(report["problems"]), 1)
        self.assertEqual(report["created"], 0)

    def test_unrelated_event_with_same_title_is_not_modified(self):
        unrelated = [{"title": "Read reference cards", "calendar": "practice-calendar", "date": TODAY,
                      "start": "14:00", "end": "14:20", "note": "Unmanaged event"}]
        events, report = self.run_sync(events=unrelated)
        self.assertEqual(events[0], unrelated[0])
        self.assertEqual(report["created"], 1)

    def test_authorized_unbound_match_gets_marker(self):
        existing = [{"title": "Read reference cards", "calendar": "main-calendar", "date": TODAY,
                     "start": "14:00", "end": "14:20", "authorized": True}]
        events, report = self.run_sync(events=existing)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["source_key"], "example-a")
        self.assertEqual(report["updated"], 1)

    def test_conflicting_marker_cannot_be_claimed_by_title_fallback(self):
        existing = [{"title": "Read reference cards", "calendar": "main-calendar", "date": TODAY,
                     "start": "14:00", "end": "14:20", "authorized": True, "source_key": "different-source"}]
        events, _ = self.run_sync(events=existing)
        self.assertEqual(events[0], existing[0])
        self.assertEqual(len(events), 2)

    def test_event_outside_permitted_calendars_stays_untouched(self):
        existing = [{"source_key": "example-a", "calendar": "unrelated-calendar", "title": "Outside scope"}]
        events, _ = self.run_sync(events=existing)
        self.assertEqual(events[0], existing[0])

    def test_review_window_has_inclusive_edges(self):
        rows = [action(key=value, date=value) for value in ("2030-01-11", "2030-01-12", "2030-02-13", "2030-02-14")]
        events, report = self.run_sync(rows)
        self.assertEqual({event["date"] for event in events}, {"2030-01-12", "2030-02-13"})
        self.assertEqual(report["ignored"], 2)

    def test_unknown_domain_and_negative_review_window(self):
        events, report = self.run_sync([action(domain="unbound")])
        self.assertEqual(events, [])
        self.assertEqual(report["ignored"], 1)
        with self.assertRaises(ValueError):
            reconcile([], [], ROUTES, TODAY, horizon=-1)

    def test_repeated_source_keys_are_blocked(self):
        events, report = self.run_sync([action(), action(title="Different details")])
        self.assertEqual(events, [])
        self.assertTrue(report["problems"])

    def test_checklist_preserves_missing_values(self):
        self.assertEqual(checklist(["Open the plan.", None]), "1. Open the plan.\n\n2. Not specified.")


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.plan = {"key": "baseline-a", "title": "Reference practice", "domain": "practice",
                     "weekdays": [0, 2], "steps": ["Use the standard card."]}

    def test_dated_override_does_not_change_baseline_or_original_session(self):
        row = next_month(self.plan, TODAY)[0]
        original = deepcopy(row)
        changed = override_session(row, {"steps": ["Use an alternate card on this date."]})
        self.assertEqual(row, original)
        self.assertTrue(changed["override"])
        self.assertEqual(self.plan["steps"], ["Use the standard card."])
        self.assertEqual(changed["history"][0]["steps"], ["Use the standard card."])

    def test_baseline_change_requires_confirmation_and_retains_history(self):
        with self.assertRaises(ValueError):
            update_baseline(self.plan, {"title": "Updated practice"})
        changed = update_baseline(self.plan, {"title": "Updated practice"}, confirmed=True)
        self.assertEqual(changed["history"][0]["title"], "Reference practice")
        self.assertEqual(self.plan["title"], "Reference practice")

    def test_scope_rejects_identity_status_or_domain_edits(self):
        with self.assertRaises(ValueError):
            override_session(action(), {"status": "completed"})
        with self.assertRaises(ValueError):
            update_baseline(self.plan, {"key": "new"}, confirmed=True)

    def test_next_month_handles_leap_february_and_year_rollover(self):
        daily = dict(self.plan, weekdays=list(range(7)))
        february = next_month(daily, "2032-01-20")
        self.assertEqual(len(february), 29)
        self.assertEqual(february[-1]["date"], "2032-02-29")
        january = next_month(daily, "2030-12-20")
        self.assertEqual(january[0]["date"], "2031-01-01")

    def test_rebuild_preserves_existing_override_and_results(self):
        rows = next_month(self.plan, TODAY)
        rows[0] = override_session(rows[0], {"title": "One-date exception"})
        rows[1] = record_completion(rows[1], confirmed=True)
        rebuilt = next_month(self.plan, TODAY, rows)
        self.assertEqual(rebuilt, rows)

    def test_only_requested_weekdays_are_built_without_inventing_results(self):
        rows = next_month(self.plan, TODAY)
        from datetime import date
        self.assertTrue(all(date.fromisoformat(row["date"]).weekday() in (0, 2) for row in rows))
        self.assertTrue(all(row["status"] == "planned" and "outcome" not in row for row in rows))
        with self.assertRaises(ValueError):
            next_month(dict(self.plan, weekdays=[7]), TODAY)

    def test_resource_availability_keeps_variants_separate(self):
        resources = [{"key": "card-a", "status": "available", "expires": "2030-01-13"},
                     {"key": "card-b", "status": "available"}, {"key": "card-c", "status": "paused"}]
        self.assertIsNone(available_resource(resources, "card-a", TODAY))
        self.assertIsNone(available_resource(resources, "card-c", TODAY))
        self.assertIsNone(available_resource(resources, "not-recorded", TODAY))
        self.assertEqual(available_resource(resources, "card-b", TODAY)["key"], "card-b")

    def test_completion_needs_confirmation_and_missing_detail_stays_missing(self):
        row = action()
        with self.assertRaises(ValueError):
            record_completion(row, confirmed=False)
        completed = record_completion(row, confirmed=True)
        self.assertEqual(completed["status"], "completed")
        self.assertIsNone(completed["outcome"])
        self.assertEqual(row["status"], "planned")

    def test_supplied_demo_has_expected_first_run_and_retry(self):
        path = Path(__file__).resolve().parents[1] / "sample-data" / "scenario.json"
        sample = json.loads(path.read_text(encoding="utf-8"))
        first, report = reconcile(sample["items"], sample["events"], sample["routes"], sample["today"])
        self.assertEqual((report["created"], report["updated"], report["missing_information"]), (1, 2, 1))
        second, retry = reconcile(sample["items"], first, sample["routes"], sample["today"])
        self.assertEqual(second, first)
        self.assertEqual((retry["created"], retry["updated"], retry["already_current"]), (0, 0, 3))


if __name__ == "__main__":
    unittest.main()
