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

nopull=$(read_cell "$(symbol pcfg_pull_none)" phandle)
test "$(read_cell "$host" pinctrl-0)" = "$(read_cell "$(symbol ssd_reset_pin)" phandle) $(read_cell "$(symbol pcie30x4m1_clkreqn)" phandle) $(read_cell "$(symbol pcie30x4m1_waken)" phandle)"
test "$(read_cell "$(symbol pcie30x4m1_clkreqn)" rockchip,pins)" = "4 12 4 $nopull"
test "$(read_cell "$(symbol pcie30x4m1_waken)" rockchip,pins)" = "4 13 4 $nopull"

sfc=$(symbol sfc)
flash="$sfc/flash@0"
test "$(fdtget "$test_dir/fixture.dtb" "$sfc" status)" = okay
test "$(read_cell "$sfc" pinctrl-0)" = "$(read_cell "$(symbol fspim2_pins)" phandle)"
test "$(fdtget "$test_dir/fixture.dtb" "$flash" compatible)" = "jedec,spi-nor"
test "$(read_cell "$flash" reg)" = 0
test "$(read_cell "$flash" spi-max-frequency)" = 24000000
test "$(read_cell "$flash" spi-rx-bus-width)" = 4
test "$(read_cell "$flash" spi-tx-bus-width)" = 1
test "$(read_cell "$flash" vcc-supply)" = "$(read_cell "$(symbol host_3v3_s0)" phandle)"
pinconf=$(read_cell "$(symbol pcfg_pull_up_drv_level_2)" phandle)
test "$(read_cell "$(symbol fspim2_pins)" rockchip,pins)" = "3 5 5 $pinconf 3 20 2 $pinconf 3 0 5 $pinconf 3 1 5 $pinconf 3 2 5 $pinconf 3 3 5 $pinconf"
echo "PCIe power, x4 M1 CLKREQ/WAKE with external pull-ups, FSPI mux, six pins, CS0, 24 MHz, 1-1-4 capability and the common 3.3 V supply verified in the compiled DTB."
