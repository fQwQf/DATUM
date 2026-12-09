"""Score a low-frequency Cube load-step or reset capture recorded at the disk connectors."""
import argparse
import csv
import json
import math
from pathlib import Path


def evaluate(path, mode):
    # T=0 is the rising edge of the external fixture command, including for reset
    # (high command pulls RESET low). FLT_N is measured in the board's 5 V domain.
    fields = ["time_s", "command_v", "healthy_v", "healthy_a", "test_v", "test_a", "fault_n_v"]
    previous = first = low_since = None
    min_v, max_v = math.inf, -math.inf
    failures = set()
    fault_seen = False
    peak_test_current = 0.0
    count = 0
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(fields) <= set(reader.fieldnames or []):
            raise ValueError("Missing required columns: " + ", ".join(fields))
        for line, row in enumerate(reader, 2):
            t, command, healthy, current, test, test_current, fault = values = [float(row[f]) for f in fields]
            if not all(map(math.isfinite, values)):
                raise ValueError(f"Non-finite data on line {line}")
            if previous is not None and not 0 < t - previous <= .000100001:
                raise ValueError(f"Non-increasing time or gap over 100 us on line {line}")
            if first is None:
                first = t
            if not 4.75 <= healthy <= 5.25:
                failures.add("healthy_voltage")
            if not 1.14 <= current <= 1.26:
                failures.add("healthy_load")
            min_v, max_v = min(min_v, healthy), max(max_v, healthy)
            if t < 0:
                if mode == "overload" and not 1.14 <= test_current <= 1.26:
                    failures.add("pretrigger_test_load")
                if command > .8 or not 4.75 <= test <= 5.25 or fault < 2:
                    failures.add("pretrigger_state")
            else:
                if command < 2:
                    failures.add("command_not_held")
                if test > 5.25:
                    failures.add("test_bay_overvoltage")
                if abs(test) > .5:
                    low_since = None
                elif low_since is None:
                    low_since = t
                peak_test_current = max(peak_test_current, test_current)
                fault_seen |= fault < .8
            count += 1
            previous = t
    if first is None or first > -.01 or previous < .05:
        raise ValueError("Need at least 10 ms pretrigger and 50 ms posttrigger")
    if low_since is None or previous - low_since < .05 - 1e-9:
        failures.add("test_bay_not_off_for_50ms")
    if mode == "reset" and (low_since is None or low_since >= 5):
        failures.add("discharge_deadline")
    if mode == "overload" and peak_test_current < 1.80:
        failures.add("overload_not_observed")
    if mode == "overload" and not fault_seen:
        failures.add("fault_not_seen")
    return {"mode": mode, "samples": count, "healthy_min_V": min_v, "healthy_max_V": max_v,
            "peak_test_current_A": peak_test_current, "off_since_s": low_since, "fault_observed": fault_seen, "failures": sorted(failures)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("reset", "overload"))
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(args.capture, args.mode)
    except (OSError, ValueError, TypeError) as error:
        parser.exit(2, f"Invalid capture: {error}\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    raise SystemExit(bool(result["failures"]))
