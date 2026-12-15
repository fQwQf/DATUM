use std::env;
use std::path::PathBuf;
use std::process::Command;

fn main() {
    let manifest_dir = PathBuf::from(env::var("CARGO_MANIFEST_DIR").expect("manifest dir"));
    let hal_dir = manifest_dir.join("../hal-c");
    let inc_dir = hal_dir.join("include");
    let out_dir = PathBuf::from(env::var("OUT_DIR").expect("OUT_DIR"));

    let c_sources = [
        hal_dir.join("src/sbu_mux_hal.c"),
        hal_dir.join("src/fusb302_pd.c"),
        hal_dir.join("src/ups_sata_pwr.c"),
    ];

    println!("cargo:rerun-if-changed={}", inc_dir.join("para_hal.h").display());
    let mut objs = Vec::new();

    for src in &c_sources {
        println!("cargo:rerun-if-changed={}", src.display());
        let stem = src.file_stem().unwrap().to_str().unwrap();
        let obj = out_dir.join(format!("{}.o", stem));
        let status = Command::new("gcc")
            .args([
                "-std=c11",
                "-O2",
                "-fPIC",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-I",
            ])
            .arg(&inc_dir)
            .arg("-c")
            .arg(src)
            .arg("-o")
            .arg(&obj)
            .status()
            .expect("failed to invoke gcc for C11 HAL");
        assert!(status.success(), "gcc failed compiling {}", src.display());
        objs.push(obj);
    }

    let lib_path = out_dir.join("libparahal.a");
    let status = Command::new("ar")
        .arg("rcs")
        .arg(&lib_path)
        .args(&objs)
        .status()
        .expect("failed to invoke ar");
    assert!(status.success(), "ar failed creating libparahal.a");

    println!("cargo:rustc-link-search=native={}", out_dir.display());
    println!("cargo:rustc-link-lib=static=parahal");
}
