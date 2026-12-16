#include "para_hal.h"

uint32_t para_pd_make_fixed_pdo(uint32_t mv, uint32_t ma) {
    /* USB-PD Rev 3.0 Fixed Supply PDO:
     * Bits [31:30] = 00b (Fixed), Bits [19:10] = Voltage in 50mV units, Bits [9:0] = Current in 10mA units */
    const uint32_t v50 = (mv / 50U) & 0x3FFU;
    const uint32_t i10 = (ma / 10U) & 0x3FFU;
    return (v50 << 10) | i10;
}

int para_pd_select_rdo(
    const uint32_t *src_pdos,
    size_t pdo_count,
    uint32_t max_allowed_mv,
    uint32_t target_mw,
    para_pd_contract_t *out
) {
    if (!src_pdos || pdo_count == 0U || !out) {
        return -1;
    }

    uint8_t  best_pos = 0U;
    uint32_t best_mv  = 0U;
    uint32_t best_ma  = 0U;
    uint32_t best_mw  = 0U;

    for (size_t idx = 0; idx < pdo_count && idx < 7U; ++idx) {
        const uint32_t pdo = src_pdos[idx];
        const uint32_t pdo_type = (pdo >> 30) & 0x3U;
        if (pdo_type != 0U) {
            continue; /* Evaluate Fixed Supply PDOs strictly for deterministic DC rail limits */
        }
        const uint32_t mv = ((pdo >> 10) & 0x3FFU) * 50U;
        const uint32_t ma = (pdo & 0x3FFU) * 10U;
        if (mv == 0U || mv > max_allowed_mv) {
            continue;
        }
        const uint32_t mw = (mv / 100U) * (ma / 10U); /* Safe against 32-bit overflow up to 100W+ */
        if (mw > best_mw || (mw == best_mw && mv > best_mv)) {
            best_pos = (uint8_t)(idx + 1U);
            best_mv  = mv;
            best_ma  = ma;
            best_mw  = mw;
        }
    }

    if (best_pos == 0U) {
        out->selected_pos   = 0U;
        out->voltage_mv     = 0U;
        out->max_current_ma = 0U;
        out->power_mw       = 0U;
        out->rdo_raw        = 0U;
        out->cap_mismatch   = true;
        return -2;
    }

    const bool mismatch = (best_mw < target_mw);
    uint32_t op_ma = (best_mv > 0U) ? ((target_mw * 1000U) / best_mv) : best_ma;
    if (op_ma > best_ma || mismatch) {
        op_ma = best_ma;
    }

    const uint32_t op_10ma  = (op_ma / 10U) & 0x3FFU;
    const uint32_t max_10ma = (best_ma / 10U) & 0x3FFU;

    /* USB-PD Fixed RDO layout:
     * [30:28] Object position (1..7)
     * [26]    Capability Mismatch
     * [25]    USB Communications Capable (1)
     * [24]    No USB Suspend (1)
     * [19:10] Operating current in 10mA units
     * [9:0]   Max operating current in 10mA units */
    uint32_t rdo = ((uint32_t)best_pos << 28) |
                   (1U << 25) |
                   (1U << 24) |
                   (op_10ma << 10) |
                   max_10ma;
    if (mismatch) {
        rdo |= (1U << 26);
    }

    out->selected_pos   = best_pos;
    out->voltage_mv     = best_mv;
    out->max_current_ma = best_ma;
    out->power_mw       = best_mw;
    out->rdo_raw        = rdo;
    out->cap_mismatch   = mismatch;
    return 0;
}

int para_dp_altmode_evaluate(
    uint16_t partner_svid,
    uint32_t partner_dp_cap_vdo,
    bool prefer_usb3_concurrency,
    bool cc2_active,
    para_dp_altmode_plan_t *out
) {
    if (!out) {
        return -1;
    }
    out->pin_assign        = PARA_DP_USB3_ONLY;
    out->dp_lanes          = 0U;
    out->usb3_simultaneous = true;
    out->mux_amsel         = 0U;
    out->mux_pol           = cc2_active ? 1U : 0U;
    out->vdm_enter_hdr     = 0U;
    out->vdm_dp_cfg_hdr    = 0U;
    out->vdm_dp_cfg_vdo    = 0U;

    if (partner_svid != PARA_PD_SVID_VESA_DP) {
        return -2;
    }

    /* VESA DP Alt-Mode Capability VDO (UFP_D sink / adapter capabilities):
     * Bits [1:0]  Port Capability: bit 0 = UFP_D capable (Display sink / Para Line HDMI)
     * Bit  [2]    Signaling: 1 = DP v1.3 / v1.2 HBR2 transport
     * Bit  [6]    Receptacle indication (0 = plug like Para Line HDMI, 1 = receptacle monitor/dock)
     * Bits [15:8] UFP_D Pin Assignments supported when receptacle=0 (plug)
     * Bits [23:16] UFP_D Pin Assignments supported when receptacle=1 */
    const bool is_ufp_d_capable = (partner_dp_cap_vdo & 0x01U) != 0U;
    if (!is_ufp_d_capable) {
        return -3;
    }

    const bool is_receptacle = (partner_dp_cap_vdo & (1U << 6)) != 0U;
    uint32_t ufp_pins = ((partner_dp_cap_vdo >> 8) & 0xFFU);
    if (is_receptacle && (((partner_dp_cap_vdo >> 16) & 0xFFU) != 0U)) {
        ufp_pins |= ((partner_dp_cap_vdo >> 16) & 0xFFU);
    }

    para_dp_pin_assign_t chosen = PARA_DP_USB3_ONLY;
    if (prefer_usb3_concurrency && (ufp_pins & (uint32_t)PARA_DP_PIN_D_2LANE_USB3)) {
        chosen = PARA_DP_PIN_D_2LANE_USB3;
    } else if (ufp_pins & (uint32_t)PARA_DP_PIN_C_4LANE) {
        chosen = PARA_DP_PIN_C_4LANE;
    } else if (ufp_pins & (uint32_t)PARA_DP_PIN_E_4LANE_DONGLE) {
        chosen = PARA_DP_PIN_E_4LANE_DONGLE;
    } else if (ufp_pins & (uint32_t)PARA_DP_PIN_D_2LANE_USB3) {
        chosen = PARA_DP_PIN_D_2LANE_USB3;
    }

    if (chosen == PARA_DP_USB3_ONLY) {
        return -4;
    }

    /* Structured VDM Header (Rev 2.0/3.0):
     * [31:16] SVID = 0xFF01 | [15] Structured=1 | [14:13] VDM Ver=01b (2.0)
     * [10:8]  Object Pos = 1 | [7:6] CmdType=00b (REQ) | [4:0] Command (0x04=EnterMode, 0x11=DP_Config) */
    const uint32_t vdm_base = ((uint32_t)PARA_PD_SVID_VESA_DP << 16) |
                              (1U << 15) |
                              (1U << 13) |
                              (1U << 8);

    out->pin_assign        = chosen;
    out->dp_lanes          = (chosen == PARA_DP_PIN_D_2LANE_USB3) ? 2U : 4U;
    out->usb3_simultaneous = (chosen == PARA_DP_PIN_D_2LANE_USB3);
    out->mux_amsel         = (chosen == PARA_DP_PIN_D_2LANE_USB3) ? 1U : 2U;
    out->vdm_enter_hdr     = vdm_base | 0x04U;
    out->vdm_dp_cfg_hdr    = vdm_base | 0x11U;
    /* VESA DP Configure VDO:
     * [1:0] = 10b (Configure UFP_U as UFP_D sink)
     * [5:2] = 0001b (DP v1.3 / HBR2 signaling)
     * [15:8] = Selected UFP_D Pin Assignment bitmask (C=0x04, D=0x08, E=0x10) */
    out->vdm_dp_cfg_vdo    = 0x02U | (0x01U << 2) | ((uint32_t)chosen << 8);
    return 0;
}
