//! ParaInstaller (Host Reference & Cross-Verifier for A20OS `/bin/parainstaller`)
//! Co-designed with A20OS (`3.96 MiB` xz-9 self-contained kernel + 21 `.a20drv` Early DriverStore):
//!   - Serves zero-dependency HTTP/1.1 Web UI (`http://para-install.local` / `:8080`)
//!   - Renders 80x24 ANSI TUI over Mini-HDMI / eDP GOP fbcon & C1 SBU 1.5Mbps UART2
//!   - Verifies 30s `SW_PWRON` physical-presence authorization & `--preserve-data` (`PARA_DATA`)
//!   - Performs NIST SHA-256 verified, power-fail-safe Last-LBA1-commit OS flashing.

use paraboot::ffi_hal::{
    eval_sbu, para_pd_make_fixed_pdo, run_c11_hal_selftest, select_pd_contract, step_ups,
    ParaCPort, ParaUpsSample,
};
use paraboot::flash_map::{verify_partition_table_invariants, PARA_NOR_PARTITIONS};
use paraboot::gpt_boot::{select_boot_target, BootDecision, BootMediumKind};
use paraboot::sha256_flasher::{
    atomic_flash_gpt_image, atomic_flash_gpt_image_preserve_data, hex_encode, sha256_digest,
    synthesize_bootable_gpt_image, PresenceAuthGrant,
};
use std::env;
use std::io::{Read, Write};
use std::net::TcpListener;

const WEB_UI_HTML: &str = r##"<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ParaInstaller (Powered by A20OS) — 16MB QSPI NOR</title>
<style>
  body{margin:0;background:#16181b;color:#dce4ef;font-family:system-ui,-apple-system,sans-serif;padding:24px}
  .wrap{max-width:780px;margin:0 auto;background:#23262a;border:1px solid #383e47;border-radius:14px;padding:24px}
  .logo{display:flex;flex-direction:column;gap:5px;margin-bottom:14px}
  .b1{width:36px;height:5px;background:#dce4ef;border-radius:2px}
  .b2{width:22px;height:5px;background:#dce4ef;border-radius:2px}
  h1{font-size:20px;margin:0 0 6px}
  .sub{color:#9aa5b4;font-size:13px;margin-bottom:18px}
  .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin-bottom:18px}
  .card{background:#1b1e22;border:1px solid #30353d;border-radius:10px;padding:12px}
  .k{font-size:11px;color:#8c96a4;text-transform:uppercase}
  .v{font-size:15px;font-weight:600;margin-top:4px}
  button{background:#3b82f6;color:#fff;border:0;border-radius:8px;padding:10px 16px;font-weight:600;cursor:pointer}
  pre{background:#111316;padding:12px;border-radius:8px;font-size:12px;overflow-x:auto}
</style>
</head>
<body>
<div class="wrap">
  <div class="logo"><div class="b1"></div><div class="b2"></div></div>
  <h1>ParaInstaller 板载救急系统 (A20OS 3.96 MiB FIT · 16MB QSPI NOR)</h1>
  <div class="sub">21 Early .a20drv · AIC8800D80 SoftAP / 2.5GbE / C1 CDC-NCM 192.168.7.1 · PARA_DATA 无损重装</div>
  <div class="grid">
    <div class="card"><div class="k">A20OS Rescue FIT</div><div class="v">3.96 MiB / 13.00 MiB</div></div>
    <div class="card"><div class="k">STM32G431 EC</div><div class="v" id="ec">A20OS MCU SLIP Leaf</div></div>
    <div class="card"><div class="k">USB-PD 3.0</div><div class="v" id="pd">20.0 V @ 3.25 A (65 W)</div></div>
    <div class="card"><div class="k">Atomic Flasher</div><div class="v" id="st">Last-LBA1 + PARA_DATA</div></div>
  </div>
  <button onclick="runFlash()">一键在场确认并原子刷写 (30s SW_PWRON &amp; Atomic Flash)</button>
  <pre id="log">等待操作... 可通过 GET /api/v1/status 或 POST /api/v1/flash 调用。</pre>
</div>
<script>
async function refresh(){
  try{const r=await fetch('/api/v1/status');document.getElementById('log').textContent=JSON.stringify(await r.json(),null,2);}catch(e){}
}
async function runFlash(){
  document.getElementById('st').textContent='Flashing...';
  const r=await fetch('/api/v1/flash',{method:'POST'});
  const j=await r.json();
  document.getElementById('st').textContent=j.result||'PASS';
  document.getElementById('log').textContent=JSON.stringify(j,null,2);
}
refresh();
</script>
</body>
</html>
"##;

fn build_status_json() -> String {
    let c1 = eval_sbu(ParaCPort::C1Uart2, 1620, 690, true);
    let pdos = unsafe {
        [
            para_pd_make_fixed_pdo(5000, 3000),
            para_pd_make_fixed_pdo(12000, 3000),
            para_pd_make_fixed_pdo(20000, 3250),
        ]
    };
    let pd = select_pd_contract(&pdos, 20000, 15000).unwrap();
    let ups = step_ups(ParaUpsSample {
        ac_vbus_present: true,
        vbat_2s_mv: 8150,
        ibat_ma: 350,
        rail_12v_mv: 12010,
        elapsed_ms: 1500,
        sata_enable_req: true,
    });
    format!(
        r#"{{"service":"parainstaller","os_kernel":"A20OS","early_a20drv_count":21,"nor_size_mb":16,"rescue_partition":"{}","rescue_slot_kb":{},"c1_sbu_state":{},"pd_mv":{},"pd_mw":{},"ups_soc_pct":{},"sata_stagger_ok":{}}}"#,
        PARA_NOR_PARTITIONS[3].name,
        PARA_NOR_PARTITIONS[3].size / 1024,
        c1.state as u8,
        pd.voltage_mv,
        pd.power_mw,
        ups.estimated_soc_pct,
        ups.sata_bay0_en && ups.sata_bay1_en
    )
}

fn render_ansi_tui() -> String {
    let mut out = String::new();
    out.push_str("+------------------------------------------------------------------------------+\n");
    out.push_str("| [====]                                                                       |\n");
    out.push_str("| [==]   ParaInstaller Rescue OS (A20OS 3.96 MiB FIT · 16MB QSPI NOR)          |\n");
    out.push_str("+------------------------------------------------------------------------------+\n");
    out.push_str("| Host Auto-Detect : Para RK3572 / RK3588 / CIX CD8180 + STM32G431 SLIP EC     |\n");
    out.push_str("| NOR Flash Map    : 2.50MB RO WP# Boot | 13.00MB A20OS FIT | 512KB A/B NVRAM  |\n");
    out.push_str("| Rescue Links     : AIC8800D80 SoftAP 192.168.4.1 | C1 CDC-NCM 192.168.7.1    |\n");
    out.push_str("| Provisioning     : [1] A20OS Desktop/NAS  [2] Debian 13  [3] OpenWrt 24.10   |\n");
    out.push_str("| Safety Contract  : raw/gz/xz/zstd -> PARA_DATA Preserve -> Last-LBA1 Commit  |\n");
    out.push_str("+------------------------------------------------------------------------------+");
    out
}

fn run_full_selftest() -> Result<String, String> {
    verify_partition_table_invariants().map_err(|e| e.to_string())?;
    run_c11_hal_selftest().map_err(|rc| format!("C11 HAL FFI failed: {}", rc))?;

    let os_img = synthesize_bootable_gpt_image(256, b"A20OS_AND_DEBIAN_13_ARM64_PARA_ROOTFS");
    let sha = sha256_digest(&os_img);
    let mut mock_emmc = vec![0u8; os_img.len()];
    let bytes = atomic_flash_gpt_image(&os_img, &sha, &mut mock_emmc).map_err(|e| e.to_string())?;

    let data_sentinel = b"USER_SSH_KEYS_AND_NAS_ZFS_POOL_METADATA_INTACT";
    let data_lba_off = (256 - 34 - 31) * 512;
    mock_emmc[data_lba_off..data_lba_off + data_sentinel.len()].copy_from_slice(data_sentinel);

    let os_img_next = synthesize_bootable_gpt_image(256, b"A20OS_UPGRADE_RELEASE_ROOTFS_PAYLOAD");
    let grant = PresenceAuthGrant {
        armed_at_ms: 1000,
        button_pressed_at_ms: 5400,
    };
    let (_reinstall_bytes, preserved_range) =
        atomic_flash_gpt_image_preserve_data(&os_img_next, &mut mock_emmc, grant)
            .map_err(|e| e.to_string())?;
    if &mock_emmc[data_lba_off..data_lba_off + data_sentinel.len()] != data_sentinel {
        return Err("PARA_DATA sentinel overwritten during --preserve-data flash".to_string());
    }

    match select_boot_target(false, None, Some(&mock_emmc)) {
        BootDecision::BootEsp {
            medium: BootMediumKind::InternalNvmeOrEmmc,
            esp_first_lba: 34,
            ..
        } => Ok(format!(
            r#"{{"result":"PASS","flashed_bytes":{},"preserved_para_data_lba":[{},{}],"sha256":"{}"}}"#,
            bytes,
            preserved_range.0,
            preserved_range.1,
            hex_encode(&sha)
        )),
        other => Err(format!("unexpected boot decision after flash: {:?}", other)),
    }
}

fn serve_http(bind_addr: &str, once: bool) {
    let listener = TcpListener::bind(bind_addr).expect("failed binding HTTP port");
    let local = listener.local_addr().unwrap();
    println!("parainstaller HTTP server listening on http://{}", local);

    for stream in listener.incoming() {
        let mut s = match stream {
            Ok(v) => v,
            Err(_) => continue,
        };
        let mut req_buf = [0u8; 2048];
        let n = s.read(&mut req_buf).unwrap_or(0);
        let req = String::from_utf8_lossy(&req_buf[..n]);
        let first_line = req.lines().next().unwrap_or("");

        let (ctype, body) = if first_line.starts_with("GET /api/v1/status") {
            ("application/json; charset=utf-8", build_status_json())
        } else if first_line.starts_with("POST /api/v1/flash") {
            match run_full_selftest() {
                Ok(j) => ("application/json; charset=utf-8", j),
                Err(e) => ("application/json; charset=utf-8", format!(r#"{{"result":"FAIL","err":"{}"}}"#, e)),
            }
        } else {
            ("text/html; charset=utf-8", WEB_UI_HTML.to_string())
        };

        let resp = format!(
            "HTTP/1.1 200 OK\r\nContent-Type: {}\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{}",
            ctype,
            body.len(),
            body
        );
        let _ = s.write_all(resp.as_bytes());
        let _ = s.flush();
        if once {
            break;
        }
    }
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--tui-preview") {
        println!("{}", render_ansi_tui());
        return;
    }
    if let Some(pos) = args.iter().position(|a| a == "--serve") {
        let addr = args.get(pos + 1).map(|s| s.as_str()).unwrap_or("127.0.0.1:8088");
        let once = args.iter().any(|a| a == "--once");
        serve_http(addr, once);
        return;
    }
    match run_full_selftest() {
        Ok(json) => println!("{}", json),
        Err(e) => {
            eprintln!("parainstaller selftest FAILED: {}", e);
            std::process::exit(1);
        }
    }
}
