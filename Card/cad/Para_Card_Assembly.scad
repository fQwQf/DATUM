// Para Card — ISO/IEC 7810 ID-1 Credit-Card All-USB-C Linux / A20OS / 4-TOPS NPU + Wi-Fi 6 / BT 5.4 Computer
// Exact Credit-Card Envelope: 85.60 x 53.98 x 6.80 mm (31.4 cm^3, ~43 g, Battery-Free, 5.8W All-Aluminum Passive Cooling)
// Zero-Notch Shared 6L Mainboard (Para_Core_RK3572_6L, 82.00 x 50.60 x 1.00 mm — 100% shared with Para Box, 58-unit NRE break-even):
//   1. -Z Front Cap: All-Aluminum 0.50 mm Resonant Micro-Slot Wi-Fi 6 / BT 5.4 Antenna (zero exterior plastic!)
//   2. +Z Rear Cap:  3x Coplanar USB-C at Z_port = 4.18 mm (13.75 mm wide-plug pitch, 100% same-direction desktop cabling!):
//      - C1 (X = -15.50 mm, 16P): 5V-20V PD Power IN (28V TPS54302) + USB 2.0 OTG/MaskRom + SBU Hardware UART2 1.5Mbps Console
//      - C2 (X =  -1.75 mm, 24P): Native RK3572 USB3_DRD0 5Gbps (VL160 hardware CC-reversible mux) + USB 2.0 Host
//      - C3 (X = +12.00 mm, 24P): Native RK3572 USB3_DRD1 5Gbps + eDP 1.3 -> DP Alt-Mode 4K60 (HD3SS460/VL171 + FUSB302B VDM)
//                                 + 20V PD 3.0 DRP (100% coaxial with Para Bit, Para Hub & Para Line HDMI!)
//   3. -X Left Sidewall Escutcheon Bay (local Z = -5.20 .. +22.80 mm, compact 28.00 x 4.40 mm):
//      Eliminates the off-center side Mini-HDMI completely! 0.55 mm-recessed CNC Stadium Flat Escutcheon with 45-deg anodized bevel
//      houses ONLY low-profile control & boot media aligned strictly on the Y = 0.00 mm mid-plane (zero top/bottom wall notches!):
//      - Flush Tactile SW_PWRON Soft-Shutdown / 30s Physical-Presence Key at Z_assembly = -0.75 mm (Y = 0.00 mm)
//      - 0.95 mm Hardware MaskRom Pinhole at Z_assembly = +5.25 mm (Y = 0.00 mm)
//      - Flush Anti-Snag MicroSD UHS-I Boot Slot at Z_assembly = +15.25 mm (Y = 0.00 mm)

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
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -0.80 mm -> Rear USB-C center Y = +0.78 mm -> Z_world = 3.40 + 0.78 = 4.18 mm Universal Coaxial Datum!

module stadium_2d(w, h) {
    dx = max((w - h) / 2.0, 0.01);
    hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
}

module card_profile_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}

// Sleeve local Z = Z_assembly - 0.25 mm (local Z spans -40.75 .. +40.75 mm)
module sleeve_body() {
    esc_zc =  8.80; // Z_assembly =  +9.05 mm (compact 28.00 mm bay spanning local Z = -5.20 .. +22.80 mm)
    pwr_zl = -1.00; // Z_assembly =  -0.75 mm (Flush tactile SW_PWRON soft-shutdown / 6s UMS / 30s presence key, Y = 0.00 mm!)
    pin_zl =  5.00; // Z_assembly =  +5.25 mm (MaskRom BootROM 0.95 mm pinhole, Y = 0.00 mm!)
    tf_zl  = 15.00; // Z_assembly = +15.25 mm (Flush Anti-Snag MicroSD UHS-I Boot Slot, Y = 0.00 mm!)

    color("#23262A")
    difference() {
        linear_extrude(height = SLEEVE_L, center = true) card_profile_2d(W, H, 2.20);
        linear_extrude(height = SLEEVE_L + 2.0, center = true) card_profile_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.10);

        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.24 mm deep)
        translate([-14.39,  H/2 - 0.12, -31.50]) cube([11.60, 0.30, 1.50], center = true);
        translate([-16.605, H/2 - 0.12, -28.30]) cube([ 7.17, 0.30, 1.50], center = true);

        // Compact 0.55 mm-Recessed Flat Stadium Escutcheon Bay on -X Sidewall (4.40 -> 3.30 mm flat face, 100% centered at Y = 0.00!)
        hull() {
            translate([-W/2 - 0.05, 0.00, esc_zc])
                rotate([0, 90, 0]) linear_extrude(height = 0.05) stadium_2d(28.00, 4.40);
            translate([-W/2 + 0.55, 0.00, esc_zc])
                rotate([0, 90, 0]) linear_extrude(height = 0.05) stadium_2d(26.90, 3.30);
        }

        // 1. Dead-Centered (Y = 0.00 mm) Flush Anti-Snag MicroSD (TF) Slot + Subtle Fingernail Eject Dimple
        translate([-W/2 + 0.80, 0.00, tf_zl])
            rotate([0, 90, 0]) linear_extrude(height = 3.20, center = true) stadium_2d(11.80, 1.64);
        translate([-W/2 + 0.55, 0.00, tf_zl])
            rotate([0, 90, 0]) linear_extrude(height = 0.46, center = true) stadium_2d(5.00, 2.24);

        // 2A. Dead-Centered (Y = 0.00 mm) Flush Recessed Tactile SW_PWRON Soft-Shutdown Button Bore
        translate([-W/2 + 0.80, 0.00, pwr_zl])
            rotate([0, 90, 0]) cylinder(h = 3.40, d = 2.10, center = true);
        // 2B. Dead-Centered (Y = 0.00 mm) Recessed 0.95 mm Hardware MaskRom Pinhole
        translate([-W/2 + 0.80, 0.00, pin_zl])
            rotate([0, 90, 0]) cylinder(h = 3.40, d = 0.95, center = true);

        // Right (+X) full M1.6 screw hole + Left (-X) rear blind M1.6 tapped hole (now generously 17.95 mm deep behind compact side bay!)
        translate([ 23.60, 0, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.30, center = true);
        translate([-23.60, 0, 33.80]) cylinder(h = 14.20, d = 1.30, center = true);
    }

    color("#2b3038") {
        // Right (+X) full-length boss & PCB rail
        difference() {
            translate([ 23.60, 0, 0]) cylinder(h = SLEEVE_L, d = 3.00, center = true);
            translate([ 23.60, 0, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.30, center = true);
        }
        translate([ (W/2 - WALL_X - 0.6), PCB_BOT_Y - 0.35, 0])
            cube([1.2, 0.70, SLEEVE_L - 2.4], center = true);

        // Left (-X) Rear Blind M1.6 Tapped Boss (extended to 13.80 mm length thanks to eliminating side Mini-HDMI!)
        difference() {
            translate([-23.60, 0, 33.85]) cylinder(h = 13.80, d = 3.00, center = true);
            translate([-23.60, 0, 33.85]) cylinder(h = 14.20, d = 1.30, center = true);
        }
        // Left (-X) Front/Mid PCB Support Rail
        translate([-(W/2 - WALL_X - 0.6), PCB_BOT_Y - 0.35, -21.20])
            cube([1.2, 0.70, 36.60], center = true);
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
        // 3x Coplanar USB-C Ports: C1 (-15.50 16P), C2 (-1.75 24P 5G), C3 (+12.00 24P 5G + DP 4K60 + 20V PD Coaxial Datum!)
        for (cx = [-15.50, -1.75, 12.00]) {
            translate([cx, usbc_cy, -1.2]) linear_extrude(height = CAP_T + 2.0) stadium_2d(9.24, 3.46);
            translate([cx, usbc_cy, -1.0]) linear_extrude(height = CAP_T - 0.75 + 1.0) stadium_2d(10.20, 4.30);
        }
        // Satin-Silver Laser Datum Ring around C3 (+12.00 mm) indicating Direct-Dock & Video Alt-Mode Coaxial Port
        difference() {
            translate([12.00, usbc_cy, CAP_T - 0.20]) linear_extrude(height = 0.25) stadium_2d(10.65, 4.80);
            translate([12.00, usbc_cy, CAP_T - 0.25]) linear_extrude(height = 0.40) stadium_2d(9.85, 4.00);
        }
        // Bi-Color Status LED at X = +19.00 mm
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
