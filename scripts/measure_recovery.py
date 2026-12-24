"""Compute observed recovery timing and acknowledged-marker coverage."""
import argparse
import csv
from datetime import datetime, timezone
import json


def parse_time(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Time must have an explicit offset")
    return stamp.astimezone(timezone.utc)


def measure(ledger, recovered, events):
    start = parse_time(events["outage_started"])
    end = parse_time(events["service_validated"])
    if end < start or not ledger:
        raise ValueError("Invalid recovery timeline or empty ledger")
    ids = [i for i, _ in ledger]
    times = [t for _, t in ledger]
    if ids != list(range(1, len(ids)+1)) or times != sorted(times):
        raise ValueError("Ledger must have sequential IDs beginning at 1 and ordered acknowledgments")
    if times[-1] > start:
        raise ValueError("Use ledger acknowledgments through incident start only")
    if len(recovered) != len(set(recovered)) or any(x < 1 for x in recovered):
        raise ValueError("Recovered IDs must be unique positive integers")
    known, observed = set(ids), set(recovered)
    missing = known - observed
    last_prefix = 0
    for i in ids:
        if i not in observed:
            break
        last_prefix = i
    gap = (times[-1]-times[last_prefix-1]).total_seconds() if last_prefix else None
    return {"synthetic": events.get("synthetic", False),
            "observed_rto_seconds": (end-start).total_seconds(),
            "last_contiguous_recovered_id": last_prefix or None,
            "acknowledged_count": len(ids), "missing_acknowledged_count": len(missing),
            "unexpected_marker_count": len(observed-known),
            "acknowledgment_gap_seconds": gap,
            "note": "Marker-ledger coverage only; gap is a proxy, not guaranteed RPO. Reconcile business data."}


def read_ledger(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != ["marker_id", "acknowledged_at"]:
            raise ValueError("Unexpected ledger header")
        return [(int(r["marker_id"]), parse_time(r["acknowledged_at"])) for r in rows]


def read_recovered(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = csv.DictReader(stream)
        if rows.fieldnames != ["marker_id"]:
            raise ValueError("Unexpected recovery header")
        return [int(r["marker_id"]) for r in rows]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ledger", required=True)
    p.add_argument("--recovered", required=True)
    p.add_argument("--events", required=True)
    args = p.parse_args()
    try:
        with open(args.events, encoding="utf-8") as stream:
            events = json.load(stream)
        result = measure(read_ledger(args.ledger), read_recovered(args.recovered), events)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        p.error(f"Invalid recovery inputs ({type(exc).__name__})")
    return 2 if result["missing_acknowledged_count"] or result["unexpected_marker_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
