"""Compare Firefly's Core-3588L pin tables and write a pad-number checklist for handoff."""
import argparse
import csv
import hashlib
import re
import subprocess
from pathlib import Path

EDITIONS = (
    ("2025-01-08 EN", "8a4e4be797e9a992270d6e5f6cbd3efdb35088fcfafa27692e485034bbeb9e73", 506, 191),
    ("2025-08-25 EN", "52beade3044300f0110d4968354fbf4b1515f47f2c0bc6a001644dba13656a68", 556, 241),
    ("2025-08-25 CN", "2e030d15886545681eaea02c706a9be8ba7d2f578dd7a9c03484f9d087acc2d4", 556, 241),
)
LAND = re.compile(r"^\s*((?:[A-D][A-D]?|H)\d+)\s+(.+?)\s*$")


def read_edition(path, edition):
    label, digest, count, ground_count = edition
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{label}: document differs from the reviewed PDF")
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"], text=True)
    lands, grounds = set(), set()
    for row in text.splitlines():
        match = LAND.fullmatch(row)
        if match:
            pin, columns = match.groups()
            lands.add(pin)
            if columns.split()[-1] == "GND":
                grounds.add(pin)
    if (len(lands), len(grounds)) != (count, ground_count):
        raise ValueError(f"{label}: extraction returned {len(lands)} lands and {len(grounds)} grounds")
    return lands, grounds


def compare(files, output):
    january, august, chinese = [read_edition(p, e) for p, e in zip(files, EDITIONS, strict=True)]
    if august != chinese:
        raise ValueError("August English and Chinese pad or ground sets differ")
    added = {f"H{i}" for i in range(15, 65)}
    if (january[0] | added, january[1] | added) != august or january[0] & added:
        raise ValueError("Edition differences do not match H15–H64")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["pad", *[edition[0] for edition in EDITIONS]])
        for pin in sorted(august[0], key=lambda s: (s.rstrip("0123456789"), int(re.search(r"\d+", s)[0]))):
            row = []
            for lands, grounds in [january, august, chinese]:
                if pin not in lands:
                    row.append("absent")
                elif pin in grounds:
                    row.append("GND")
                else:
                    row.append("listed")
            writer.writerow([pin, *row])
    print(f"{output}: 506 shared lands, including 191 grounds; August adds exactly 50 grounds.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs=3, type=Path, help="January EN, August EN, August CN, in this order")
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    compare(args.pdf, args.output)
