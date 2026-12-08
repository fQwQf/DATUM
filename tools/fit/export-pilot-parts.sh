#!/usr/bin/env bash
# Export mechanical fit pieces only. Each STL below uses millimetres.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/../.." && pwd)
out=${1:-"$root/build/evt"}
mkdir -p -- "$out"
export_part() {
    openscad --hardwarnings --export-format binstl -o "$out/$1.stl" -D "PART=\"$2\"" "$root/$3"
}
export_part cube-sled sled Cube/cad/Para_Cube_v1.1.scad
export_part cube-drawer-rotor rotor Cube/cad/Para_Cube_v1.1.scad
export_part cube-drawer-keeper keeper Cube/cad/Para_Cube_v1.1.scad
export_part cube-drawer-jig drawer_jig Cube/cad/Para_Cube_v1.1.scad
export_part cube-drive-gauge-15 drive_gauge Cube/cad/Para_Cube_v1.1.scad
export_part cube-rear-latch latch Cube/cad/Para_Cube_v1.1.scad
export_part box-base base Box/cad/Para_Box_v1.2_RK3572.scad
export_part box-hood hood Box/cad/Para_Box_v1.2_RK3572.scad
openscad --hardwarnings --export-format binstl -o "$out/four-m2-feet.stl" "$root/shared/cad/board-fit-stand.scad"
