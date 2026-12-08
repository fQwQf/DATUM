"""Capture a stock pack through its original laptop's Linux power_supply driver."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

# Driver-reported units per Linux power_supply ABI. Voltage design attributes
# are preserved verbatim; neither is a replacement pack's charge instruction.
ATTRS = """type present status manufacturer model_name serial_number technology
cycle_count capacity temp voltage_now voltage_min_design voltage_max_design
current_now power_now energy_full_design energy_full energy_now charge_full_design
charge_full charge_now""".split()
PACKS = {"CS-THM240HB.2": (71.61, 7.7), "CS-MSZ160NB": (88.92, 15.2)}


def capture(device, sku, lot):
    values = {}
    for key in ATTRS:
        try:
            values[key] = (device / key).read_text().strip()
        except FileNotFoundError:
            continue
    if values.get("type") != "Battery" or values.get("present") == "0":
        raise ValueError("The selected device must be a present battery")
    if not any(values.get(key, "").lower() not in ("", "unknown") for key in ("voltage_now","charge_now","energy_now","capacity","model_name")):
        raise ValueError("No battery identity or telemetry was returned")
    declared_wh, nominal_v = PACKS[sku]
    energy = None
    basis = None
    for attr, multiplier in (("energy_full_design", 1), ("charge_full_design", nominal_v)):
        if values.get(attr, "").isdigit() and int(values[attr]) > 0:
            energy = int(values[attr]) * multiplier / 1_000_000
            basis = attr if multiplier == 1 else f"{attr} times pack-label nominal voltage"
            break
    return {
        "captured_utc": datetime.now(timezone.utc).isoformat(), "device": device.name,
        "operator_sku": sku, "operator_lot": lot, "driver_attributes_raw": values,
        "label_Wh": declared_wh, "design_Wh_from_host": energy, "calculation_basis": basis,
        "difference_from_label_Wh": None if energy is None else round(energy - declared_wh, 4),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("device", type=Path, help="Example: /sys/class/power_supply/BAT0")
    parser.add_argument("--sku", required=True, choices=PACKS)
    parser.add_argument("--lot", required=True, help="Incoming inspection sample or lot ID")
    args = parser.parse_args()
    try:
        print(json.dumps(capture(args.device,args.sku,args.lot), indent=2, ensure_ascii=False))
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
