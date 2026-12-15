// Para Hub KVM (Miniaturized Thumb-Size Edition) — Pocket HDMI 1080p60 UVC + USB HID BIOS Crash-Cart
// Outer Envelope: 44.00 x 32.00 x 10.50 mm (14.8 cm^3 — reduced 69.5% from 48.5 cm^3; shares 32.0 x 10.5 mm extrusion die with Para Hub Iso!)
// Houses: Double-sided Para_Hub_KVM_2L (40.40 x 28.60 x 1.00 mm) in lower slide rail (PCB_BOT_Y = -2.60, PCB_TOP_Y = -1.60 mm).
//   - Console Cap (-Z = -22.00 mm): USB-C Console (X = 0.00, Y = -0.02 mm) + CAP green LED (X = +8.00 mm).
//   - Target Cap  (+Z = +22.00 mm): HDMI 1080p60 Capture IN (X = -5.40, Y = +1.20 mm) + Target USB-C HID OUT (X = +8.60, Y = -0.02 mm).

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

PCB_BOT_Y = -2.60;
PCB_TOP_Y = PCB_BOT_Y + 1.00; // -1.60 mm

module rounded_rect_2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium_2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }
module hdmi_2d(tol = 0.15) { offset(r = tol) polygon(points = [[-5.4, -2.8], [5.4, -2.8], [7.5, -0.7], [7.5, 2.8], [-7.5, 2.8], [-7.5, -0.7]]); }

module sleeve_body() {
    color("#23262A")
    difference() {
        linear_extrude(height = SLEEVE_L, center = true) rounded_rect_2d(W, H, 2.2);
        linear_extrude(height = SLEEVE_L + 2.0, center = true) rounded_rect_2d(W - 2*WALL_X, H - 2*WALL_Y, 1.1);
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.22 mm deep)
        translate([-7.10,  H/2 - 0.11, -13.20]) cube([8.20, 0.28, 1.15], center = true);
        translate([-8.665, H/2 - 0.11, -10.65]) cube([5.07, 0.28, 1.15], center = true);
        for (sx = [-1, 1]) translate([sx * 13.20, -2.85, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.30, center = true);
    }
    color("#2b3038")
    for (sx = [-1, 1]) {
        difference() {
            translate([sx * 13.20, -2.85, 0]) cylinder(h = SLEEVE_L, d = 2.90, center = true);
            translate([sx * 13.20, -2.85, 0]) cylinder(h = SLEEVE_L + 2.0, d = 1.30, center = true);
        }
        translate([sx * (W/2 - WALL_X - 0.55), PCB_BOT_Y - 0.35, 0]) cube([1.1, 0.70, SLEEVE_L - 1.6], center = true);
    }
}

module console_cap_3d() {
    usbc_cy = PCB_TOP_Y + 1.58; // -0.02 mm
    difference() {
        union() {
            hull() {
                translate([0, 0, 0.45]) linear_extrude(height = CAP_T - 0.45) rounded_rect_2d(W, H, 2.2);
                linear_extrude(height = 0.05) rounded_rect_2d(W - 0.8, H - 0.8, 1.85);
            }
            for (sx = [-1, 1])
                translate([sx * 13.20, -2.85, CAP_T]) cylinder(h = 1.60, d = 2.85);
        }
        for (sx = [-1, 1])
            translate([sx * 13.20, -2.85, 0.75]) cylinder(h = CAP_T + 2.2, d = 1.30);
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
    usbc_cy = PCB_TOP_Y + 1.58; // -0.02 mm
    hdmi_cy = PCB_TOP_Y + 2.80; // +1.20 mm
    difference() {
        hull() {
            linear_extrude(height = CAP_T - 0.45) rounded_rect_2d(W, H, 2.2);
            translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.8, H - 0.8, 1.85);
        }
        for (sx = [-1, 1]) {
            translate([sx * 13.20, -2.85, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.70);
            translate([sx * 13.20, -2.85, CAP_T - 0.65]) cylinder(h = 0.70, d1 = 1.70, d2 = 2.90);
        }
        translate([-5.40, hdmi_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) hdmi_2d(0.15);
        translate([-5.40, hdmi_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) hdmi_2d(0.60);
        translate([ 8.60, usbc_cy, -0.5]) linear_extrude(height = CAP_T + 1.0) stadium_2d(9.24, 3.46);
        translate([ 8.60, usbc_cy, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) stadium_2d(10.2, 4.3);
    }
}

module endcaps_2d() {
    usbc_cy = PCB_TOP_Y + 1.58;
    hdmi_cy = PCB_TOP_Y + 2.80;
    translate([-20, 0]) difference() {
        rounded_rect_2d(W, H, 2.2);
        translate([0.00, usbc_cy]) stadium_2d(9.24, 3.46);
        translate([8.00, usbc_cy]) circle(d = 1.30);
    }
    translate([ 20, 0]) difference() {
        rounded_rect_2d(W, H, 2.2);
        for (sx = [-1, 1]) translate([sx * 13.20, -2.85]) circle(d = 1.70);
        translate([-5.40, hdmi_cy]) hdmi_2d(0.15);
        translate([ 8.60, usbc_cy]) stadium_2d(9.24, 3.46);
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
    color("#065f46") translate([0, PCB_BOT_Y + 0.50, 0]) cube([28.60, 1.00, 40.40], center = true);
}
