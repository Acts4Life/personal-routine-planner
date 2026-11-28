"""Run the fictional example entirely in memory, then print its report."""
import json
from pathlib import Path
from planner import next_month, override_session, reconcile


def main():
    root = Path(__file__).resolve().parent
    sample = json.loads((root / "sample-data" / "scenario.json").read_text(encoding="utf-8"))
    first, report = reconcile(sample["items"], sample["events"], sample["routes"], sample["today"])
    repeated, retry = reconcile(sample["items"], first, sample["routes"], sample["today"])
    changed = override_session(sample["items"][0], {"steps": ["Use the alternate study card for this date."]})
    next_sessions = next_month(sample["baseline"], sample["today"])
    print(json.dumps({"first_run": report, "retry": retry, "events": repeated,
                      "dated_override": changed, "baseline_unchanged": sample["baseline"],
                      "next_month_proposals": len(next_sessions)}, indent=2))


if __name__ == "__main__":
    main()
