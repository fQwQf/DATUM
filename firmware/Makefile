# Para Open-Hardware Full-Stack Firmware Build & Verification Makefile
# Builds & verifies:
#   1. C11 HAL + ARM64 board daemon (aarch64-linux-gnu-gcc + qemu-aarch64)
#   2. Bare-metal Cortex-M0+ Laptop EC firmware (arm-none-eabi-gcc -> .elf + .bin)
#   3. Rust 2021 ParaBoot & ParaInstaller (<450 KB stripped + C11 FFI unit tests + 16MB NOR image)
#   4. All 6 Host Device Trees (dtc -> .dtb)

BUILD_DIR ?= /tmp/para_fw_build
CARGO_TARGET_DIR ?= /tmp/para_cargo_target

DTS_LIST := \
	../Card/firmware/para-card-rk3572.dts \
	../Box/firmware/para-box-rk3572.dts \
	../Box/firmware/para-box-r3572a.dts \
	../Cube/firmware/para-cube-cd8180.dts \
	../A14/firmware/para-book-lite-rk3588.dts \
	../P15/firmware/para-book-cd8180.dts

.PHONY: all check hal-arm64 ec-cm0 rust-paraboot dtbs clean

all: check

hal-arm64:
	@mkdir -p $(BUILD_DIR)
	aarch64-linux-gnu-gcc -std=c11 -O2 -static -Wall -Wextra -Werror \
		-Ihal-c/include \
		hal-c/src/sbu_mux_hal.c hal-c/src/fusb302_pd.c hal-c/src/ups_sata_pwr.c hal-c/src/board_daemon_main.c \
		-o $(BUILD_DIR)/para-board-daemon-aarch64
	qemu-aarch64 $(BUILD_DIR)/para-board-daemon-aarch64 --self-test

ec-cm0:
	@mkdir -p $(BUILD_DIR)
	arm-none-eabi-gcc -std=c11 -mcpu=cortex-m0plus -mthumb -Os \
		-ffreestanding -nostdlib -Wall -Wextra -Werror \
		-Wl,-T,para-ec/linker.ld -Wl,--gc-sections \
		para-ec/startup_cm0.c para-ec/ec_main.c \
		-o $(BUILD_DIR)/para_ec_cortexm0.elf
	arm-none-eabi-objcopy -O binary $(BUILD_DIR)/para_ec_cortexm0.elf $(BUILD_DIR)/para_ec_cortexm0.bin
	arm-none-eabi-size $(BUILD_DIR)/para_ec_cortexm0.elf

rust-paraboot:
	@mkdir -p $(BUILD_DIR)
	CARGO_TARGET_DIR=$(CARGO_TARGET_DIR) cargo test --manifest-path paraboot-rs/Cargo.toml --release
	CARGO_TARGET_DIR=$(CARGO_TARGET_DIR) cargo build --manifest-path paraboot-rs/Cargo.toml --release
	cp $(CARGO_TARGET_DIR)/release/parainstaller $(BUILD_DIR)/parainstaller
	cp $(CARGO_TARGET_DIR)/release/paraboot-mkimage $(BUILD_DIR)/paraboot-mkimage
	strip $(BUILD_DIR)/parainstaller
	$(BUILD_DIR)/parainstaller --self-test
	$(BUILD_DIR)/paraboot-mkimage --rescue-bin $(BUILD_DIR)/parainstaller -o $(BUILD_DIR)/paraboot_16mb_factory.bin

dtbs:
	@mkdir -p $(BUILD_DIR)/dtb
	@for dts in $(DTS_LIST); do \
		base=$$(basename $$dts .dts); \
		dtc -I dts -O dtb -Wno-unit_address_vs_reg -o $(BUILD_DIR)/dtb/$$base.dtb $$dts; \
	done

check: hal-arm64 ec-cm0 rust-paraboot dtbs
	@echo "[ALL PARA FIRMWARE TARGETS BUILT & VERIFIED CLEANLY]"

clean:
	rm -rf $(BUILD_DIR)
