// Para Console Tail — Same-Bath #23262A 6061-T6 CNC Inline Hardware UART2 + 5V Power Pass-Through Adapter
// Shares exact 12.40 x 5.24 mm stadium-chamfered cross-section with Para Bit & Para Line (zero mold NRE!)
// Fixed Mark-#1-Up Orientation pairs directly with passive 33R + ESD protected C1 SBU1/SBU2 on Para Card (saving 5 SBU mux ICs!).

$fn = 120;
part = "console_shell";

W = 12.40;
H = 5.24;

module rounded_rect_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}

module stadium_2d(w, h) {
    dx = (w - h) / 2.0;
    hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); }
}

module console_shell_3d(len_z = 18.00) {
    difference() {
        hull() {
            linear_extrude(height = len_z - 0.60, center = true) rounded_rect_2d(W, H, 1.35);
            linear_extrude(height = len_z, center = true) rounded_rect_2d(W - 0.60, H - 0.60, 1.05);
        }
        cube([10.70, 3.60, len_z - 2.20], center = true);
        translate([0, 0, -len_z/2]) linear_extrude(height = 3.0, center = true) stadium_2d(8.42, 2.58);
        translate([0, 0,  len_z/2]) linear_extrude(height = 3.0, center = true) stadium_2d(9.20, 3.42);
        // Top-Left Mark #1 Para Logo (also serves as tactile/visual UP orientation key!)
        translate([-2.50, H/2 - 0.08, -4.50]) cube([4.80, 0.22, 0.72], center = true);
        translate([-3.42, H/2 - 0.08, -3.10]) cube([2.97, 0.22, 0.72], center = true);
    }
}

color("#23262A") console_shell_3d();
