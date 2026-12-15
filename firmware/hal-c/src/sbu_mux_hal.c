#include "para_hal.h"

/* Rockchip RK3572 BUS_IOC register offsets (base 0xFD5F8000) */
#define RK3572_IOC_GPIO0B_IOMUX_H  0x000CU /* GPIO0_B5 (UART2_TX_M0), GPIO0_B6 (UART2_RX_M0) */
#define RK3572_IOC_GPIO0C_IOMUX_L  0x0010U /* GPIO0_C1 (CAN0_TX_M0),  GPIO0_C2 (CAN0_RX_M0)  */

static bool in_window(uint32_t mv, uint32_t lo, uint32_t hi) {
    return (mv >= lo) && (mv <= hi);
}

static void fill_iomux(para_c_port_t port, bool active, uint32_t *reg_off, uint32_t *hiword) {
    if (port == PARA_PORT_C1_UART2) {
        *reg_off = RK3572_IOC_GPIO0B_IOMUX_H;
        /* Bits [7:4] = GPIO0_B5 func, Bits [11:8] = GPIO0_B6 func; func 1 = UART2_M0, 0 = GPIO Hi-Z */
        const uint32_t mask = (0xFU << 4) | (0xFU << 8);
        const uint32_t val  = active ? ((0x1U << 4) | (0x1U << 8)) : 0x0U;
        *hiword = (mask << 16) | val;
    } else {
        *reg_off = RK3572_IOC_GPIO0C_IOMUX_L;
        /* Bits [7:4] = GPIO0_C1 func, Bits [11:8] = GPIO0_C2 func; func 2 = CAN0_M0, 0 = GPIO Hi-Z */
        const uint32_t mask = (0xFU << 4) | (0xFU << 8);
        const uint32_t val  = active ? ((0x2U << 4) | (0x2U << 8)) : 0x0U;
        *hiword = (mask << 16) | val;
    }
}

void para_sbu_evaluate(
    para_c_port_t port,
    uint32_t cc1_mv,
    uint32_t cc2_mv,
    bool tpd2s300_flt_n,
    para_sbu_decision_t *out
) {
    if (!out) {
        return;
    }

    /* 1. Highest priority: TPD2S300 active-low OVP fault (<50ns hardware clamp + SW latch) */
    if (!tpd2s300_flt_n) {
        out->state = PARA_SBU_OVP_LOCKOUT;
        out->tmux_en_n = 1U;
        out->tmux_sel  = 0U;
        fill_iomux(port, false, &out->iomux_reg_off, &out->iomux_hiword);
        return;
    }

    /* 2. Check asymmetric Debug-Accessory signature:
     *    0 deg   -> CC1 sees 5.1k window, CC2 sees 2.2k window (ratio ~2.32x)
     *    180 deg -> CC1 sees 2.2k window, CC2 sees 5.1k window */
    const bool deg0 = in_window(cc1_mv, PARA_CC_5K1_MIN_MV, PARA_CC_5K1_MAX_MV) &&
                      in_window(cc2_mv, PARA_CC_2K2_MIN_MV, PARA_CC_2K2_MAX_MV) &&
                      (cc1_mv > (cc2_mv * 17U) / 10U);

    const bool deg180 = in_window(cc2_mv, PARA_CC_5K1_MIN_MV, PARA_CC_5K1_MAX_MV) &&
                        in_window(cc1_mv, PARA_CC_2K2_MIN_MV, PARA_CC_2K2_MAX_MV) &&
                        (cc2_mv > (cc1_mv * 17U) / 10U);

    if (deg0) {
        out->state     = PARA_SBU_DAM_0DEG;
        out->tmux_en_n = 0U;
        out->tmux_sel  = 0U;
        fill_iomux(port, true, &out->iomux_reg_off, &out->iomux_hiword);
    } else if (deg180) {
        out->state     = PARA_SBU_DAM_180DEG;
        out->tmux_en_n = 0U;
        out->tmux_sel  = 1U;
        fill_iomux(port, true, &out->iomux_reg_off, &out->iomux_hiword);
    } else {
        /* Standard USB-C cable (one CC open/Ra, or symmetric Rd/Rp): keep SBU isolated */
        out->state     = PARA_SBU_ISOLATED;
        out->tmux_en_n = 1U;
        out->tmux_sel  = 0U;
        fill_iomux(port, false, &out->iomux_reg_off, &out->iomux_hiword);
    }
}
