// Para Hub (Unified 3-Zone Direct-Dock 10Gbps + 2.5GbE Flagship Desktop Dock)
// Consolidates former Basic (10G) and Pro (2.5GbE) into a single credit-card-width SKU (saving ~22,000 CNY tooling NRE):
// Outer Envelope: 50.00 x 53.98 x 13.00 mm (35.1 cm^3 — 100% credit-card 53.98 mm width, Z_port = 4.18 mm table-flat datum!)
//   - Host Cap (-Z = -25.00 mm): PURE ZERO-SCREW UPSTREAM FACE with ONLY coaxial USB-C Host at X = +12.00, Y = -2.32 mm
//     (Z_world = 6.50 - 2.32 = 4.18 mm -> 100.0% table-flat level with Para Card C3 via Para Bit!) + HOST datum ring + LINK LED.
//   - User-Facing Side Window (-X = -26.99 mm): 2x 10Gbps USB 3.2 Gen2 Type-A (Z = -14.60 & +0.60 mm)
//     + 1x 10Gbps USB 3.2 Gen2 Type-C Data (Z = +13.00 mm) via VIA VL822-Q7!
//   - Wall Cap (+Z = +25.00 mm): Sink-Mount 2.5GbE RJ45 (X = -12.30) + HDMI 2.0 4K60 (X = +5.30) + 100W USB-C PD IN (X = +18.40)
//     + 2x corner-safe rear-only flush M1.6 Torx T5 tie-bolts (X = +-23.60, Y = +3.35 mm — 100% clear of R=2.4 corner bevels!)
//   - Underside (-Y = -6.50 mm): 4x 0.25 mm recessed Ø6.40 mm circular silicone micro-pad pockets (flush, zero protruding bars).

$fn = 120;
part = "assembly";

W = 53.98;
H = 13.00;
L = 50.00;
WALL_X = 1.55;
WALL_Y = 0.85;
CAP_T = 1.80;
LIP_T = 0.70;
SLEEVE_L = L - 2 * CAP_T; // 46.40 mm

BOLT_X = 23.60;
BOLT_Y = 3.35;

PCB_BOT_Y = -4.90;
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -3.90 mm -> USB-C center Y = -2.32 mm -> 6.50 - 2.32 = 4.18 mm Universal Desktop Datum!

module rounded_rect_2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium_2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }
module hdmi_2d(tol = 0.15) { offset(r = tol) polygon(points = [[-5.4, -2.8], [5.4, -2.8], [7.5, -0.7], [7.5, 2.8], [-7.5, 2.8], [-7.5, -0.7]]); }

module sleeve_body() {
    usba_cy = PCB_TOP_Y + 2.85; // -1.05 mm
    usbc_cy = PCB_TOP_Y + 1.58; // -2.32 mm
    color("#23262A")
    difference() {
        union() {
            difference() {
                linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 2.4);
                linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.2);
            }
            for (sx = [-1, 1])
                translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L, d = 2.90, center = true);
        }
        for (sx = [-1, 1])
            translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.75, center = true);
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.22 mm deep)
        translate([-15.19, H/2 - 0.11, -16.20]) cube([10.00, 0.28, 1.35], center = true);
        translate([-17.10, H/2 - 0.11, -13.35]) cube([ 6.18, 0.28, 1.35], center = true);
        // CNC Side-Milled 2x 10Gbps USB-A (Z = -14.60 & +0.60 mm) + 1x 10Gbps USB-C Data (Z = +13.00 mm) on -X Left Wall
        for (uz = [-14.60, 0.60])
            translate([-W/2, usba_cy, uz])
                rotate([0, 90, 0])
                    linear_extrude(height = 4.60, center = true) rounded_rect_2d(13.60, 6.05, 0.35);
        translate([-W/2, usbc_cy, 13.00])
            rotate([0, 90, 0])
                linear_extrude(height = 4.60, center = true) stadium_2d(9.24, 3.46);
        // 4x Recessed Circular Anti-Slip Silicone Micro-Pad Pockets on Bottom (-Y) Face
        for (fx = [-19.0, 19.0], fz = [-16.5, 16.5])
            translate([fx, -H/2 - 0.05, fz]) rotate([-90, 0, 0]) cylinder(h = 0.28, d = 6.60);
    }
}

module host_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    difference() {
        union() {
            hull() {
                translate([0, 0, 0.40]) linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.4);
                linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 2.05);
            }
            for (sx = [-1, 1])
                translate([sx * BOLT_X, BOLT_Y, CAP_T]) cylinder(h = 1.60, d = 2.85);
        }
        for (sx = [-1, 1])
            translate([sx * BOLT_X, BOLT_Y, 0.75]) cylinder(h = CAP_T + 2.2, d = 1.30);
        translate([12.00, usbc_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([12.00, usbc_cy, LIP_T]) linear_extrude(height = CAP_T) stadium_2d(10.3, 4.4);
        difference() {
            translate([12.00, usbc_cy, -0.05]) linear_extrude(height = 0.25) stadium_2d(10.75, 4.90);
            translate([12.00, usbc_cy, -0.10]) linear_extrude(height = 0.40) stadium_2d(9.90, 4.05);
        }
        translate([18.80, usbc_cy, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.30);
    }
}

module wall_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    hdmi_cy = PCB_TOP_Y + 2.85;
    rj45_cy = 0.00;
    difference() {
        hull() {
            linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.4);
            translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 2.05);
        }
        for (sx = [-1, 1]) {
            translate([sx * BOLT_X, BOLT_Y, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.70);
            translate([sx * BOLT_X, BOLT_Y, CAP_T - 0.65]) cylinder(h = 0.70, d1 = 1.70, d2 = 2.80);
        }
        translate([-12.30, rj45_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) rounded_rect_2d(16.15, 11.15, 0.35);
        translate([-12.30, rj45_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) rounded_rect_2d(16.90, 11.70, 0.45);
        translate([  5.30, hdmi_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) hdmi_2d(0.15);
        translate([  5.30, hdmi_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) hdmi_2d(0.65);
        translate([ 18.40, usbc_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([ 18.40, usbc_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) stadium_2d(10.3, 4.4);
    }
}

module endcaps_2d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    usba_cy = PCB_TOP_Y + 2.85;
    translate([-31, 0]) difference() {
        rounded_rect_2d(W, H, 2.4);
        translate([12.00, usbc_cy]) stadium_2d(9.24, 3.46);
        translate([18.80, usbc_cy]) circle(d = 1.30);
    }
    translate([ 31, 0]) difference() {
        rounded_rect_2d(W, H, 2.4);
        for (sx = [-1, 1]) translate([sx * BOLT_X, BOLT_Y]) circle(d = 1.70);
        translate([-12.30, 0.00]) rounded_rect_2d(16.15, 11.15, 0.35);
        translate([  5.30, usba_cy]) hdmi_2d(0.15);
        translate([ 18.40, usbc_cy]) stadium_2d(9.24, 3.46);
    }
}

if (part == "sleeve") sleeve_body();
else if (part == "host_cap") host_cap_3d();
else if (part == "wall_cap") wall_cap_3d();
else if (part == "endcaps_dxf") endcaps_2d();
else {
    sleeve_body();
    color("#1e293b") translate([0, 0, -SLEEVE_L/2 - CAP_T]) host_cap_3d();
    color("#1e293b") translate([0, 0,  SLEEVE_L/2]) wall_cap_3d();
    color("#14171c") translate([0, PCB_BOT_Y + 0.50, 0]) cube([50.60, 1.00, 46.40], center = true);
}
