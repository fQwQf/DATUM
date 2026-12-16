/*
 * Para Book Lite (A14, RK3588 Fanless VC) & Para Book (P15, CIX CD8180 Dual-Blower)
 * STM32G431GBU6 (UFQFPN-28 4x4 mm, LCSC C529463, 170 MHz Cortex-M4F) Minimal Fallback HAL
 * & Wire-Compatible `para.ec.ctrl` ("PEC1") SLIP RPC Verifier.
 *
 * NOTE: Production laptops run full `A20OS PROFILE=mcu` (`ARCH=armv7m BOARD=para-ec`),
 * tracked alongside this minimal bringup HAL as `para_ec_a20os_mcu.bin` (64,716 B).
 */
#include <stdbool.h>
#include <stdint.h>

#define EC_MMIO_REG32(addr) (*(volatile uint32_t *)(uintptr_t)(addr))
#define EC_REG_STATUS       EC_MMIO_REG32(0x40000000UL)
#define EC_REG_PWR_SEQ      EC_MMIO_REG32(0x40000004UL)
#define EC_REG_FAN_PWM_DUTY EC_MMIO_REG32(0x40000008UL)
#define EC_REG_PL1_MW       EC_MMIO_REG32(0x4000000CUL)
#define EC_REG_KBD_ROW_IN   EC_MMIO_REG32(0x40000010UL)
#define EC_REG_KBD_COL_OUT  EC_MMIO_REG32(0x40000014UL)
#define EC_REG_TSKIN_DECI_C EC_MMIO_REG32(0x40000018UL)
#define EC_REG_TJUNC_DECI_C EC_MMIO_REG32(0x4000001CUL)
#define EC_REG_BOARD_ID     EC_MMIO_REG32(0x40000020UL) /* 0xA140 = Book Lite, 0xF150 = Book */
#define EC_REG_SENSOR_IN    EC_MMIO_REG32(0x40000024UL) /* bit0=HALL_LID_OPEN, bit1=AC_IN, bit2=CHG_FULL, bit3=SW_PWRON_N */
#define EC_REG_CHG_LED_OUT  EC_MMIO_REG32(0x40000028UL)
#define EC_REG_SLIP_RX_WORD EC_MMIO_REG32(0x4000002CUL)

#define RAIL_3V3_ALW        (1U << 0)
#define RAIL_1V8_PMU        (1U << 1)
#define RAIL_VDD_SOC_DDR    (1U << 2)
#define RAIL_SYS_RST_REL    (1U << 3)
#define RAIL_EDP_BACKLIGHT  (1U << 4)
#define RAIL_TOWBOOT_UMS    (1U << 6) /* Fn+U cold-boot Tow-Boot USB Mass Storage latch */
#define RAIL_RECOVERY_BOOT  (1U << 7) /* Fn+R / F12 cold-boot A20OS ParaInstaller latch */

#define PARA_EC_RPC_MAGIC   0x50454331UL /* "PEC1" A20OS `para.ec.ctrl` Leaf RPC frame */

typedef enum {
    EC_BOOT_NORMAL = 0,
    EC_BOOT_RESCUE_A20OS = 1,
    EC_BOOT_TOWBOOT_UMS = 2
} ec_boot_latch_t;

typedef enum {
    EC_PWR_S5_OFF = 0,
    EC_PWR_S3_SLEEP = 1,
    EC_PWR_S0_ACTIVE = 2
} ec_power_state_t;

static volatile uint32_t g_ec_ticks_ms = 0U;
static uint8_t g_kbd_debounce[12];
static uint16_t g_chord_hold_ms = 0U;
static uint8_t g_lid_closed_ms = 0U;
static uint8_t g_presence_debounce_ms = 0U;
static uint32_t g_presence_events = 0U;

void SysTick_Handler(void) {
    g_ec_ticks_ms += 1U;
}

static ec_boot_latch_t ec_scan_keyboard_boot_chord(void) {
    bool fn_down = false;
    bool r_down  = false;
    bool u_down  = false;
    bool f12_down = false;

    for (uint32_t col = 0U; col < 12U; ++col) {
        EC_REG_KBD_COL_OUT = ~(1UL << col);
        const uint8_t raw = (uint8_t)(~EC_REG_KBD_ROW_IN & 0xFFU);
        g_kbd_debounce[col] = (uint8_t)((g_kbd_debounce[col] & raw) | raw);
        if (col == 0U  && (g_kbd_debounce[col] & (1U << 0))) fn_down  = true;
        if (col == 4U  && (g_kbd_debounce[col] & (1U << 3))) r_down   = true;
        if (col == 6U  && (g_kbd_debounce[col] & (1U << 4))) u_down   = true;
        if (col == 11U && (g_kbd_debounce[col] & (1U << 7))) f12_down = true;
    }

    if ((fn_down && (r_down || u_down)) || f12_down) {
        if (g_chord_hold_ms < 1000U) {
            g_chord_hold_ms += 5U;
        }
    } else {
        g_chord_hold_ms = 0U;
    }
    if (g_chord_hold_ms >= 400U) {
        return (fn_down && u_down) ? EC_BOOT_TOWBOOT_UMS : EC_BOOT_RESCUE_A20OS;
    }
    return EC_BOOT_NORMAL;
}

static void ec_update_thermal_policy(uint32_t board_id, uint32_t tskin_dc, uint32_t tjunc_dc) {
    if (board_id == 0xA140U) {
        /* Para Book Lite (A14, RK3588 Fanless Copper VC): 43.0 C skin-temp loop, 8..18 W PL1 */
        EC_REG_FAN_PWM_DUTY = 0U;
        if (tskin_dc <= 390U) {
            EC_REG_PL1_MW = 18000U;
        } else if (tskin_dc >= 440U) {
            EC_REG_PL1_MW = 8000U;
        } else {
            EC_REG_PL1_MW = 18000U - ((tskin_dc - 390U) * 200U);
        }
    } else {
        /* Para Book (P15, CIX CD8180 12-Core Dual-Blower): 25 kHz TIM1 PWM, 35 W PL1 */
        if (tjunc_dc < 480U) {
            EC_REG_FAN_PWM_DUTY = 0U;
            EC_REG_PL1_MW = 35000U;
        } else if (tjunc_dc >= 820U) {
            EC_REG_FAN_PWM_DUTY = 100U;
            EC_REG_PL1_MW = (tjunc_dc >= 900U) ? 22000U : 28000U;
        } else {
            EC_REG_FAN_PWM_DUTY = 25U + (((tjunc_dc - 480U) * 75U) / 340U);
            EC_REG_PL1_MW = 35000U;
        }
    }
}

static ec_power_state_t ec_update_lid_presence_and_led(ec_power_state_t st) {
    const uint32_t sens = EC_REG_SENSOR_IN;
    const bool lid_closed  = ((sens & 1U) == 0U);
    const bool ac_in       = ((sens & 2U) != 0U);
    const bool chg_full    = ((sens & 4U) != 0U);
    const bool pwron_press = ((sens & 8U) == 0U);

    EC_REG_CHG_LED_OUT = (!ac_in) ? 0U : (chg_full ? 2U : 1U);

    if (pwron_press) {
        if (g_presence_debounce_ms < 40U) {
            g_presence_debounce_ms += 5U;
            if (g_presence_debounce_ms == 40U) {
                g_presence_events += 1U;
            }
        }
    } else {
        g_presence_debounce_ms = 0U;
    }

    if (lid_closed) {
        if (g_lid_closed_ms < 50U) g_lid_closed_ms += 5U;
        if (g_lid_closed_ms >= 50U && st == EC_PWR_S0_ACTIVE) {
            EC_REG_PWR_SEQ &= ~RAIL_EDP_BACKLIGHT;
            EC_REG_FAN_PWM_DUTY = 0U;
            return EC_PWR_S3_SLEEP;
        }
    } else {
        g_lid_closed_ms = 0U;
        if (st == EC_PWR_S3_SLEEP) {
            EC_REG_PWR_SEQ |= RAIL_EDP_BACKLIGHT;
            return EC_PWR_S0_ACTIVE;
        }
    }
    return st;
}

static void ec_sequence_s5_to_s0(ec_boot_latch_t latch) {
    uint32_t seq = RAIL_3V3_ALW;
    if (latch == EC_BOOT_RESCUE_A20OS) {
        seq |= RAIL_RECOVERY_BOOT;
    } else if (latch == EC_BOOT_TOWBOOT_UMS) {
        seq |= RAIL_TOWBOOT_UMS;
    }
    EC_REG_PWR_SEQ = seq;
    seq |= RAIL_1V8_PMU;
    EC_REG_PWR_SEQ = seq;
    seq |= RAIL_VDD_SOC_DDR;
    EC_REG_PWR_SEQ = seq;
    seq |= (RAIL_SYS_RST_REL | RAIL_EDP_BACKLIGHT);
    EC_REG_PWR_SEQ = seq;
}

int ec_main(void) {
    ec_power_state_t state = EC_PWR_S5_OFF;
    const uint32_t board_id = EC_REG_BOARD_ID;
    uint32_t last_loop_ms = 0U;

    const ec_boot_latch_t latch = ec_scan_keyboard_boot_chord();
    ec_sequence_s5_to_s0(latch);
    state = EC_PWR_S0_ACTIVE;
    EC_REG_STATUS = ((uint32_t)state << 8) | ((uint32_t)latch & 0xFFU);

    while (1) {
        if ((g_ec_ticks_ms - last_loop_ms) >= 5U) {
            last_loop_ms = g_ec_ticks_ms;
            (void)ec_scan_keyboard_boot_chord();
            state = ec_update_lid_presence_and_led(state);
            if (EC_REG_SLIP_RX_WORD == PARA_EC_RPC_MAGIC) {
                EC_REG_STATUS ^= (1UL << 16) | (g_presence_events << 24);
            }
            if (state == EC_PWR_S0_ACTIVE) {
                ec_update_thermal_policy(board_id, EC_REG_TSKIN_DECI_C, EC_REG_TJUNC_DECI_C);
            }
        }
        __asm__ volatile ("wfi");
    }
}
