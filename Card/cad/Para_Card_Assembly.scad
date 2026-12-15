// Para Card — ISO/IEC 7810 ID-1 Credit-Card All-Rounder Linux / 4-TOPS NPU + Wi-Fi 6 / BT 5.4 Computer
// Exact Credit-Card Envelope: 85.60 x 53.98 x 6.80 mm (31.4 cm^3, ~44 g, Battery-Free, 5.8W All-Aluminum Passive Cooling)
// Zero-Notch Shared 6L Mainboard (Para_Core_RK3572_6L, 82.00 x 50.60 x 1.00 mm — 100% shared with Para Box, 58-unit NRE break-even):
//   1. -Z Front Cap: All-Aluminum 0.50 mm Resonant Micro-Slot Wi-Fi 6 / BT 5.4 Antenna (zero exterior plastic!)
//   2. +Z Rear Cap:  3x Coplanar USB-C at Z_port = 4.18 mm (13.75 mm wide-plug pitch):
//      - C1 (X = -15.50 mm): 5V-12V Power IN + USB 2.0 Host/MaskRom + SBU Reversible UART2 1.5Mbps Hardware Console
//      - C2 (X =  -1.75 mm): Native RK3572 USB3_DRD0 5Gbps + SBU Reversible CAN0-FD 8Mbps
//      - C3 (X = +12.00 mm): Native RK3572 USB3_DRD1 5Gbps + DP 1.4 4K60 + PD 3.0 DRP (100% coaxial with Para Bit & Para Hub!)
//   3. -X Left Sidewall Escutcheon Bay (Z = +3.80 .. +33.80 mm):
//      0.55 mm-recessed CNC Stadium Flat Escutcheon with 0.25 mm x 45-deg anodized bevel converts the r=2.20 mm curved side rail
//      into a 5.31 mm-tall 100% flat vertical datum face (zero crescent lip, anti-snag flush MicroSD at Z=+10.65 mm,
//      0.90 mm MaskRom/Recovery pinhole at Z=+19.05 mm, and full-latch Mini-HDMI 2.1 4K60 at Z=+27.05 mm).

$fn = 120;
part = "assembly"; // "assembly", "sleeve", "front_cap", "rear_cap", "rf_collar", "endcaps_dxf"

W = 53.98;
H = 6.80;
L = 85.60;
WALL_X = 1.45;
WALL_Y = 0.90;
CAP_T = 1.80;
SLOT_G = 0.50;
LIP_T = 0.85;
SLEEVE_L = L - 2 * CAP_T - SLOT_G; // 81.50 mm, placed at Z = +0.25 mm in assembly (spans Z = -40.50 .. +41.00 mm)

PCB_BOT_Y = -1.80;
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -0.80 mm -> USB-C center Y = +0.78 mm -> Z_world = 3.40 + 0.78 = 4.18 mm Universal Datum!

module stadium_2d(w, h) {
    dx = max((w - h) / 2.0, 0.01);
    hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
}

module card_profile_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}

module mini_hdmi_2d(tol = 0.12) {
    offset(r = tol) polygon(points = [
        [-4.45, -1.52], [4.45, -1.52], [5.35, -0.55], [5.35, 1.52], [-5.35, 1.52], [-5.35, -0.55]
    ]);
}

// Sleeve local Z = Z_assembly - 0.25 mm (local Z spans -40.75 .. +40.75 mm)
module sleeve_body() {
    esc_zc = 13.00; // Z_assembly = +13.25 mm (spans local Z = -5.80 .. +31.80 mm, length 37.60 mm)
    pwr_zl = -3.60; // Z_assembly =  -3.35 mm (Recessed flush tactile SW_PWRON soft-shutdown / 4s recovery key)
    pin_zl =  3.20; // Z_assembly =  +3.45 mm (MaskRom BootROM 0.95 mm pinhole)
    tf_zl  = 12.40; // Z_assembly = +12.65 mm (Flush Anti-Snag MicroSD UHS-I Boot Slot)
    hd_zl  = 25.20; // Z_assembly = +25.45 mm (Full-Latch Mini-HDMI 2.1 4K60 Port)

    color("#23262A")
    difference() {
        linear_extrude(height = SLEEVE_L, center = true) card_profile_2d(W, H, 2.20);
        linear_extrude(height = SLEEVE_L + 2.0, center = true) card_profile_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.10);

        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.24 mm deep)
        translate([-14.39,  H/2 - 0.12, -31.50]) cube([11.60, 0.30, 1.50], center = true);
        translate([-16.605, H/2 - 0.12, -28.30]) cube([ 7.17, 0.30, 1.50], center = true);

        // Precision 0.55 mm-Recessed Flat Stadium Escutcheon Bay on -X Sidewall (45-deg bevel -> dead-flat 4.80 mm vertical datum!)
        hull() {
            translate([-W/2 - 0.05, 0.00, esc_zc])
                rotate([0, 90, 0]) linear_extrude(height = 0.05) stadium_2d(37.60, 5.20);
            translate([-W/2 + 0.55, 0.00, esc_zc])
                rotate([0, 90, 0]) linear_extrude(height = 0.05) stadium_2d(37.00, 4.60);
        }

        // 1. Flush Anti-Snag MicroSD (TF) Slot + Subtle Fingernail Eject Dimple inside Flat Escutcheon
        translate([-W/2 + 0.80, PCB_TOP_Y + 0.72, tf_zl])
            rotate([0, 90, 0]) linear_extrude(height = 3.20, center = true) stadium_2d(11.80, 1.68);
        translate([-W/2 + 0.55, PCB_TOP_Y + 0.72, tf_zl])
            rotate([0, 90, 0]) linear_extrude(height = 0.50, center = true) stadium_2d(5.20, 2.45);

        // 2A. Flush Recessed Tactile SW_PWRON Soft-Shutdown Button Bore (d=2.10mm tactile cap, anti-accidental press)
        translate([-W/2 + 0.80, PCB_TOP_Y + 0.85, pwr_zl])
            rotate([0, 90, 0]) cylinder(h = 3.40, d = 2.15, center = true);
        // 2B. Recessed 0.95 mm Hardware MaskRom Pinhole
        translate([-W/2 + 0.80, PCB_TOP_Y + 0.85, pin_zl])
            rotate([0, 90, 0]) cylinder(h = 3.40, d = 0.95, center = true);

        // 3. Full-Latch Mini-HDMI 2.1 (4K60) Cutout inside Flat Escutcheon (0.90 mm wall -> full 4.66 mm plug tongue engagement)
        translate([-W/2 + 0.80, PCB_TOP_Y + 1.55, hd_zl])
            rotate([0, -90, 0]) rotate([0, 0, 90]) linear_extrude(height = 3.40, center = true) mini_hdmi_2d(0.14);

        // Right (+X) full M1.6 screw hole + Left (-X) rear blind M1.6 tapped hole (local Z = +34.55 .. +40.90 mm)
        translate([ 23.60, 0, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.30, center = true);
        translate([-23.60, 0, 37.80]) cylinder(h = 6.60, d = 1.30, center = true);
    }

    color("#2b3038") {
        // Right (+X) full-length boss & PCB rail
        difference() {
            translate([ 23.60, 0, 0]) cylinder(h = SLEEVE_L, d = 3.00, center = true);
            translate([ 23.60, 0, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.30, center = true);
        }
        translate([ (W/2 - WALL_X - 0.6), PCB_BOT_Y - 0.35, 0])
            cube([1.2, 0.70, SLEEVE_L - 2.4], center = true);

        // Left (-X) Rear Blind M1.6 Tapped Boss (local Z = +34.55 .. +40.75 mm, 6.20 mm deep, clear of side escutcheon!)
        difference() {
            translate([-23.60, 0, 37.65]) cylinder(h = 6.20, d = 3.00, center = true);
            translate([-23.60, 0, 37.65]) cylinder(h = 6.60, d = 1.30, center = true);
        }
        // Left (-X) Front/Mid PCB Support Rail (local Z = -39.55 .. +2.55 mm; stops cleanly before side ports for smooth axial slide-in!)
        translate([-(W/2 - WALL_X - 0.6), PCB_BOT_Y - 0.35, -21.80])
            cube([1.2, 0.70, 35.50], center = true);
    }
}

module front_cap_3d() {
    union() {
        hull() {
            translate([0, 0, 0.45]) linear_extrude(height = CAP_T - 0.45) card_profile_2d(W, H, 2.20);
            linear_extrude(height = 0.05) card_profile_2d(W - 0.80, H - 0.80, 1.85);
        }
        translate([0, PCB_TOP_Y + 0.90, CAP_T + 0.11]) cube([4.20, 1.50, 0.22], center = true);
    }
}

module rf_collar_3d() {
    difference() {
        linear_extrude(height = SLOT_G + 2 * LIP_T) card_profile_2d(W - 1.70, H - 1.70, 1.30);
        translate([0, 0, -0.1]) linear_extrude(height = SLOT_G + 2 * LIP_T + 0.2)
            card_profile_2d(W - 2*WALL_X - 1.50, H - 2*WALL_Y - 1.50, 0.80);
        translate([0, PCB_TOP_Y + 1.10, (SLOT_G + 2 * LIP_T)/2]) cube([7.60, 2.80, SLOT_G + 2 * LIP_T + 0.4], center = true);
    }
}

module rear_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58; // +0.78 mm -> Z_world = 4.18 mm!
    difference() {
        union() {
            hull() {
                linear_extrude(height = CAP_T - 0.45) card_profile_2d(W, H, 2.20);
                translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) card_profile_2d(W - 0.80, H - 0.80, 1.85);
            }
            translate([0, 0, -0.75]) linear_extrude(height = 0.75) card_profile_2d(W - 2*WALL_X - 0.16, H - 2*WALL_Y - 0.16, 1.0);
        }
        for (sx = [-1, 1]) {
            translate([sx * 23.60, 0, -1.0]) cylinder(h = CAP_T + 2.0, d = 1.70);
            translate([sx * 23.60, 0, CAP_T - 0.65]) cylinder(h = 0.75, d1 = 1.70, d2 = 2.95);
        }
        // 3x Coplanar USB-C Ports: C1 (-15.50), C2 (-1.75), C3 (+12.00 — Para Bit Coaxial Datum!)
        for (cx = [-15.50, -1.75, 12.00]) {
            translate([cx, usbc_cy, -1.2]) linear_extrude(height = CAP_T + 2.0) stadium_2d(9.24, 3.46);
            translate([cx, usbc_cy, -1.0]) linear_extrude(height = CAP_T - 0.75 + 1.0) stadium_2d(10.20, 4.30);
        }
        // Satin-Silver Laser Datum Ring around C3 (+12.00 mm) indicating Direct-Dock Coaxial Port
        difference() {
            translate([12.00, usbc_cy, CAP_T - 0.20]) linear_extrude(height = 0.25) stadium_2d(10.65, 4.80);
            translate([12.00, usbc_cy, CAP_T - 0.25]) linear_extrude(height = 0.40) stadium_2d(9.85, 4.00);
        }
        // Status LED at X = +19.00 mm
        translate([19.00, usbc_cy, -1.2]) cylinder(h = CAP_T + 2.0, d = 1.20);
    }
}

module endcaps_2d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    translate([-32, 0]) card_profile_2d(W, H, 2.20);
    translate([ 32, 0]) difference() {
        card_profile_2d(W, H, 2.20);
        for (sx = [-1, 1]) translate([sx * 23.60, 0]) circle(d = 1.70);
        for (cx = [-15.50, -1.75, 12.00]) translate([cx, usbc_cy]) stadium_2d(9.24, 3.46);
        translate([19.00, usbc_cy]) circle(d = 1.20);
    }
}

if (part == "sleeve") sleeve_body();
else if (part == "front_cap") front_cap_3d();
else if (part == "rf_collar") rf_collar_3d();
else if (part == "rear_cap") rear_cap_3d();
else if (part == "endcaps_dxf") endcaps_2d();
else {
    translate([0, 0, 0.25]) sleeve_body();
    color("#23262A") translate([0, 0, -42.80]) front_cap_3d();
    color("#090b0f") translate([0, 0, -41.85]) rf_collar_3d();
    color("#1e293b") translate([0, 0,  41.00]) rear_cap_3d();
    color("#065f46") translate([0, PCB_BOT_Y + 0.50, 0.20]) cube([50.60, 1.00, 82.00], center = true);
}
