"""Screen progressive RGB 4:4:4 detailed timings from an edid-decode report."""
import argparse
import re
import sys

# edid-decode labels base-block detailed timings "DTD 1" and DisplayID timings "DTD".
DTD = re.compile(r"^\s*DTD(?:\s+\d+)?:\s+(\d+)x(\d+)\s+([\d.]+)\s+Hz\b.*?([\d.]+)\s+MHz\b", re.M)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", nargs="?", type=argparse.FileType(), default=sys.stdin)
    parser.add_argument("--lanes", type=int, choices=(1, 2, 4), default=4)
    parser.add_argument("--rate", type=float, choices=(1.62, 2.7, 5.4, 8.1), default=5.4,
                        help="Gb/s per lane before 8b/10b coding")
    parser.add_argument("--bpc", type=int, choices=(6, 8, 10), default=8)
    args = parser.parse_args()
    timings = dict.fromkeys(DTD.findall(args.report.read()))
    if not timings:
        parser.exit(2, "No supported progressive DTD found in this edid-decode report.\n")
    capacity = args.lanes * args.rate * 0.8
    print(f"RGB 4:4:4, {args.bpc} bpc, {args.lanes} × {args.rate:g} Gb/s, payload {capacity:.3f} Gb/s")
    for w, h, hz, mhz in timings:
        required = float(mhz) * 3 * args.bpc / 1000
        print(f"{w}x{h} @ {float(hz):.3f} Hz, {float(mhz):.3f} MHz"
              f"   signal {required:.3f} Gb/s   remaining {capacity-required:+.3f} Gb/s")


if __name__ == "__main__":
    main()
