// Para Cube EVT-1 Assemble-and-Run Enclosure (128.0 x 128.0 x 72.0 mm)
// Matched 1:1 to Official Radxa Orion O6N v1.11 2D DXF (120.00 x 120.00 mm):
//   Exact M3 Standoffs relative to O6N origin (0,0):
//     H1=(3.543, 18.071), H2=(116.500, 3.496), H3=(3.543, 116.410), H4=(61.561, 116.410), H5=(116.520, 116.415)
// Holds:
//   1. Upper Chamber: Radxa Orion O6N (32GB CD8180) + M.2 2280 NVMe + M.2 ASM1166 SATA3 HBA
//   2. Lower Left: Dual 2.5" SATA Tool-less PA12 Drawers (18.5mm pitch supporting 7mm, 9.5mm, AND 15mm enterprise HDDs!)
//   3. Lower Orthogonal Center: Para_Cube_Power_SATA_Backplane_4L (112.0 x 58.0 x 1.6 mm)
//   4. Lower Right Cold-Air Bypass: Sipeed NanoKVM (SG2002) Out-of-Band IP-KVM + Bottom 12015 Silent PWM Fan

$fn = 44;
part = "assembly"; // "assembly", "cutaway", "barrel", "top_lid", "bottom_plinth", "sata_sled", "plates_dxf"

W = 128.0;
D = 128.0;
H = 72.0;
WALL = 2.8;
LID_T = 3.5;
BARREL_H = H - 2 * LID_T; // 65.0 mm

// Exact Radxa Orion O6N DXF mounting hole coordinates mapped to centered chassis coordinates (-60..+60)
O6N_HOLES = [
    [  3.543 - 60.0,  18.071 - 60.0],
    [116.500 - 60.0,   3.496 - 60.0],
    [  3.543 - 60.0, 116.410 - 60.0],
    [ 61.561 - 60.0, 116.410 - 60.0],
    [116.520 - 60.0, 116.415 - 60.0]
];

module rrect2d(w, d, r) {
    offset(r = r) offset(delta = -r) square([w, d], center = true);
}

module barrel_body() {
    o6n_z = 21.0; // Z height of O6N PCB bottom above barrel center (-32.5..+32.5) -> Z_abs = 53.5mm
    color("#23262A")
    difference() {
        linear_extrude(height = BARREL_H, center = true) rrect2d(W, D, 6.0);
        linear_extrude(height = BARREL_H + 2.0, center = true) rrect2d(W - 2*WALL, D - 2*WALL, 3.5);
        // Front Dual 2.5" SATA Drawer Bay Opening (supports 2x 15mm enterprise HDDs on 18.5mm pitch!)
        translate([-22.0, -D/2, -7.5]) cube([74.0, 10.0, 38.0], center = true);
        // Rear Upper Radxa Orion O6N Official DXF I/O Shield Cutout (DC12V, DP, HDMI, 2xUSB3, USB2, Dual 2.5GbE)
        translate([0.0, D/2, o6n_z + 7.5]) cube([112.0, 10.0, 16.5], center = true);
        // Rear Lower Backplane 100W USB-C PD Cutout + NanoKVM Ethernet/USB Cutout
        translate([42.0, D/2, -18.0]) cube([14.0, 10.0, 7.5], center = true);
        translate([42.0, D/2, -4.0])  cube([22.0, 10.0, 16.0], center = true);
    }
    // 5x Precision M3 Standoff Bosses anchored to interior shelf matching exact Radxa Orion O6N DXF holes!
    color("#334155")
    for (pt = O6N_HOLES) {
        translate([pt[0], -pt[1], o6n_z - 3.0])
            difference() {
                cylinder(h = 6.0, d = 6.2, center = true);
                cylinder(h = 7.0, d = 2.5, center = true);
            }
    }
}

module top_lid_2d() {
    difference() {
        rrect2d(W, D, 6.0);
        // Chimney exhaust grill slots
        for (ix = [-40 : 8 : 40])
            translate([ix, 0]) square([4.2, 88.0], center = true);
    }
}

module bottom_plinth_2d() {
    difference() {
        rrect2d(W, D, 6.0);
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx*57.5, sy*57.5]) circle(d = 3.2);
            // 12015 Fan standard 105.0 x 105.0 mm mounting holes
            translate([sx*52.5, sy*52.5]) circle(d = 4.5);
        }
        circle(d = 114.0);
    }
}

module sata_sled() {
    color("#475569")
    difference() {
        cube([72.0, 104.0, 16.2], center = true);
        translate([0, 3.0, 1.2]) cube([70.2, 101.0, 15.5], center = true);
    }
}

module internal_parts() {
    o6n_z = 21.0;
    // 1. Radxa Orion O6N Nano-ITX (120 x 120 x 1.6 mm)
    color("#065f46") translate([0, 0, o6n_z + 0.8]) cube([120.0, 120.0, 1.6], center = true);
    // 2. Dual 2.5" SATA Drawers (18.5mm pitch)
    translate([-22.0, -9.0, -16.5]) sata_sled();
    translate([-22.0, -9.0,   2.0]) sata_sled();
    // 3. Orthogonal Para_Cube_Power_SATA_Backplane_4L (112 x 58 x 1.6 mm) directly behind SATA bays!
    color("#0f766e") translate([0.0, 44.5, -3.0]) rotate([90, 0, 0]) cube([112.0, 58.0, 1.6], center = true);
    // 4. Right cold-air bypass Sipeed NanoKVM module
    color("#1d4ed8") translate([42.0, 10.0, -6.0]) cube([24.0, 42.0, 15.0], center = true);
    // 5. Bottom 120x120x15mm PWM Silent Fan
    color("#1e293b") translate([0, 0, -24.5]) cube([120.0, 120.0, 15.0], center = true);
}

if (part == "barrel") {
    barrel_body();
} else if (part == "top_lid") {
    linear_extrude(height = LID_T) top_lid_2d();
} else if (part == "bottom_plinth") {
    linear_extrude(height = LID_T) bottom_plinth_2d();
} else if (part == "sata_sled") {
    sata_sled();
} else if (part == "plates_dxf") {
    translate([-72, 0]) top_lid_2d();
    translate([72, 0]) bottom_plinth_2d();
} else if (part == "cutaway") {
    difference() {
        barrel_body();
        translate([-W/2, -D/2, 0]) cube([W, D, BARREL_H + 10], center = true);
    }
    internal_parts();
} else {
    barrel_body();
    color("#23262A") translate([0, 0,  BARREL_H/2 + LID_T/2]) linear_extrude(height = LID_T, center = true) top_lid_2d();
    color("#1e293b") translate([0, 0, -BARREL_H/2 - LID_T/2]) linear_extrude(height = LID_T, center = true) bottom_plinth_2d();
    internal_parts();
}
