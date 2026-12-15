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
