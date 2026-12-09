"""Record a CPU-only load run on the AIO-3588L reference board using its Debian image."""

import argparse
import csv
import json
import os
import signal
import subprocess
import time
from pathlib import Path

from capture_first_boot import capture, read


def channels(sysroot):
    result = {}
    for zone in sorted((sysroot / "class/thermal").glob("thermal_zone*")):
        if read(zone / "temp") is not None:
            name = read(zone / "type") or "unknown"
            result[f"{zone.name}-{name}_mC"] = (zone / "temp").relative_to(sysroot)
    if not result:
        raise ValueError("No readable thermal zones")
    for policy in sorted((sysroot / "devices/system/cpu/cpufreq").glob("policy*")):
        freq = policy / "scaling_cur_freq"
        if read(freq) is not None:
            result[f"{policy.name}_kHz"] = freq.relative_to(sysroot)
    return result


def stop(process):
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()


def run(
    output, revision, seconds, interval, sysroot=Path("/sys"), procroot=Path("/proc")
):
    boot = capture(sysroot, procroot, "A14", revision, "reference")
    compatible = boot["identity"]["device_tree_compatible"]
    if not compatible or compatible[0] != "rockchip,aio-3588l":
        raise ValueError("The running device tree does not identify an AIO-3588L")
    sensors = channels(sysroot)
    output.mkdir(exist_ok=False, parents=True)
    (output / "first-boot.json").write_text(json.dumps(boot, indent=2) + "\n")
    args = [
        "stress-ng",
        "--cpu",
        "0",
        "--verify",
        "--metrics-brief",
        "--timeout",
        f"{seconds}s",
    ]
    with (
        (output / "samples.csv").open("x", newline="") as stream,
        (output / "stress-ng.log").open("x") as log,
    ):
        writer = csv.DictWriter(stream, fieldnames=["elapsed_s", "phase", *sensors])
        writer.writeheader()
        start = time.monotonic()

        def sample(phase):
            writer.writerow(
                {
                    "elapsed_s": round(time.monotonic() - start, 2),
                    "phase": phase,
                    **{label: read(sysroot / path) for label, path in sensors.items()},
                }
            )
            stream.flush()

        sample("idle")
        process = subprocess.Popen(
            args, stdout=log, stderr=subprocess.STDOUT, start_new_session=True
        )
        try:
            while process.poll() is None:
                sample("cpu")
                try:
                    process.wait(timeout=interval)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            stop(process)
        sample("after")
    summary = {
        "command": args,
        "exit_code": process.returncode,
        "boot_id": boot["boot_id"],
        "elapsed_s": round(time.monotonic() - start, 2),
    }
    (output / "result.json").write_text(json.dumps(summary, indent=2) + "\n")
    if process.returncode:
        raise SystemExit(
            f"stress-ng exited with {process.returncode}; see {output}/stress-ng.log"
        )


def terminated(signum, frame):
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for this physical run")
    parser.add_argument(
        "board_revision", help="PCB revision as marked on the physical board"
    )
    parser.add_argument("--seconds", type=int, default=1200)
    parser.add_argument("--interval", type=int, default=5)
    args = parser.parse_args()
    if args.seconds < 1 or not 1 <= args.interval <= args.seconds:
        parser.error(
            "seconds and interval must be positive; interval must not exceed seconds"
        )
    signal.signal(signal.SIGTERM, terminated)
    run(args.output, args.board_revision, args.seconds, args.interval)
