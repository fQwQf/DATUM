#!/bin/sh
# Pass an upstream Linux source directory with the RK3588 device trees.
set -eu
kernel_dir=$(realpath "$1")
fixture_dir=$(dirname "$(realpath "$0")")
test_dir=$(mktemp -d)
trap 'rm -rf "$test_dir"' EXIT
cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp \
    -I "$kernel_dir/include" -I "$kernel_dir/arch/arm64/boot/dts/rockchip" \
    "$fixture_dir/syntax-fixture.dts" > "$test_dir/fixture.dts"
dtc -@ -I dts -O dtb -o "$test_dir/fixture.dtb" "$test_dir/fixture.dts"
read_cell() { fdtget -t u "$test_dir/fixture.dtb" "$1" "$2"; }
symbol() { fdtget "$test_dir/fixture.dtb" /__symbols__ "$1"; }
rail=$(symbol ssd_3v3)
host=$(symbol pcie3x4)
phy=$(symbol pcie30phy)
gpio=$(read_cell "$(symbol gpio4)" phandle)
test "$(read_cell "$rail" gpios)" = "$gpio 7 0"
test "$(read_cell "$host" reset-gpios)" = "$gpio 14 0"
test "$(read_cell "$rail" startup-delay-us)" = 600000
test "$(read_cell "$rail" off-on-delay-us)" = 250000
test "$(read_cell "$host" vpcie3v3-supply)" = "$(read_cell "$rail" phandle)"
test "$(read_cell "$rail" vin-supply)" = "$(read_cell /regulator-host-3v3 phandle)"
test "$(read_cell "$host" num-lanes)" = 4
test "$(read_cell "$phy" data-lanes)" = "1 1 1 1"
test "$(read_cell "$host" max-link-speed)" = 3
test "$(fdtget "$test_dir/fixture.dtb" "$host" status)" = okay
echo "Compiled fragment against upstream RK3588; regulator, polarity, PHY, lane count, link speed and delays verified."
