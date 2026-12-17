"""Offline audit of labeled, single-tool traces. No tool is executed."""
import json
from pathlib import Path

FIELDS = set("case variant promised expected called result verified".split())
METRICS = "total missed announced_only wrong_tool no_result failed unverified verified".split()


def label(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip() == value


def classify(r):
    if not isinstance(r, dict) or r.keys() != FIELDS:
        raise ValueError("unexpected trace schema")
    if not all(label(r[k]) for k in ("case", "variant", "expected")):
        raise ValueError("invalid label")
    if not all(type(r[k]) is bool for k in ("promised", "verified")):
        raise ValueError("expected booleans")
    call, result = r["called"], r["result"]
    if call is not None and not label(call):
        raise ValueError("invalid tool")
    if result not in (None, "ok", "error") or (call is None and result is not None):
        raise ValueError("inconsistent result")
    if r["verified"] and (call != r["expected"] or result != "ok"):
        raise ValueError("inconsistent verification")
    if call is None:
        return "missed"
    if call != r["expected"]:
        return "wrong_tool"
    if result is None:
        return "no_result"
    if result == "error":
        return "failed"
    return "verified" if r["verified"] else "unverified"


def summarize(rows):
    stats, cases = {}, {}
    for row in rows:
        outcome = classify(row)
        variant, case = row["variant"], row["case"]
        seen = cases.setdefault(variant, {})
        if case in seen:
            raise ValueError("duplicate case")
        seen[case] = row["expected"]
        counts = stats.setdefault(variant, dict.fromkeys(METRICS, 0))
        counts["total"] += 1
        counts[outcome] += 1
        if outcome == "missed" and row["promised"]:
            counts["announced_only"] += 1
    if not cases or any(group != next(iter(cases.values())) for group in cases.values()):
        raise ValueError("expected identical nonempty case sets and tools")
    return stats


if __name__ == "__main__":
    traces = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf8"))
    print(json.dumps(summarize(traces), indent=2, sort_keys=True))
