// Para Line HDMI — OEM Custom-Shell USB-C DP Alt-Mode Male to HDMI 2.0b (4K@60Hz HDR) Pocket Adapter Tail
// Total Length: 146.50 mm (~16 g, Bus-Powered <280 mW via CS5265AN / GSV2201D internal active converter module)
// Co-Anodized #23262A 180# Bead-Blasted 6061-T6 CNC Aluminum Heads with Top-Left 1 : 0.618 Mark #1 Laser Emblem:
//   1. Upstream USB-C Male Head (12.40 x 5.24 x 13.50 mm — 100% shared CNC tooling with Para Line FPC!)
//   2. Matte-Black 10.80 x 2.05 mm Flexible Shielded Coaxial FPC Ribbon (98.50 mm clear span, 10,000-bend rated)
//   3. Downstream Ultra-Slim HDMI Type-A Female Converter Unibody (21.60 x 9.20 x 28.00 mm)

$fn = 120;
part = "assembly"; // "assembly", "heads", "fpc", "shells"

module stadium_2d(w, h) {
    dx = max((w - h) / 2.0, 0.01);
    hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
}

module rounded_box_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}

module hdmi_a_cavity_2d(tol = 0.0) {
    offset(r = tol) polygon(points = [
        [-7.00,  2.28], [ 7.00,  2.28],
        [ 7.00, -0.50], [ 5.55, -2.28],
        [-5.55, -2.28], [-7.00, -0.50]
    ]);
}

module line_hdmi_heads() {
    color("#23262A") {
        // 1. Upstream USB-C Male CNC Aluminum Sleeve (local Z = -66.65 .. -53.15 mm; shares Para Line CNC head!)
        difference() {
            hull() {
                translate([0, 0, -66.20]) linear_extrude(height = 12.60) stadium_2d(12.40, 5.24);
                translate([0, 0, -66.65]) linear_extrude(height = 13.50) stadium_2d(11.90, 4.74);
            }
            // Mark #1 top-left laser pocket on USB-C plug head
            translate([-2.30, 5.24/2 - 0.10, -62.50]) cube([4.20, 0.25, 0.62], center = true);
            translate([-3.10, 5.24/2 - 0.10, -61.20]) cube([2.60, 0.25, 0.62], center = true);
            // Plug tongue & FPC entry reliefs
            translate([0, 0, -67.20]) linear_extrude(height = 3.00) stadium_2d(8.34, 2.56);
            translate([0, 0, -55.00]) cube([10.90, 2.15, 4.50], center = true);
        }

        // 2. Downstream HDMI Type-A 4K60 Active Converter CNC Aluminum Unibody (local Z = +45.35 .. +73.35 mm, 28.00 mm long)
        difference() {
            hull() {
                translate([0, 0, 45.85]) linear_extrude(height = 27.00) rounded_box_2d(21.60, 9.20, 2.40);
                translate([0, 0, 45.35]) linear_extrude(height = 28.00) rounded_box_2d(20.90, 8.50, 2.05);
            }
            // Mark #1 Iconic Top-Left 1 : 0.618 Dual-Bar Pocket on HDMI Converter Body
            translate([-4.80, 9.20/2 - 0.11, 51.80]) cube([7.60, 0.28, 1.05], center = true);
            translate([-6.25, 9.20/2 - 0.11, 54.05]) cube([4.70, 0.28, 1.05], center = true);
            // FPC ribbon rear entry slot
            translate([0, 0, 46.50]) cube([10.90, 2.15, 4.00], center = true);
            // Downstream HDMI Type-A Female Receptacle Cutout + Beveled Lead-in
            translate([0, 0, 62.50]) linear_extrude(height = 12.00) hdmi_a_cavity_2d(0.22);
            hull() {
                translate([0, 0, 72.90]) linear_extrude(height = 0.10) hdmi_a_cavity_2d(0.22);
                translate([0, 0, 73.45]) linear_extrude(height = 0.10) hdmi_a_cavity_2d(0.65);
            }
        }
    }
}

module line_hdmi_fpc() {
    // 98.50 mm Flat Shielded Coaxial FPC Ribbon (local Z = -53.15 .. +45.35 mm, overlapped 1.5 mm into both strain reliefs)
    color("#141619")
    translate([0, 0, -3.90])
        linear_extrude(height = 101.50, center = true)
            stadium_2d(10.80, 2.05);
}

module line_hdmi_shells() {
    color("#cbd5e1") {
        // Upstream 24P USB-C Male Stainless Tongue (protrudes 6.50 mm to local Z = -73.15 mm)
        difference() {
            translate([0, 0, -69.90]) linear_extrude(height = 6.60, center = true) stadium_2d(8.26, 2.42);
            translate([0, 0, -70.40]) linear_extrude(height = 6.20, center = true) stadium_2d(7.70, 1.86);
        }
        // Downstream HDMI-A Female Stainless Inner Shield Rim + Center Gold/LCP Tongue
        difference() {
            translate([0, 0, 68.10]) linear_extrude(height = 10.20, center = true) hdmi_a_cavity_2d(0.16);
            translate([0, 0, 68.40]) linear_extrude(height = 10.40, center = true) hdmi_a_cavity_2d(-0.22);
        }
        translate([0, 0.35, 68.30]) cube([10.40, 0.72, 8.60], center = true);
    }
}

if (part == "heads") line_hdmi_heads();
else if (part == "fpc") line_hdmi_fpc();
else if (part == "shells") line_hdmi_shells();
else {
    line_hdmi_heads();
    line_hdmi_fpc();
    line_hdmi_shells();
}
