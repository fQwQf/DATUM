// Para Hub KVM (Miniaturized Thumb-Size Edition) — Pocket HDMI 1080p60 UVC + USB HID BIOS Crash-Cart
// Outer Envelope: 44.00 x 32.00 x 10.50 mm (14.8 cm^3 — reduced 69.5% from 48.5 cm^3; shares 32.0 x 10.5 mm extrusion die with Para Hub Iso!)
// Houses: Double-sided Matte-Black Para_Hub_KVM_2L (40.40 x 28.60 x 1.00 mm) in slide rail (PCB_BOT_Y = -2.23, PCB_TOP_Y = -1.23 mm).
//   - Console Cap (-Z = -22.00 mm): Zero-Screw Upstream Face w/ USB-C Console (X = 0.00, Y = +0.35 mm) + CAP green LED (X = +8.00 mm).
//   - Target Cap  (+Z = +22.00 mm): HDMI 1080p60 Capture IN (X = -5.50, Y = +1.55 mm) + Target USB-C HID OUT (X = +7.70, Y = +0.35 mm)
//     + 2x corner-safe M1.6 Torx T5 tie-bolts at (+-12.15, -2.55 mm — 100% clear of both R=2.2 outer corner bevels and port openings!).

$fn = 120;
part = "assembly";

W = 32.00;
H = 10.50;
L = 44.00;
WALL_X = 1.30;
WALL_Y = 0.90;
CAP_T = 1.80;
LIP_T = 0.70;
SLEEVE_L = L - 2 * CAP_T; // 40.40 mm

BOLT_X = 12.15;
BOLT_Y = -2.55;

PCB_BOT_Y = -2.23;
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -1.23 mm

module rounded_rect_2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium_2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }
module hdmi_2d(tol = 0.15) { offset(r = tol) polygon(points = [[-5.4, -2.8], [5.4, -2.8], [7.5, -0.7], [7.5, 2.8], [-7.5, 2.8], [-7.5, -0.7]]); }

module sleeve_body() {
    color("#23262A")
    difference() {
        union() {
            difference() {
                linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 2.2);
                linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.1);
            }
            for (sx = [-1, 1]) {
                translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L, d = 2.75, center = true);
                translate([sx * (W/2 - WALL_X - 0.55), PCB_BOT_Y - 0.35, 0]) cube([1.1, 0.70, SLEEVE_L - 1.6], center = true);
            }
        }
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.22 mm deep)
        translate([-7.10,  H/2 - 0.11, -13.20]) cube([8.20, 0.28, 1.15], center = true);
        translate([-8.665, H/2 - 0.11, -10.65]) cube([5.07, 0.28, 1.15], center = true);
        for (sx = [-1, 1]) translate([sx * BOLT_X, BOLT_Y, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.35, center = true);
    }
}

module console_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58; // +0.35 mm
    difference() {
        union() {
            hull() {
                translate([0, 0, 0.40]) linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.2);
                linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 1.85);
            }
            for (sx = [-1, 1])
                translate([sx * BOLT_X, BOLT_Y, CAP_T]) cylinder(h = 1.60, d = 2.70);
        }
        for (sx = [-1, 1])
            translate([sx * BOLT_X, BOLT_Y, 0.75]) cylinder(h = CAP_T + 2.2, d = 1.30);
        translate([0.00, usbc_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([0.00, usbc_cy, LIP_T]) linear_extrude(height = CAP_T) stadium_2d(10.2, 4.3);
        difference() {
            translate([0.00, usbc_cy, -0.05]) linear_extrude(height = 0.25) stadium_2d(10.70, 4.85);
            translate([0.00, usbc_cy, -0.10]) linear_extrude(height = 0.40) stadium_2d(9.85, 4.00);
        }
        translate([8.00, usbc_cy, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.30);
    }
}

module target_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58; // +0.35 mm
    hdmi_cy = PCB_TOP_Y + 2.78; // +1.55 mm
    difference() {
        hull() {
            linear_extrude(height = CAP_T - 0.40) rounded_rect_2d(W, H, 2.2);
            translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.75, H - 0.75, 1.85);
        }
        for (sx = [-1, 1]) {
            translate([sx * BOLT_X, BOLT_Y, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.65);
            translate([sx * BOLT_X, BOLT_Y, CAP_T - 0.60]) cylinder(h = 0.65, d1 = 1.65, d2 = 2.65);
        }
        translate([-5.50, hdmi_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) hdmi_2d(0.15);
        translate([-5.50, hdmi_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) hdmi_2d(0.55);
        translate([ 7.70, usbc_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([ 7.70, usbc_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) stadium_2d(10.0, 4.1);
    }
}

module endcaps_2d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    hdmi_cy = PCB_TOP_Y + 2.78;
    translate([-20, 0]) difference() {
        rounded_rect_2d(W, H, 2.2);
        translate([0.00, usbc_cy]) stadium_2d(9.24, 3.46);
        translate([8.00, usbc_cy]) circle(d = 1.30);
    }
    translate([ 20, 0]) difference() {
        rounded_rect_2d(W, H, 2.2);
        for (sx = [-1, 1]) translate([sx * BOLT_X, BOLT_Y]) circle(d = 1.65);
        translate([-5.50, hdmi_cy]) hdmi_2d(0.15);
        translate([ 7.70, usbc_cy]) stadium_2d(9.24, 3.46);
    }
}

if (part == "sleeve") sleeve_body();
else if (part == "console_cap") console_cap_3d();
else if (part == "target_cap") target_cap_3d();
else if (part == "endcaps_dxf") endcaps_2d();
else {
    sleeve_body();
    color("#1e293b") translate([0, 0, -SLEEVE_L/2 - CAP_T]) console_cap_3d();
    color("#1e293b") translate([0, 0,  SLEEVE_L/2]) target_cap_3d();
    color("#14171c") translate([0, PCB_BOT_Y + 0.50, 0]) cube([28.60, 1.00, 40.40], center = true);
}
