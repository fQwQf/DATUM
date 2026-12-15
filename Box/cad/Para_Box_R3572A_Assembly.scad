// Para Box Assemble-and-Run Enclosure — Purified Compact Edition (31.1% Smaller Volume!)
// Outer Envelope: 102.0 x 92.0 x 23.5 mm (220.5 cm^3; 6063-T5 Sleeve + 6061-T6 2.2mm End-Caps, Obsidian Black #23262A)
// Architecture (Phoenix field-bus externalized to Para Hub Iso USB-C pod):
//   - Front End-Cap: 100% cable-free minimalist facade (diamond-cut chamfer, architectural reveal groove,
//     flush Ø6.6mm machined power button, 2x Ø1.3mm micro-pinhole diffused status LEDs: PWR & UPS).
//   - Internal Compact Two-Zone Stack:
//       Upper Rear (Z in [-23.2, +43.8]): Firefly R3572A (95 x 67 x 1.6 mm, bottom M.2 2280 NVMe).
//       Lower Front (Z in [-42.5, +11.5]): 15.02 Wh 1S Li-ion Pouch Cell (94.5 x 54.0 x 4.3 mm, zero-glue tray).
//       Lower Rear (Z in [+16.8, +43.8]): Para_Box_UPS_Power_4L (90.0 x 27.0 x 1.2 mm, native 1.8V I2C2 telemetry).
//   - Rear End-Cap (Stepped 0.85mm Outer Bezel Lip + ±0.15mm Exact Connector Contours):
//       Upper Row: 2x mid-mount 1GbE RJ45 (+38.50, +21.70), 6-vertex beveled HDMI 2.1 (+4.50),
//                  2x single-deck USB 3.0 (-14.95, -32.15), Recovery/MaskRom pinholes (+40.50, +44.50).
//       Lower Center: 36W USB-C PD IN (+4.50, vertically aligned directly beneath HDMI 2.1!) + PD OK (+13.00) & CHG (-4.00) LEDs.

$fn = 96;
part = "assembly"; // "assembly", "cutaway", "sleeve", "front_cap", "rear_cap", "endcaps_dxf"
render_flat = false;

W = 102.0;
D = 92.0;
H = 23.5;
WALL = 2.0;
CAP_T = 2.2;
LIP_T = 0.85;
SLEEVE_L = D - 2 * CAP_T; // 87.6 mm (Z in [-43.8, +43.8])

R3572_BOT_Y = -1.35;
R3572_TOP_Y = R3572_BOT_Y + 1.60; // +0.25 mm
UPS_BOT_Y   = -9.10;
UPS_TOP_Y   = UPS_BOT_Y + 1.20;   // -7.90 mm

module rounded_rect_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}

module stadium_2d(w, h) {
    if (w >= h) {
        dx = (w - h) / 2.0;
        hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
    } else {
        dy = (h - w) / 2.0;
        hull() { translate([0, -dy]) circle(d = w); translate([0, dy]) circle(d = w); }
    }
}

module hdmi_profile_2d(c = 0.16) {
    offset(r = c) polygon(points = [
        [-5.40, -2.80], [ 5.40, -2.80], [ 7.50, -0.70],
        [ 7.50,  2.80], [-7.50,  2.80], [-7.50, -0.70]
    ]);
}

module sleeve_body() {
    color("#23262A")
    difference() {
        linear_extrude(height = SLEEVE_L, center = true)
            rounded_rect_2d(W, H, 3.2);
        linear_extrude(height = SLEEVE_L + 2.0, center = true)
            rounded_rect_2d(W - 2*WALL, H - 2*WALL, 1.6);
        // Mark #1 Iconic IDE-File Para Logo (Top-Left, Left-Aligned 1 : 0.618 dual-bar CNC/laser pocket, 0.26 mm deep)
        translate([31.50,  H/2 - 0.13,  31.30]) cube([15.00, 0.34, 2.00], center = true);
        translate([34.365, H/2 - 0.13,  26.90]) cube([ 9.27, 0.34, 2.00], center = true);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*48.8, sy*8.8, 0])
                cylinder(h = SLEEVE_L + 2, d = 1.70, center = true);
    }
    // Internal extruded support ledges for R3572A (-1.35mm) and rear UPS Power 4L (-9.10mm) + corner screw ribs
    color("#2b3038") {
        for (sx = [-1, 1]) {
            translate([sx*(W/2 - WALL - 1.2), R3572_BOT_Y - 0.75, 10.3]) cube([2.4, 1.5, 67.0], center = true);
            translate([sx*(W/2 - WALL - 2.2), UPS_BOT_Y - 0.32,   30.3]) cube([4.4, 0.65, 27.0], center = true);
        }
    }
}

module front_cap_3d() {
    difference() {
        hull() {
            translate([0, 0, 0.6]) linear_extrude(height = CAP_T - 0.6) rounded_rect_2d(W, H, 3.2);
            linear_extrude(height = 0.05) rounded_rect_2d(W - 1.1, H - 1.1, 2.7);
        }
        translate([0, -3.6, -0.1]) cube([W - 22.0, 0.50, 0.40], center = true);
        difference() {
            translate([-34.0, 1.0, -0.1]) cylinder(h = 0.75, d = 7.4);
            translate([-34.0, 1.0, -0.2]) cylinder(h = 0.95, d = 6.7);
        }
        for (lx = [35.0, 30.0])
            translate([lx, 1.0, -0.5]) cylinder(h = CAP_T + 1.0, d = 1.35);
    }
}

module front_cap_2d() {
    difference() {
        rounded_rect_2d(W, H, 3.2);
        for (lx = [35.0, 30.0])
            translate([lx, 1.0]) circle(d = 1.35);
    }
}

module rear_cap_apertures_2d(extra = 0.0) {
    // Upper Row: Firefly R3572A (pcb_top = +0.25 mm; redundant raw DCIN Type-C at -44.60 covered!)
    translate([ 38.50, R3572_TOP_Y + 3.50]) rounded_rect_2d(16.20 + 2*extra, 11.35 + 2*extra, 0.42);
    translate([ 21.70, R3572_TOP_Y + 3.50]) rounded_rect_2d(16.20 + 2*extra, 11.35 + 2*extra, 0.42);
    translate([  4.50, R3572_TOP_Y + 4.20]) hdmi_profile_2d(0.16 + extra);
    translate([-14.95, R3572_TOP_Y + 5.42]) rounded_rect_2d(14.70 + 2*extra,  7.30 + 2*extra, 0.42);
    translate([-32.15, R3572_TOP_Y + 5.42]) rounded_rect_2d(14.70 + 2*extra,  7.30 + 2*extra, 0.42);
    translate([ 44.50, R3572_TOP_Y - 2.10]) circle(d = 1.7 + extra);
    translate([ 40.50, R3572_TOP_Y - 2.10]) circle(d = 1.7 + extra);

    // Lower Center: 36W USB-C PD IN (+4.50, aligned directly under HDMI!) + PD OK (+13.00) & CHG (-4.00) LEDs
    translate([  4.50, UPS_TOP_Y + 1.58]) stadium_2d(9.24 + 2*extra, 3.46 + 2*extra);
    translate([ 13.00, UPS_TOP_Y + 1.58]) circle(d = 1.6 + extra);
    translate([ -4.00, UPS_TOP_Y + 1.58]) circle(d = 1.6 + extra);
}

module rear_cap_3d() {
    difference() {
        hull() {
            linear_extrude(height = CAP_T - 0.55) rounded_rect_2d(W, H, 3.2);
            translate([0, 0, CAP_T - 0.05]) linear_extrude(height = 0.05) rounded_rect_2d(W - 0.9, H - 0.9, 2.7);
        }
        // 4 corner M2 countersunk black Torx T6 fasteners (clear of ETH0 at +46.60mm!)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx*48.8, sy*8.8, -0.5]) cylinder(h = CAP_T + 1.0, d = 2.20);
            translate([sx*48.8, sy*8.8, CAP_T - 0.95]) cylinder(h = 1.05, d1 = 2.20, d2 = 3.70);
        }
        translate([0, 0, -0.5]) linear_extrude(height = CAP_T + 1.0) rear_cap_apertures_2d(0.0);
        translate([0, 0, -0.1]) linear_extrude(height = CAP_T - LIP_T + 0.1) {
            rear_cap_apertures_2d(0.60);
            translate([-44.60, R3572_TOP_Y + 4.52]) rounded_rect_2d(5.2, 10.4, 0.8);
        }
    }
}

module rear_cap_2d() {
    difference() {
        rounded_rect_2d(W, H, 3.2);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*48.8, sy*8.8]) circle(d = 2.20);
        rear_cap_apertures_2d(0.0);
    }
}

module internal_modules() {
    color("#2563eb") translate([0, -7.30, -15.5]) cube([94.5, 4.3, 54.0], center = true);
    color("#065f46") translate([0, R3572_BOT_Y + 0.8, 10.3]) cube([95.0, 1.6, 67.0], center = true);
    color("#1e293b") translate([0, R3572_BOT_Y - 1.3,  9.5]) cube([22.0, 2.4, 80.0], center = true);
    color("#0f766e") translate([0, UPS_BOT_Y + 0.6,   30.3]) cube([90.0, 1.2, 27.0], center = true);
}

module _scene() {
    if (part == "sleeve") {
        sleeve_body();
    } else if (part == "front_cap") {
        front_cap_3d();
    } else if (part == "rear_cap") {
        rear_cap_3d();
    } else if (part == "endcaps_dxf") {
        translate([-56, 0]) front_cap_2d();
        translate([ 56, 0]) rear_cap_2d();
    } else if (part == "cutaway") {
        difference() {
            sleeve_body();
            translate([0, H/2, 0]) cube([W + 4, H, SLEEVE_L + 4], center = true);
        }
        internal_modules();
    } else {
        sleeve_body();
        color("#1e293b") translate([0, 0, -SLEEVE_L/2 - CAP_T]) front_cap_3d();
        color("#1e293b") translate([0, 0,  SLEEVE_L/2]) rear_cap_3d();
        internal_modules();
    }
}
if (render_flat) rotate([90, 0, 0]) _scene(); else _scene();
