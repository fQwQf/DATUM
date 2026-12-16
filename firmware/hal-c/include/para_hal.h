#ifndef PARA_HAL_H
#define PARA_HAL_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* --------------------------------------------------------------------------
 * 1. Para Card C1 Passive-Protected SBU Console Guard (33R + USBLC6 ESD)
 *    Hardware: 2x TI TPD2S300 (24V OVP) + TI TLV7032 (5.1k/2.2k window) +
 *              2x TI TMUX136 (DPDT SBU1/SBU2 crossover) + RK3572 BUS_IOC.
 * -------------------------------------------------------------------------- */
typedef enum {
    PARA_PORT_C1_UART2   = 1, /* C1 SBU -> RK3572 UART2_M0 (1.5 Mbps 8N1) */
    PARA_PORT_C2_CAN0_FD = 2  /* C2 SBU -> RK3572 CAN0_M0  (1M / 8M CAN-FD) */
} para_c_port_t;

typedef enum {
    PARA_SBU_ISOLATED    = 0, /* Standard USB-C cable: TMUX136 Hi-Z (EN_N=1) */
    PARA_SBU_DAM_0DEG    = 1, /* 5.1k on CC1, 2.2k on CC2: straight (SEL=0, EN_N=0) */
    PARA_SBU_DAM_180DEG  = 2, /* 2.2k on CC1, 5.1k on CC2: flipped  (SEL=1, EN_N=0) */
    PARA_SBU_OVP_LOCKOUT = 3  /* TPD2S300 FLT_N=0 (>5.5V VBUS short): hard lockout */
} para_sbu_state_t;

typedef struct {
    para_sbu_state_t state;
    uint8_t tmux_en_n;        /* 0 = enabled, 1 = Hi-Z isolated */
    uint8_t tmux_sel;         /* 0 = 0-deg straight, 1 = 180-deg crossed */
    uint32_t iomux_reg_off;   /* Offset from RK3572 BUS_IOC base (0xFD5F8000) */
    uint32_t iomux_hiword;    /* Rockchip HIWORD_UPDATE (mask<<16 | val) */
} para_sbu_decision_t;

/* Voltage windows (mV) across asymmetric Rd1=5.1k / Rd2=2.2k under USB-C Rp */
#define PARA_CC_2K2_MIN_MV  280U
#define PARA_CC_2K2_MAX_MV  930U
#define PARA_CC_5K1_MIN_MV  960U
#define PARA_CC_5K1_MAX_MV  2150U

void para_sbu_evaluate(
    para_c_port_t port,
    uint32_t cc1_mv,
    uint32_t cc2_mv,
    bool tpd2s300_flt_n,
    para_sbu_decision_t *out
);

/* --------------------------------------------------------------------------
 * 2. USB-PD 3.0 Fixed-PDO Evaluator, RDO Builder & C3 DP Alt-Mode VDM Engine
 *    Hardware: ON Semi FUSB302B (I2C 0x22) + TI HD3SS460 / VIA VL171 (C3 Mux)
 *              routing RK3572 eDP 1.3 (DP v1.2 HBR2 4x5.4 Gbps) + USB3_DRD1.
 * -------------------------------------------------------------------------- */
typedef struct {
    uint8_t  selected_pos;     /* 1-based PDO object position (0 = none) */
    uint32_t voltage_mv;       /* Negotiated bus voltage in mV */
    uint32_t max_current_ma;   /* Offered max current in mA */
    uint32_t power_mw;         /* Negotiated power in mW */
    uint32_t rdo_raw;          /* Encoded 32-bit USB-PD Request Data Object */
    bool     cap_mismatch;     /* True if best PDO < target_mw */
} para_pd_contract_t;

uint32_t para_pd_make_fixed_pdo(uint32_t mv, uint32_t ma);

int para_pd_select_rdo(
    const uint32_t *src_pdos,
    size_t pdo_count,
    uint32_t max_allowed_mv,
    uint32_t target_mw,
    para_pd_contract_t *out
);

/* VESA DisplayPort Alt-Mode over USB Type-C (SVID 0xFF01) */
#define PARA_PD_SVID_VESA_DP        0xFF01U

typedef enum {
    PARA_DP_USB3_ONLY          = 0x00, /* Pure 5 Gbps USB3_DRD1 on C3 */
    PARA_DP_PIN_C_4LANE        = 0x04, /* 4-Lane DP HBR2 4K@60Hz (Para Line HDMI / USB-C Monitor) */
    PARA_DP_PIN_D_2LANE_USB3   = 0x08, /* 2-Lane DP HBR2 + 5 Gbps USB3 simultaneous (Para Hub) */
    PARA_DP_PIN_E_4LANE_DONGLE = 0x10  /* 4-Lane DP HBR2 legacy dongle receptacle mapping */
} para_dp_pin_assign_t;

typedef struct {
    para_dp_pin_assign_t pin_assign;
    uint8_t  dp_lanes;          /* 0, 2, or 4 active DisplayPort HBR2 lanes */
    bool     usb3_simultaneous; /* True in Pin Assignment D (2L DP + 2L USB3) */
    uint8_t  mux_amsel;         /* HD3SS460/VL171 AMSEL control state (0=USB3, 1=2L+USB3, 2=4L DP) */
    uint8_t  mux_pol;           /* HD3SS460/VL171 POL pin (0=CC1 0-deg, 1=CC2 180-deg) */
    uint32_t vdm_enter_hdr;     /* Structured VDM Header: Enter Mode (SVID 0xFF01, ObjPos 1) */
    uint32_t vdm_dp_cfg_hdr;    /* Structured VDM Header: DP Configure (Cmd 0x11) */
    uint32_t vdm_dp_cfg_vdo;    /* VESA DP Configure VDO (Select UFP_U Pin Assignment C/D/E) */
} para_dp_altmode_plan_t;

int para_dp_altmode_evaluate(
    uint16_t partner_svid,
    uint32_t partner_dp_cap_vdo,
    bool prefer_usb3_concurrency,
    bool cc2_active,
    para_dp_altmode_plan_t *out
);

/* --------------------------------------------------------------------------
 * 3. BQ25798 2S Li-Ion 0ms UPS & Staggered Dual-SATA Spin-Up Sequencer
 *    Prevents dual 3.5" HDD 12V inrush (2x 1.8A = 43W peak) from collapsing
 *    a 65W USB-C PD adapter on Para Cube (1,400 ms stagger + <4% droop gate).
 * -------------------------------------------------------------------------- */
#define PARA_CARD_MAX_PD_MV        20000U /* 28V TI TPS54302DDCR full 5V-20V USB-PD */
#define PARA_SATA_STAGGER_MS       1400U

typedef enum {
    PARA_KEY_NO_ACTION = 0,
    PARA_KEY_GRACEFUL_SHUTDOWN = 1,
    PARA_KEY_ENTER_RESCUE_OS = 2,
    PARA_KEY_PMIC_HARD_OFF = 3
} para_pwron_action_t;

para_pwron_action_t para_pwron_button_eval(uint32_t hold_ms);
bool para_buzzer_should_chirp(bool on_battery_ups, bool storage_degraded, bool user_muted);
#define PARA_SATA_MIN_12V_RAIL_MV  11520U /* -4.0% max droop on 12.00V rail */
#define PARA_UPS_SHUTDOWN_SOC_PCT  12U

typedef struct {
    bool     ac_vbus_present;
    uint32_t vbat_2s_mv;       /* 2S Li-Ion pack voltage (6000..8400 mV) */
    int32_t  ibat_ma;          /* +charging / -discharging */
    uint32_t rail_12v_mv;      /* Measured 12V SATA eFuse input rail */
    uint32_t elapsed_ms;       /* Monotonic ms since SATA spin-up request */
    bool     sata_enable_req;
} para_ups_sample_t;

typedef struct {
    bool    on_battery_ups;
    uint8_t estimated_soc_pct;
    bool    trigger_graceful_shutdown;
    bool    sata_bay0_en;      /* TPS25940L #0 EN */
    bool    sata_bay1_en;      /* TPS25940L #1 EN (delayed >= 1400 ms) */
} para_ups_action_t;

void para_ups_step(const para_ups_sample_t *sample, para_ups_action_t *out);

/* Runs deterministic hardware-in-the-loop unit vector check; returns 0 on PASS */
int para_hal_run_selftest(void);

#ifdef __cplusplus
}
#endif

#endif /* PARA_HAL_H */
