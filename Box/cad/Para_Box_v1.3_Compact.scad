// Para Box v1.3 Compact — 105.0 x 76.0 x 15.5 mm (123.7 mL, -29% Volume vs v1.2)
// Unibody 6063-T5 Extruded Aluminum Sleeve + 2.5mm 6061-T6 CNC Front/Rear End-Caps (#23262A Obsidian Slate)
// Drawer-style slide-in 98.0 x 68.0 x 1.20 mm 6-Layer Unified Host PCB + Plug-in 2.5kV Field Cartridge

PART = "assembly"; // [assembly, sleeve, front_cap, rear_cap, cutaway]
$fn = 64;

W = 105.0;
D = 76.0;
H = 15.5;
R = 2.6;
WALL = 1.8;
CAP_T = 2.5;
SLEEVE_L = D - 2 * CAP_T; // 71.0 mm extruded cut length

PCB_W = 98.0;
PCB_D = 68.0;
PCB_T = 1.20;
PCB_Z = 6.20; // Bottom of 6L Host PCB; leaves Z=1.80..6.20 (4.40 mm) lower battery bay, Z=7.40..13.70 (6.30 mm) upper SOM bay

module rounded_box_xy(w, h, len, r) {
    // Extruded along Y from 0 to len, profile in X (0..w) and Z (0..h)
    translate([0, len, 0])
    rotate([90, 0, 0])
    linear_extrude(len)
    hull() {
        for (x = [r, w - r], z = [r, h - r])
            translate([x, z]) circle(r = r);
    }
}

module sleeve_2d_profile() {
    difference() {
        // Outer 105.0 x 15.5 mm contour
        hull() {
            for (x = [R, W - R], z = [R, H - R])
                translate([x, z]) circle(r = R);
        }
        // Main inner cavity (101.4 x 11.9 mm)
        hull() {
            for (x = [WALL + 1.0, W - WALL - 1.0], z = [WALL + 1.0, H - WALL - 1.0])
                translate([x, z]) circle(r = 1.0);
        }
    }
    // Integral extruded PCB slide rails & M2 screw bosses on left & right sidewalls!
    for (side = [0, 1]) {
        sx = side == 0 ? WALL : W - WALL;
        dir = side == 0 ? 1 : -1;
        // Lower rail shelf supporting PCB at Z = 6.20 mm (extends 2.2 mm inward -> X=1.8..4.0 and 101.0..103.2)
        translate([side == 0 ? WALL - 0.1 : W - WALL - 2.2, PCB_Z - 1.15])
            square([2.3, 1.15]);
        // Upper rail lip retaining PCB top at Z = 7.45 mm
        translate([side == 0 ? WALL - 0.1 : W - WALL - 1.8, PCB_Z + PCB_T + 0.05])
            square([1.9, 1.05]);
        // Corner M2 self-aligning screw C-channels (at Z = 3.6 and Z = 11.9)
        for (bz = [3.6, H - 3.6]) {
            difference() {
                translate([sx + dir * 1.4, bz]) circle(d = 3.8);
                translate([sx + dir * 1.4, bz]) circle(d = 1.65); // M2 tap pilot
            }
        }
    }
}

module sleeve() {
    difference() {
        translate([0, CAP_T + SLEEVE_L, 0])
        rotate([90, 0, 0])
        linear_extrude(SLEEVE_L)
            sleeve_2d_profile();

        // Mark #1 CNC / Laser datum dual-groove on top-left surface
        translate([12.0, D - 16.0, H - 0.25]) cube([15.0, 2.0, 0.5]);
        translate([12.0, D - 20.5, H - 0.25]) cube([9.2, 2.0, 0.5]);

        // Rear-right bottom RF window aperture for Wi-Fi 6E/7 FPC antenna (POM insert slot)
        translate([74.0, D - CAP_T - 14.0, -0.1]) cube([22.0, 10.0, WALL + 0.3]);
    }
}

module endcap_blank(is_rear = false) {
    y0 = is_rear ? D - CAP_T : 0;
    lip_y = is_rear ? D - CAP_T - 1.4 : CAP_T;
    union() {
        translate([0, y0, 0]) rounded_box_xy(W, H, CAP_T, R);
        // Inner 1.4mm locating step lip (0.15mm clearance to inner cavity, cleared around rails)
        difference() {
            translate([WALL + 2.4, lip_y, WALL + 0.2])
                cube([W - 2 * (WALL + 2.4), 1.4, H - 2 * (WALL + 0.2)]);
            translate([WALL + 5.0, lip_y - 0.1, WALL + 1.4])
                cube([W - 2 * (WALL + 5.0), 1.6, H - 2 * (WALL + 1.4)]);
        }
    }
}

module endcap_screw_holes(y_start) {
    for (side = [0, 1], bz = [3.6, H - 3.6]) {
        sx = side == 0 ? WALL + 1.4 : W - WALL - 1.4;
        translate([sx, y_start - 0.1, bz])
        rotate([-90, 0, 0]) {
            cylinder(d = 2.25, h = CAP_T + 2.0);
            cylinder(d1 = 4.1, d2 = 2.25, h = 1.15); // M2 countersink
        }
    }
}

module front_cap() {
    difference() {
        endcap_blank(false);
        endcap_screw_holes(0);
        // 1. Plug-in Field Cartridge Aperture: 7-Pos 2.5mm Degson Pluggable Terminal (X=11..32, Z=6.8..12.2)
        translate([11.0, -0.5, 6.8]) cube([21.5, CAP_T + 2.5, 5.4]);
        // 2. 14-Pin Protected GPIO Shrouded Aperture (X=37..61, Z=6.8..12.0)
        translate([37.0, -0.5, 6.8]) cube([24.0, CAP_T + 2.5, 5.2]);
        // 3. Front USB-C 3.0 OTG Rescue Port (X=76..85.5, Z=7.4..10.9)
        translate([76.0, -0.5, 7.4]) cube([9.5, CAP_T + 2.5, 3.5]);
        // 4. Recessed Power Button & Status LED Pinhole (X=91.5, Z=9.1)
        translate([91.5, -0.5, 9.1]) rotate([-90, 0, 0]) cylinder(d = 2.6, h = CAP_T + 2.5);
        translate([96.0, -0.5, 9.1]) rotate([-90, 0, 0]) cylinder(d = 1.4, h = CAP_T + 2.5);
    }
}

module rear_cap() {
    difference() {
        endcap_blank(true);
        // Mirror countersink to rear outer face (Y = D)
        for (side = [0, 1], bz = [3.6, H - 3.6]) {
            sx = side == 0 ? WALL + 1.4 : W - WALL - 1.4;
            translate([sx, D - CAP_T - 1.6, bz])
            rotate([-90, 0, 0]) cylinder(d = 2.25, h = CAP_T + 2.0);
            translate([sx, D + 0.05, bz])
            rotate([90, 0, 0]) cylinder(d1 = 4.1, d2 = 2.25, h = 1.15);
        }
        // 1. Dual Mid-Mount Gigabit RJ45 (HanRun HR911130A-MM: straddles Z=6.2 PCB -> Z=3.3..13.1, X=11..27.5 & 30.5..47.0)
        translate([11.0, D - CAP_T - 2.0, 3.3]) cube([16.5, CAP_T + 2.5, 9.8]);
        translate([30.5, D - CAP_T - 2.0, 3.3]) cube([16.5, CAP_T + 2.5, 9.8]);
        // 2. HDMI 2.1 Type-A (X=51.5..67.0, Z=7.4..13.5)
        translate([51.5, D - CAP_T - 2.0, 7.4]) cube([15.5, CAP_T + 2.5, 6.1]);
        // 3. USB 3.0 Type-A Mid-Mount (X=70.5..85.2, Z=5.6..12.8)
        translate([70.5, D - CAP_T - 2.0, 5.6]) cube([14.7, CAP_T + 2.5, 7.2]);
        // 4. Rear 5-20V PD USB-C Power Input (X=88.5..98.0, Z=7.4..10.9)
        translate([88.5, D - CAP_T - 2.0, 7.4]) cube([9.5, CAP_T + 2.5, 3.5]);
    }
}

module internal_electronics() {
    // 1. 98.0 x 68.0 x 1.20 mm 6-Layer Unified Host PCB (slides in extruded side rails at X=3.5..101.5, Y=4.0..72.0, Z=6.20..7.40)
    color("#15803d")
    difference() {
        translate([3.5, 4.0, PCB_Z]) cube([PCB_W, PCB_D, PCB_T]);
        // Mid-mount cutouts for Dual Short-Body RJ45 at rear-left
        translate([11.3, 54.0, PCB_Z - 0.2]) cube([16.0, 18.5, PCB_T + 0.4]);
        translate([30.8, 54.0, PCB_Z - 0.2]) cube([16.0, 18.5, PCB_T + 0.4]);
    }
    // 2. 15.02 Wh 435495 Narrow Li-Po Battery Pack in isolated bottom chamber (95.5 x 54.1 x 4.20 mm at Z=1.85..6.05)
    color("#eab308") translate([4.75, 4.5, 1.85]) cube([95.5, 54.1, 4.15]);
    // 3. RK3572 Q38 Core SOM (38 x 38 mm at X=58..96, Y=17..55, Z=7.40..12.30 + 1.4mm thermal pad to Z=13.70 roof!)
    color("#1e293b") translate([58.0, 17.0, PCB_Z + PCB_T + 1.5]) cube([38.0, 38.0, 3.4]);
    color("#38bdf8", 0.7) translate([59.0, 18.0, PCB_Z + PCB_T + 4.9]) cube([36.0, 36.0, 1.4]); // 6W/mK pad touching 13.7mm roof
    // 4. M.2 2242 NVMe SSD (22 x 42 mm at X=8.0..30.0, Y=12.0..54.0, Z=7.8..10.2)
    color("#2563eb") translate([8.0, 12.0, PCB_Z + PCB_T + 0.5]) cube([22.0, 42.0, 2.2]);
    // 5. M.2 2230 Wi-Fi 6E/7 Card (22 x 30 mm at X=33.0..55.0, Y=22.0..52.0, Z=7.8..10.1)
    color("#7c3aed") translate([33.0, 22.0, PCB_Z + PCB_T + 0.5]) cube([22.0, 30.0, 2.2]);
    // 6. Plug-in 2.5kV Isolated Field Cartridge (62.0 x 18.0 x 1.2 mm at front X=7.0..69.0, Y=2.8..20.8, Z=8.2..9.4)
    color("#0d9488") translate([7.0, 2.8, PCB_Z + PCB_T + 0.8]) cube([62.0, 18.0, 1.2]);
    color("#334155") translate([11.5, 2.6, 7.0]) cube([20.5, 9.0, 4.8]); // Degson 7P terminal
    // 7. Rear Mid-Mount Dual RJ45 + HDMI + USB3-A + USB-C bodies
    color("#64748b") translate([11.5, 55.0, 3.5]) cube([15.6, 18.5, 9.4]);
    color("#64748b") translate([31.0, 55.0, 3.5]) cube([15.6, 18.5, 9.4]);
    color("#94a3b8") translate([52.0, 61.0, 7.4]) cube([14.5, 12.5, 5.8]);
    color("#94a3b8") translate([71.0, 58.0, 5.8]) cube([14.0, 15.5, 6.8]);
    color("#d97706") translate([89.0, 65.5, 7.4]) cube([8.9, 8.0, 3.2]);
}

if (PART == "sleeve") {
    sleeve();
} else if (PART == "front_cap") {
    front_cap();
} else if (PART == "rear_cap") {
    rear_cap();
} else if (PART == "assembly") {
    color("#2b3036") sleeve();
    color("#383e45") front_cap();
    color("#383e45") rear_cap();
    internal_electronics();
} else if (PART == "cutaway") {
    // Open top-half of sleeve and slide Front Cap + Board Assembly forward 16mm to showcase drawer serviceability!
    color("#2b3036") difference() {
        sleeve();
        translate([-1, -1, 8.8]) cube([W + 2, D - 14, H]);
    }
    color("#383e45") rear_cap();
    translate([0, -14, 0]) {
        color("#383e45") front_cap();
        internal_electronics();
    }
}
