// Para Box EVT-1 Assemble-and-Run Enclosure (Matched 1:1 to Firefly R3572A + EVT-1 UPS & IsoField PCBs)
// Outer Envelope: 104.0 x 108.0 x 24.0 mm (6061-T6 / 6063-T5 Obsidian Black #23262A + Mark #1)
// Holds:
//   1. Firefly R3572A SBC (95.0 x 67.0 x 13.5 mm, 4x M3 standoffs on exact 88.0 x 35.0 mm centers)
//   2. Para_Box_UPS_Power_4L (95.0 x 34.0 x 1.2 mm) co-planar front power/UPS deck
//   3. Para_Box_IsoField_2L (88.0 x 42.0 x 1.2 mm) upper-front 2.5kV isolated field mezzanine
//   4. Zero-glue bottom compartment for CS-CAS310SL.1 1S 3.85V 15.02Wh Li-ion battery (95 x 54 x 4.3 mm)

$fn = 44;
part = "assembly";
render_flat = false; // "assembly", "cutaway", "sleeve", "front_cap", "rear_cap", "endcaps_dxf"

W = 104.0;
D = 108.0;
H = 24.0;
WALL = 2.2;
CAP_T = 2.5;
SLEEVE_L = D - 2 * CAP_T; // 103.0 mm

module rounded_rect_2d(w, h, r) {
    offset(r = r) offset(delta = -r) square([w, h], center = true);
}

module sleeve_body() {
    color("#23262A")
    difference() {
        linear_extrude(height = SLEEVE_L, center = true)
            rounded_rect_2d(W, H, 3.0);
        // Main upper electronics chamber & lower isolated zero-glue battery bay
        linear_extrude(height = SLEEVE_L + 2.0, center = true) {
            // Battery pocket (96.0 x 5.0 mm below 1.2mm aluminum thermal partition!)
            translate([0, -H/2 + WALL + 2.5]) square([96.4, 5.0], center = true);
            // Main electronics bay above thermal shelf
            translate([0, 3.1]) square([W - 2*WALL, H - 2*WALL - 6.2], center = true);
        }
        // Mark #1 golden-ratio parallel datum grooves on top left
        translate([-W/2 + 10, H/2 - 0.25, -SLEEVE_L/2 + 12]) cube([18.0, 0.5, 0.9]);
        translate([-W/2 + 10, H/2 - 0.25, -SLEEVE_L/2 + 14.2]) cube([11.1, 0.5, 0.9]);
        // 4x M2.5 end-cap tapped corner bosses
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(W/2 - 3.6), sy*(H/2 - 3.6), 0])
                cylinder(h = SLEEVE_L + 2, d = 2.05, center = true);
    }
    // Internal M3 standoffs matching Firefly R3572A (88.0 x 35.0 mm exact Page-6 grid) & UPS 4L board
    color("#334155") {
        // R3572A sits at rear: center Y_board = +17.0 mm
        for (sx = [-44.0, 44.0], sz = [-17.5, 17.5])
            translate([sx, -H/2 + WALL + 6.2, 17.0 + sz])
                rotate([-90, 0, 0]) difference() {
                    cylinder(h = 3.2, d = 5.6);
                    translate([0,0,-0.5]) cylinder(h = 4.5, d = 2.5);
                }
        // Front UPS board (95x34mm) M2 standoffs: center Z = -34.5 mm
        for (sx = [-44.0, 44.0], sz = [-13.5, 13.5])
            translate([sx, -H/2 + WALL + 6.2, -34.5 + sz])
                rotate([-90, 0, 0]) difference() {
                    cylinder(h = 3.2, d = 4.8);
                    translate([0,0,-0.5]) cylinder(h = 4.5, d = 1.7);
                }
    }
}

module rear_cap_2d() {
    pcb_y = -H/2 + WALL + 6.2 + 3.2 + 1.6; // Top surface of R3572A PCB
    difference() {
        rounded_rect_2d(W, H, 3.0);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(W/2 - 3.6), sy*(H/2 - 3.6)]) circle(d = 2.7);
        // Firefly R3572A exact rear row (95mm wide: 2x GbE RJ45, HDMI 2.1, 2x USB3.0 Type-A, Type-C, MaskRom/Reset pinholes)
        translate([-30.5, pcb_y + 5.5]) square([32.5, 13.8], center = true); // Dual RJ45
        translate([-5.5,  pcb_y + 3.2]) square([16.0, 6.8], center = true);  // HDMI 2.1
        translate([19.5,  pcb_y + 5.2]) square([29.5, 12.2], center = true); // 2x USB 3.0 Type-A
        translate([41.0,  pcb_y + 2.0]) square([10.0, 4.2], center = true);  // Type-C
        translate([-43.5, pcb_y - 2.2]) circle(d = 2.0); // MaskRom pinhole
        translate([-39.5, pcb_y - 2.2]) circle(d = 2.0); // Recovery pinhole
    }
}

module front_cap_2d() {
    ups_y = -H/2 + WALL + 6.2 + 3.2 + 1.2;
    iso_y = ups_y + 6.5;
    difference() {
        rounded_rect_2d(W, H, 3.0);
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(W/2 - 3.6), sy*(H/2 - 3.6)]) circle(d = 2.7);
        // UPS USB-C PD 36W Power Input + AC/CHG LEDs
        translate([-30.5, ups_y + 1.8]) square([10.2, 4.2], center = true);
        translate([-18.0, ups_y + 1.8]) circle(d = 2.0);
        translate([-14.0, ups_y + 1.8]) circle(d = 2.0);
        // 2.5kV Isolated 7-Pin Phoenix Contact 1778816 / 1778887 Window
        translate([12.0, iso_y + 1.5]) square([24.8, 8.2], center = true);
    }
}

module internal_modules() {
    // 1. Bottom 15.02Wh Zero-Glue 1S Li-ion Battery (CS-CAS310SL.1: 95 x 54 x 4.3 mm)
    color("#2563eb") translate([0, -H/2 + WALL + 2.3, -10.0]) cube([94.5, 4.3, 54.0], center = true);
    // 2. Firefly R3572A SBC (95 x 67 x 1.6 mm) + Bottom M.2 2280 NVMe + Rear RJ45/HDMI/USB3
    pcb_y = -H/2 + WALL + 6.2 + 3.2;
    color("#065f46") translate([0, pcb_y + 0.8, 17.0]) cube([95.0, 1.6, 67.0], center = true);
    color("#1e293b") translate([0, pcb_y - 1.2, 18.0]) cube([80.0, 2.2, 22.0], center = true); // M.2 2280 SSD
    color("#94a3b8") translate([-30.5, pcb_y + 7.0, 44.0]) cube([31.5, 11.5, 14.0], center = true); // 2x RJ45
    color("#94a3b8") translate([19.5, pcb_y + 6.5, 44.0]) cube([28.0, 10.5, 14.0], center = true);  // 2x USB3
    // 3. Para_Box_UPS_Power_4L (95 x 34 x 1.2 mm)
    color("#0f766e") translate([0, pcb_y + 0.6, -34.5]) cube([95.0, 1.2, 34.0], center = true);
    // 4. Para_Box_IsoField_2L (84 x 36 x 1.2 mm) on M2 brass standoffs
    color("#1d4ed8") translate([4.0, pcb_y + 7.1, -33.5]) cube([88.0, 1.2, 42.0], center = true);
    color("#16a34a") translate([12.0, pcb_y + 9.5, -48.5]) cube([23.1, 4.2, 7.5], center = true); // Phoenix 7P
}

module _scene() {
if (part == "sleeve") {
    sleeve_body();
} else if (part == "front_cap") {
    linear_extrude(height = CAP_T) front_cap_2d();
} else if (part == "rear_cap") {
    linear_extrude(height = CAP_T) rear_cap_2d();
} else if (part == "endcaps_dxf") {
    translate([-60, 0]) front_cap_2d();
    translate([60, 0]) rear_cap_2d();
} else if (part == "cutaway") {
    difference() {
        sleeve_body();
        translate([0, H/2, 0]) cube([W + 4, H, SLEEVE_L + 4], center = true);
    }
    internal_modules();
} else {
    sleeve_body();
    color("#1e293b") translate([0, 0, -SLEEVE_L/2 - CAP_T/2]) linear_extrude(height = CAP_T, center = true) front_cap_2d();
    color("#1e293b") translate([0, 0,  SLEEVE_L/2 + CAP_T/2]) linear_extrude(height = CAP_T, center = true) rear_cap_2d();
    internal_modules();
}

}
if (render_flat) rotate([90, 0, 0]) _scene(); else _scene();
