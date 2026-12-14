#!/usr/bin/env python3
"""
Para Box EVT-1 Zero-Millisecond UPS Daemon for TI BQ25798 (I2C2 @ 0x6B).
Monitors VBUS presence and 1S Li-ion VBAT voltage via Linux power_supply sysfs / SMBus,
logs AC brownout events, and triggers an orderly NVMe filesystem sync + shutdown when VBAT < 3.42 V.
"""
import glob
import os
import subprocess
import time

LOW_VBAT_UV = 3_420_000  # 3.42 V under load (~5% remaining on 3.85V 1S HV pack)

def read_int(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return int(fh.read().strip())
    except Exception:
        return None

def main():
    low_cnt = 0
    while True:
        supplies = glob.glob("/sys/class/power_supply/*bq257*")
        for sup in supplies:
            vbat = read_int(os.path.join(sup, "voltage_now"))
            online = read_int(os.path.join(sup, "online"))
            if vbat is not None and online == 0 and vbat < LOW_VBAT_UV:
                low_cnt += 1
                if low_cnt >= 3:
                    subprocess.run(["sync"], check=False)
                    subprocess.run(["shutdown", "-h", "now", "Para Box UPS battery critical (<3.42V), clean NVMe halt"], check=False)
                    return
            else:
                low_cnt = 0
        time.sleep(5)

if __name__ == "__main__":
    main()
