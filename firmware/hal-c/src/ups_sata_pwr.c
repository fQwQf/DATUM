#include "para_hal.h"

static uint8_t estimate_2s_liion_soc(uint32_t vbat_mv) {
    /* Piecewise-linear 2S Li-Ion resting/light-load SOC curve: 6000 mV (0%) .. 8300 mV (100%) */
    if (vbat_mv <= 6000U) {
        return 0U;
    }
    if (vbat_mv >= 8300U) {
        return 100U;
    }
    return (uint8_t)(((vbat_mv - 6000U) * 100U) / 2300U);
}

para_pwron_action_t para_pwron_button_eval(uint32_t hold_ms) {
    if (hold_ms >= 8000U) return PARA_KEY_PMIC_HARD_OFF;
    if (hold_ms >= 4000U) return PARA_KEY_ENTER_RESCUE_OS;
    if (hold_ms >= 80U && hold_ms <= 2500U) return PARA_KEY_GRACEFUL_SHUTDOWN;
    return PARA_KEY_NO_ACTION;
}

bool para_buzzer_should_chirp(bool on_battery_ups, bool storage_degraded, bool user_muted) {
    if (user_muted) return false;
    return on_battery_ups || storage_degraded;
}

void para_ups_step(const para_ups_sample_t *sample, para_ups_action_t *out) {
    if (!sample || !out) {
        return;
    }

    const uint8_t soc = (sample->vbat_2s_mv == 0U) ? 0U : estimate_2s_liion_soc(sample->vbat_2s_mv);
    const bool on_batt = (sample->vbat_2s_mv != 0U) && (!sample->ac_vbus_present);

    out->on_battery_ups            = on_batt;
    out->estimated_soc_pct         = soc;
    out->trigger_graceful_shutdown = on_batt && (soc <= PARA_UPS_SHUTDOWN_SOC_PCT);

    if (!sample->sata_enable_req || out->trigger_graceful_shutdown) {
        out->sata_bay0_en = false;
        out->sata_bay1_en = false;
        return;
    }

    const bool rail_ok = (sample->rail_12v_mv >= PARA_SATA_MIN_12V_RAIL_MV);
    out->sata_bay0_en = rail_ok;
    out->sata_bay1_en = rail_ok && (sample->elapsed_ms >= PARA_SATA_STAGGER_MS);
}

int para_hal_run_selftest(void) {
    para_sbu_decision_t d;

    /* 1. C1 SBU 0-deg & 180-deg DAM detection + 24V OVP fault override */
    para_sbu_evaluate(PARA_PORT_C1_UART2, 1620U, 690U, true, &d);
    if (d.state != PARA_SBU_DAM_0DEG || d.tmux_en_n != 0U || d.tmux_sel != 0U) return 1;

    para_sbu_evaluate(PARA_PORT_C2_CAN0_FD, 690U, 1620U, true, &d);
    if (d.state != PARA_SBU_DAM_180DEG || d.tmux_en_n != 0U || d.tmux_sel != 1U) return 2;

    para_sbu_evaluate(PARA_PORT_C1_UART2, 1620U, 690U, false, &d);
    if (d.state != PARA_SBU_OVP_LOCKOUT || d.tmux_en_n != 1U) return 3;

    para_sbu_evaluate(PARA_PORT_C1_UART2, 1650U, 0U, true, &d);
    if (d.state != PARA_SBU_ISOLATED || d.tmux_en_n != 1U) return 4;

    /* 2. USB-PD 3.0 PDO selection (Para Card 20V full PD via 28V TPS54302DDCR) */
    const uint32_t pdos[5] = {
        para_pd_make_fixed_pdo( 5000U, 3000U),
        para_pd_make_fixed_pdo( 9000U, 3000U),
        para_pd_make_fixed_pdo(12000U, 3000U),
        para_pd_make_fixed_pdo(15000U, 3000U),
        para_pd_make_fixed_pdo(20000U, 3250U)
    };
    para_pd_contract_t contract;
    if (para_pd_select_rdo(pdos, 5U, PARA_CARD_MAX_PD_MV, 15000U, &contract) != 0) return 5;
    if (contract.selected_pos != 5U || contract.voltage_mv != 20000U || contract.cap_mismatch) return 6;
    if (para_pwron_button_eval(350U) != PARA_KEY_GRACEFUL_SHUTDOWN) return 10;
    if (para_pwron_button_eval(4500U) != PARA_KEY_ENTER_RESCUE_OS) return 11;
    if (!para_buzzer_should_chirp(true, false, false) || para_buzzer_should_chirp(true, true, true)) return 12;

    /* 2B. Para Card C3 VESA DisplayPort Alt-Mode (SVID 0xFF01):
     *     (a) Para Line HDMI (CS5265AN / GSV2201D plug advertising Pin C/E = 0x1405, flipped CC2)
     *         -> 4-Lane DP HBR2 4K@60Hz (Pin C), mux_amsel=2, mux_pol=1
     *     (b) Para Hub multi-function dock (receptacle advertising Pin C/D = 0x0C45, USB3 preferred)
     *         -> 2-Lane DP + 5Gbps USB3 simultaneous (Pin D), mux_amsel=1, mux_pol=0 */
    para_dp_altmode_plan_t dp_hdmi, dp_hub;
    if (para_dp_altmode_evaluate(PARA_PD_SVID_VESA_DP, 0x00001405U, false, true, &dp_hdmi) != 0) return 13;
    if (dp_hdmi.pin_assign != PARA_DP_PIN_C_4LANE || dp_hdmi.dp_lanes != 4U ||
        dp_hdmi.usb3_simultaneous || dp_hdmi.mux_amsel != 2U || dp_hdmi.mux_pol != 1U) return 14;
    if (para_dp_altmode_evaluate(PARA_PD_SVID_VESA_DP, 0x00000C45U, true, false, &dp_hub) != 0) return 15;
    if (dp_hub.pin_assign != PARA_DP_PIN_D_2LANE_USB3 || dp_hub.dp_lanes != 2U ||
        !dp_hub.usb3_simultaneous || dp_hub.mux_amsel != 1U || dp_hub.mux_pol != 0U) return 16;

    /* 3. Para Cube staggered 1400ms dual-SATA spin-up + BQ25798 low-SOC shutdown */
    para_ups_sample_t s0 = { true, 8100U, 500, 12020U, 450U, true };
    para_ups_action_t a0;
    para_ups_step(&s0, &a0);
    if (!a0.sata_bay0_en || a0.sata_bay1_en) return 7;

    s0.elapsed_ms = 1450U;
    para_ups_step(&s0, &a0);
    if (!a0.sata_bay0_en || !a0.sata_bay1_en) return 8;

    para_ups_sample_t s_low = { false, 6200U, -2400, 11900U, 5000U, true };
    para_ups_step(&s_low, &a0);
    if (!a0.on_battery_ups || !a0.trigger_graceful_shutdown || a0.sata_bay0_en) return 9;

    return 0;
}
