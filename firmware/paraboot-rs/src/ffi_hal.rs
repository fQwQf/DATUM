//! Safe Rust FFI bindings over C11 `libparahal.a` (SBU Mux/OVP, FUSB302B PD 3.0, BQ25798 UPS/SATA).

#[repr(C)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ParaCPort {
    C1Uart2 = 1,
    C2Can0Fd = 2,
}

#[repr(C)]
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ParaSbuState {
    Isolated = 0,
    Dam0Deg = 1,
    Dam180Deg = 2,
    OvpLockout = 3,
}

#[repr(C)]
#[derive(Debug, Clone, Copy)]
pub struct ParaSbuDecision {
    pub state: ParaSbuState,
    pub tmux_en_n: u8,
    pub tmux_sel: u8,
    pub iomux_reg_off: u32,
    pub iomux_hiword: u32,
}

#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct ParaPdContract {
    pub selected_pos: u8,
    pub voltage_mv: u32,
    pub max_current_ma: u32,
    pub power_mw: u32,
    pub rdo_raw: u32,
    pub cap_mismatch: bool,
}

#[repr(C)]
#[derive(Debug, Clone, Copy)]
pub struct ParaUpsSample {
    pub ac_vbus_present: bool,
    pub vbat_2s_mv: u32,
    pub ibat_ma: i32,
    pub rail_12v_mv: u32,
    pub elapsed_ms: u32,
    pub sata_enable_req: bool,
}

#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct ParaUpsAction {
    pub on_battery_ups: bool,
    pub estimated_soc_pct: u8,
    pub trigger_graceful_shutdown: bool,
    pub sata_bay0_en: bool,
    pub sata_bay1_en: bool,
}

extern "C" {
    fn para_sbu_evaluate(
        port: ParaCPort,
        cc1_mv: u32,
        cc2_mv: u32,
        tpd2s300_flt_n: bool,
        out: *mut ParaSbuDecision,
    );
    pub fn para_pd_make_fixed_pdo(mv: u32, ma: u32) -> u32;
    fn para_pd_select_rdo(
        src_pdos: *const u32,
        pdo_count: usize,
        max_allowed_mv: u32,
        target_mw: u32,
        out: *mut ParaPdContract,
    ) -> i32;
    fn para_ups_step(sample: *const ParaUpsSample, out: *mut ParaUpsAction);
    fn para_hal_run_selftest() -> i32;
}

pub fn eval_sbu(port: ParaCPort, cc1_mv: u32, cc2_mv: u32, ovp_ok: bool) -> ParaSbuDecision {
    let mut out = ParaSbuDecision {
        state: ParaSbuState::Isolated,
        tmux_en_n: 1,
        tmux_sel: 0,
        iomux_reg_off: 0,
        iomux_hiword: 0,
    };
    unsafe {
        para_sbu_evaluate(port, cc1_mv, cc2_mv, ovp_ok, &mut out);
    }
    out
}

pub fn select_pd_contract(pdos: &[u32], max_mv: u32, target_mw: u32) -> Option<ParaPdContract> {
    let mut out = ParaPdContract::default();
    let rc = unsafe {
        para_pd_select_rdo(pdos.as_ptr(), pdos.len(), max_mv, target_mw, &mut out)
    };
    if rc == 0 { Some(out) } else { None }
}

pub fn step_ups(sample: ParaUpsSample) -> ParaUpsAction {
    let mut out = ParaUpsAction::default();
    unsafe {
        para_ups_step(&sample, &mut out);
    }
    out
}

pub fn run_c11_hal_selftest() -> Result<(), i32> {
    let rc = unsafe { para_hal_run_selftest() };
    if rc == 0 { Ok(()) } else { Err(rc) }
}
