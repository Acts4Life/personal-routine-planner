"""Offline reference logic for scoped routines and calendar reconciliation.

No connectors, credentials, scheduling service or network calls are included.
"""
from __future__ import annotations

from calendar import monthrange
from copy import deepcopy
from datetime import date, timedelta


def _day(value):
    return date.fromisoformat(value)


def checklist(steps):
    """Format only supplied instructions; absent detail remains explicit."""
    return "\n\n".join(f"{i}. {step or 'Not specified.'}" for i, step in enumerate(steps, 1))


def _timing(item):
    _day(item["date"])
    start, end = item.get("start"), item.get("end")
    if bool(start) != bool(end):
        raise ValueError("Both start and end are required for a timed action")
    if start:
        from datetime import time
        if time.fromisoformat(end) <= time.fromisoformat(start):
            raise ValueError("End must follow start within the same local day")
    return start or None, end or None


def reconcile(items, events, routes, today, *, lookback=2, horizon=30):
    """Return a new event list and report without changing supplied records.

    Routes map logical domains to permitted logical calendars. Matching checks
    markers across all routed calendars, then explicitly authorized unbound
    events with the same title/date/time. Ambiguous matches are left untouched.
    A source status is authoritative; a calendar event never completes a log.
    """
    current = _day(today)
    if lookback < 0 or horizon < 0:
        raise ValueError("Review windows cannot be negative")
    output = deepcopy(events)
    report = {key: 0 for key in ("created", "updated", "already_current", "missing_information", "ignored")}
    report["problems"] = []
    permitted = set(routes.values())
    source_keys = [row.get("key") for row in items]
    duplicated = {key for key in source_keys if key and source_keys.count(key) > 1}
    for item in items:
        key = item.get("key")
        if key in duplicated:
            report["problems"].append(f"Repeated source key: {key}")
            continue
        if item.get("status") not in {"planned", "scheduled", "cancelled"} or item.get("kind") != "action":
            report["ignored"] += 1
            continue
        destination = routes.get(item.get("domain"))
        if not destination:
            report["ignored"] += 1
            continue
        if not key or not item.get("title") or not item.get("date"):
            report["missing_information"] += 1
            continue
        try:
            start, end = _timing(item)
            day = _day(item["date"])
        except (ValueError, TypeError):
            report["missing_information"] += 1
            continue
        if not current - timedelta(days=lookback) <= day <= current + timedelta(days=horizon):
            report["ignored"] += 1
            continue
        matches = [i for i, event in enumerate(output)
                   if event.get("calendar") in permitted and event.get("source_key") == key]
        if not matches:
            matches = [i for i, event in enumerate(output)
                       if event.get("calendar") in permitted
                       and event.get("authorized") is True
                       and not event.get("source_key")
                       and event.get("title") == item["title"]
                       and event.get("date") == item["date"]
                       and event.get("start") == start and event.get("end") == end]
        if len(matches) > 1:
            report["problems"].append(f"Ambiguous event matches: {key}")
            continue
        index = matches[0] if matches else None
        if item["status"] == "cancelled":
            if index is None:
                report["ignored"] += 1
                continue
            changed = deepcopy(output[index])
            base_title = changed["title"].removeprefix("Cancelled - ")
            changed.update(title=f"Cancelled - {base_title}", status="cancelled", source_key=key)
        else:
            changed = deepcopy(output[index]) if index is not None else {}
            # Preserve an existing authorized event's calendar and extra metadata.
            changed.update({"source_key": key, "title": item["title"], "date": item["date"],
                            "start": start, "end": end, "all_day": start is None,
                            "calendar": changed.get("calendar", destination),
                            "timezone": item.get("timezone", "UTC"),
                            "checklist": checklist(item.get("steps", [])), "status": "scheduled"})
        if index is None:
            output.append(changed)
            report["created"] += 1
        elif changed == output[index]:
            report["already_current"] += 1
        else:
            output[index] = changed
            report["updated"] += 1
    return output, report


def override_session(session, changes):
    """Apply one dated edit; keep the caller's original and audit prior values."""
    permitted = {"title", "steps", "start", "end", "resource_key"}
    if not set(changes) <= permitted:
        raise ValueError("Only session details may be changed here")
    updated = deepcopy(session)
    updated.setdefault("history", []).append({key: deepcopy(session.get(key)) for key in changes})
    updated.update(deepcopy(changes))
    updated["override"] = True
    return updated


def update_baseline(plan, changes, *, confirmed=False):
    """A lasting change needs explicit confirmation separate from a dated edit."""
    if not confirmed:
        raise ValueError("Confirm a lasting baseline change")
    permitted = {"title", "steps", "weekdays", "start", "end", "resource_key"}
    if not set(changes) <= permitted:
        raise ValueError("Unsupported baseline field")
    updated = deepcopy(plan)
    updated.setdefault("history", []).append({key: deepcopy(plan.get(key)) for key in changes})
    updated.update(deepcopy(changes))
    return updated


def next_month(plan, today, existing=()):
    """Expand an operator-supplied weekday baseline into next month's dates.

    This creates proposed sessions, never inferred results or progression.
    Existing keyed sessions, including overrides/completed logs, are preserved.
    The caller decides when to invoke this; no scheduler is installed.
    """
    reference = _day(today)
    year, month = (reference.year + 1, 1) if reference.month == 12 else (reference.year, reference.month + 1)
    weekdays = plan.get("weekdays", [])
    if any(type(value) is not int or value not in range(7) for value in weekdays):
        raise ValueError("Weekdays must use Monday=0 through Sunday=6")
    if not plan.get("key") or not plan.get("title") or not plan.get("domain"):
        raise ValueError("Baseline key, title and domain are required")
    rows = deepcopy(list(existing))
    keys = {row["key"] for row in rows}
    for number in range(1, monthrange(year, month)[1] + 1):
        day = date(year, month, number)
        key = f"{plan['key']}:{day.isoformat()}"
        if day.weekday() not in weekdays or key in keys:
            continue
        rows.append({"key": key, "kind": "action", "domain": plan["domain"], "date": day.isoformat(),
                     "title": plan["title"], "steps": deepcopy(plan.get("steps", [])),
                     "start": plan.get("start"), "end": plan.get("end"),
                     "timezone": plan.get("timezone", "UTC"), "status": "planned",
                     "resource_key": plan.get("resource_key"), "baseline_key": plan["key"]})
        keys.add(key)
    return rows


def available_resource(resources, key, today):
    """Return an explicitly usable resource; do not invent a substitute."""
    matches = [row for row in resources if row.get("key") == key]
    if len(matches) != 1:
        return None
    resource = matches[0]
    if resource.get("status") != "available":
        return None
    if resource.get("expires") and _day(resource["expires"]) < _day(today):
        return None
    return deepcopy(resource)


def record_completion(session, *, confirmed, outcome=None):
    """Retain missing outcome detail rather than converting it to a zero."""
    if not confirmed:
        raise ValueError("Completion needs an explicit confirmation")
    updated = deepcopy(session)
    updated["status"] = "completed"
    updated["outcome"] = deepcopy(outcome)
    return updated
