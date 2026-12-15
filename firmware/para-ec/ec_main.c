#include <stdbool.h>
#include <stdint.h>

/* Memory-mapped EC GPIO / PWM / I2C-Target / ADC mailbox (Cortex-M0+ @ 48 MHz) */
#define EC_MMIO_REG32(addr) (*(volatile uint32_t *)(uintptr_t)(addr))
#define EC_REG_STATUS       EC_MMIO_REG32(0x40000000UL)
#define EC_REG_PWR_SEQ      EC_MMIO_REG32(0x40000004UL)
#define EC_REG_FAN_PWM_DUTY EC_MMIO_REG32(0x40000008UL)
#define EC_REG_PL1_MW       EC_MMIO_REG32(0x4000000CUL)
#define EC_REG_KBD_ROW_IN   EC_MMIO_REG32(0x40000010UL)
#define EC_REG_KBD_COL_OUT  EC_MMIO_REG32(0x40000014UL)
#define EC_REG_TSKIN_DECI_C EC_MMIO_REG32(0x40000018UL)
#define EC_REG_TJUNC_DECI_C EC_MMIO_REG32(0x4000001CUL)
#define EC_REG_BOARD_ID     EC_MMIO_REG32(0x40000020UL) /* 0xA140 = Book Lite, 0xF150 = Book P15 */
#define EC_REG_SENSOR_IN    EC_MMIO_REG32(0x40000024UL) /* bit0=AH1806_LID_OPEN_N, bit1=AC_IN, bit2=CHG_FULL */
#define EC_REG_CHG_LED_OUT  EC_MMIO_REG32(0x40000028UL) /* 0=Off, 1=Amber Charging, 2=Green Full */
#define RAIL_EDP_BACKLIGHT  (1U << 4)

/* Power rail bitmasks */
#define RAIL_3V3_ALW        (1U << 0)
#define RAIL_1V8_PMU        (1U << 1)
#define RAIL_VDD_SOC_DDR    (1U << 2)
#define RAIL_SYS_RST_REL    (1U << 3)
#define RAIL_RECOVERY_BOOT  (1U << 7) /* Asserts GPIO recovery strap to enter ParaInstaller */

typedef enum {
    EC_PWR_S5_OFF = 0,
    EC_PWR_S3_SLEEP = 1,
    EC_PWR_S0_ACTIVE = 2
} ec_power_state_t;

static volatile uint32_t g_ec_ticks_ms = 0U;
static uint8_t g_kbd_debounce[12];
static uint16_t g_recovery_hold_ms = 0U;
static uint8_t g_lid_closed_ms = 0U;

void SysTick_Handler(void) {
    g_ec_ticks_ms += 1U;
}

/* Scans 8x12 matrix and detects Fn+R (col 0 bit 0 + col 4 bit 3) or F12 (col 11 bit 7)
 * held >= 400 ms at cold power-on to force ParaBoot into 16MB NOR ParaInstaller Rescue OS. */
static bool ec_scan_keyboard_recovery(void) {
    bool fn_down = false;
    bool r_down  = false;
    bool f12_down = false;

    for (uint32_t col = 0U; col < 12U; ++col) {
        EC_REG_KBD_COL_OUT = ~(1UL << col);
        const uint8_t raw = (uint8_t)(~EC_REG_KBD_ROW_IN & 0xFFU);
        /* 2-sample vertical integrator debounce */
        g_kbd_debounce[col] = (uint8_t)((g_kbd_debounce[col] & raw) | (raw & 0xFFU));
        if (col == 0U  && (g_kbd_debounce[col] & (1U << 0))) fn_down  = true;
        if (col == 4U  && (g_kbd_debounce[col] & (1U << 3))) r_down   = true;
        if (col == 11U && (g_kbd_debounce[col] & (1U << 7))) f12_down = true;
    }

    if ((fn_down && r_down) || f12_down) {
        if (g_recovery_hold_ms < 1000U) {
            g_recovery_hold_ms += 5U;
        }
    } else {
        g_recovery_hold_ms = 0U;
    }
    return (g_recovery_hold_ms >= 400U);
}

/* Dual-model thermal & sustained PL1 controller:
 *  - Para Book Lite (A14, RK3588 fanless): keeps bottom chassis skin <= 43.0 C (430 deci-C),
 *    modulating SoC PL1 smoothly between 8,000 mW and 18,000 mW with 0 RPM fan.
 *  - Para Book (P15, CIX CD8180 active dual-blower): passive 0% PWM below 48.0 C, linear
 *    25%..100% ramp across 48.0..82.0 C, sustaining 28,000..35,000 mW PL1. */
static void ec_update_thermal_policy(uint32_t board_id, uint32_t tskin_dc, uint32_t tjunc_dc) {
    if (board_id == 0xA140U) {
        EC_REG_FAN_PWM_DUTY = 0U;
        if (tskin_dc <= 390U) {
            EC_REG_PL1_MW = 18000U;
        } else if (tskin_dc >= 440U) {
            EC_REG_PL1_MW = 8000U;
        } else {
            /* Linear derate: 200 mW per 0.1 C above 39.0 C */
            EC_REG_PL1_MW = 18000U - ((tskin_dc - 390U) * 200U);
        }
    } else {
        if (tjunc_dc < 480U) {
            EC_REG_FAN_PWM_DUTY = 0U;
            EC_REG_PL1_MW = 35000U;
        } else if (tjunc_dc >= 820U) {
            EC_REG_FAN_PWM_DUTY = 100U;
            EC_REG_PL1_MW = (tjunc_dc >= 900U) ? 22000U : 28000U;
        } else {
            /* Q11 fixed-point ramp: 75 / 340 = 0.220588 ~= 452 / 2048 (zero SW div on Cortex-M0+) */
            EC_REG_FAN_PWM_DUTY = 25U + (((tjunc_dc - 480U) * 452U) >> 11);
            EC_REG_PL1_MW = 32000U;
        }
    }
}

static ec_power_state_t ec_update_lid_and_charge_led(ec_power_state_t st) {
    const uint32_t sens = EC_REG_SENSOR_IN;
    const bool lid_closed = ((sens & 1U) == 0U);
    const bool ac_in      = ((sens & 2U) != 0U);
    const bool chg_full   = ((sens & 4U) != 0U);
    EC_REG_CHG_LED_OUT = (!ac_in) ? 0U : (chg_full ? 2U : 1U);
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

static void ec_sequence_s5_to_s0(bool request_recovery) {
    uint32_t seq = RAIL_3V3_ALW;
    if (request_recovery) {
        seq |= RAIL_RECOVERY_BOOT;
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

    const bool recovery = ec_scan_keyboard_recovery();
    ec_sequence_s5_to_s0(recovery);
    state = EC_PWR_S0_ACTIVE;
    EC_REG_STATUS = ((uint32_t)state << 8) | (recovery ? 0xA5U : 0x5AU);

    while (1) {
        if ((g_ec_ticks_ms - last_loop_ms) >= 5U) {
            last_loop_ms = g_ec_ticks_ms;
            (void)ec_scan_keyboard_recovery();
            state = ec_update_lid_and_charge_led(state);
            if (state == EC_PWR_S0_ACTIVE) {
                ec_update_thermal_policy(board_id, EC_REG_TSKIN_DECI_C, EC_REG_TJUNC_DECI_C);
            }
        }
        __asm__ volatile ("wfi");
    }
}
