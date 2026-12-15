// Para Book (P15) — 348.0 x 238.0 x 16.8 mm Modular CIX P1 CD8180 35W Workstation Laptop
// Production Mechanical Architecture:
//   1. Stamped 1.40 mm 5052-H32 Anodized Sheet-Metal Service Bottom Pan (D-Cover) w/ dual blower micro-slot intakes,
//      4 longitudinal stiffening beads, & 6 captive Torx T5 screws (-52 CNY @ 1k, -75 g!)
//   2. 6061-T6 Unibody C-Deck w/ 320 mm Engineering Keyboard + Nav Column, 136x82 mm Glass PTP Trackpad,
//      Left 2x USB4 + Bi-Color Charge LED, Right 2x USB4 + 3.5mm TRRS Audio Jack, 2x 19x76x4.4mm Speaker Chambers,
//      AH1806 Hall Lid Sensor Pocket, Dual Rear Exhaust Fin Arrays, & Dual Heavy-Duty Steel Hinge Saddles
//   3. 4.80 mm 6061-T6 Display Lid w/ +0.35 mm Stepped Safety Pocket for 15.3" BOE NE153QDM-NY1 120Hz Panel,
//      1080p Webcam + Dual DMIC + 4.5mm Mechanical Hardware Privacy Shutter Slider, Lid Magnet, & Top-Left Mark #1
//   4. Internal T-Contoured 6L Host Board + Shared 70x52mm Para-Core-P1 Card + Dual 50x50x5.8mm 5V PWM Blowers + Dual Copper Heatpipes

PART = "assembly"; // [assembly, upper_deck, bottom_pan, lid_ny1_relief, service_view]
$fn = 120;

W = 348.0;
D = 238.0;
H_BASE = 12.0;
H_LID = 4.8;
R = 3.5;

module rrect(w, d, h, r) {
    linear_extrude(h)
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y]) circle(r = r);
}

module stadium_slot_yz(len_y, h_z, thick_x) {
    rotate([0, 90, 0])
    linear_extrude(height = thick_x, center = true)
    hull() {
        translate([0, -(len_y - h_z)/2]) circle(d = h_z);
        translate([0,  (len_y - h_z)/2]) circle(d = h_z);
    }
}

module upper_deck() {
    union() {
        difference() {
            translate([0, 0, 1.6]) rrect(W, D, H_BASE - 1.6, R);
            translate([2.2, 2.2, 1.4]) rrect(W - 4.4, D - 4.4, H_BASE - 3.05, 2.2);
            // 320 mm Full Engineering Keyboard + Right Navigation Column + 136x82 mm Centered Glass PTP Trackpad
            translate([14.0, 112.0, H_BASE - 1.75]) rrect(320.0, 106.0, 2.2, 1.5);
            translate([106.0, 14.0, H_BASE - 1.05]) rrect(136.0, 82.0, 1.4, 1.5);
            // Keyboard & Trackpad FPC pass-through slots
            translate([154.0, 142.0, H_BASE - 3.5]) cube([40.0, 4.5, 3.2]);
            translate([164.0, 98.0,  H_BASE - 3.5]) cube([20.0, 4.0, 3.2]);
            // Concealed hinge & Wi-Fi 7 RF antenna trough + Multi-fin CNC rear exhaust vents
            translate([28.0, D - 9.5, H_BASE - 4.0]) rrect(W - 56.0, 10.0, 4.4, 1.2);
            for (bx = [44.0, W - 92.0], fx = [0 : 4.2 : 44.0])
                translate([bx + fx, D - 3.8, 3.4]) cube([2.6, 4.8, 5.2]);

            // LEFT SIDE (-X): Dual USB4/PD 100W (Y = 182.0 & 164.0 mm) + Bi-Color Charge Status LED Pinhole (Y = 173.0 mm)
            for (uy = [164.0, 182.0])
                translate([1.1, uy, 6.2]) stadium_slot_yz(9.24, 3.46, 4.2);
            translate([1.1, 173.0, 6.2]) rotate([0, 90, 0]) cylinder(d = 1.15, h = 4.2, center = true);

            // RIGHT SIDE (+X): Dual USB4/PD 100W (Y = 182.0 & 164.0 mm) + Chamfered 3.5mm TRRS Headset Jack (Y = 151.5 mm)
            for (uy = [164.0, 182.0])
                translate([W - 1.1, uy, 6.2]) stadium_slot_yz(9.24, 3.46, 4.2);
            translate([W - 1.1, 151.5, 6.2]) rotate([0, 90, 0]) cylinder(d = 3.70, h = 4.4, center = true);

            // Side-angled stereo speaker micro-grilles (Y = 36..90 mm) + Front thumb-open scoop + AH1806 Hall pocket
            for (sy = [36 : 5 : 90]) {
                translate([1.1, sy, 3.2]) cube([3.6, 2.5, 1.2], center = true);
                translate([W - 1.1, sy, 3.2]) cube([3.6, 2.5, 1.2], center = true);
            }
            translate([W/2 - 38.0, -0.8, 1.4]) rrect(76.0, 3.4, 2.0, 1.0);
            translate([210.0, 3.5, 8.6]) cube([6.0, 4.0, 1.8]);
        }

        // Integral Bosses, Heavy-Duty Steel Hinge Saddles, Blower Shroud Baffles, & 19x76mm Acoustic Speaker Chambers
        for (px = [16.0, W/2, W - 16.0], py = [14.0, D - 14.0])
            difference() {
                translate([px, py, 1.6]) cylinder(d = 5.8, h = H_BASE - 3.25);
                translate([px, py, 1.4]) cylinder(d = 2.0, h = H_BASE - 2.8);
            }
        for (hx = [34.0, 45.0, W - 45.0, W - 34.0])
            difference() {
                translate([hx, D - 15.5, 2.2]) cylinder(d = 6.0, h = H_BASE - 3.85);
                translate([hx, D - 15.5, 2.0]) cylinder(d = 2.5, h = H_BASE - 3.4);
            }
        for (pt = [[10.0, 148.0], [10.0, 190.0], [W - 10.0, 146.0], [W - 10.0, 190.0],
                   [102.0, 218.0], [246.0, 218.0], [60.0, 178.0], [288.0, 178.0],
                   [143.0, 156.0], [205.0, 156.0], [143.0, 200.0], [205.0, 200.0]])
            difference() {
                translate([pt[0], pt[1], 5.6]) cylinder(d = 4.6, h = H_BASE - 7.25);
                translate([pt[0], pt[1], 5.4]) cylinder(d = 2.0, h = H_BASE - 6.8);
            }
        for (sx = [3.8, W - 23.8])
            difference() {
                translate([sx, 26.0, 2.8]) cube([20.0, 76.0, 7.55]);
                translate([sx + 1.2, 27.2, 2.6]) cube([17.6, 73.6, 7.8]);
            }
    }
}

module bottom_pan() {
    // Cut 5: Stamped/Formed 1.40 mm 5052-H32 Sheet-Metal Service Bottom Cover w/ Dual Blower Intakes & Stiffening Beads
    difference() {
        union() {
            hull() {
                translate([2.8, 2.8, 0.0]) rrect(W - 5.6, D - 5.6, 0.30, 2.2);
                translate([0.0, 0.0, 1.30]) rrect(W, D, 0.30, R);
            }
            difference() {
                translate([2.5, 2.5, 1.60]) rrect(W - 5.0, D - 5.0, 0.85, 2.0);
                translate([3.9, 3.9, 1.50]) rrect(W - 7.8, D - 7.8, 1.10, 1.5);
            }
            for (ry = [44.0, 92.0, 138.0, 166.0])
                translate([26.0, ry, 1.60]) rrect(W - 52.0, 4.6, 0.60, 1.2);
        }
        // Dual 50x50mm Blower Laser-Perforated Intake Micro-Slot Arrays
        for (bx = [44.0, W - 90.0], iy = [176 : 5.5 : 218])
            translate([bx, iy, -0.3]) rrect(46.0, 2.6, 2.8, 0.8);
        // 6x Countersunk Captive Torx T5 Fastener Wells
        for (px = [16.0, W/2, W - 16.0], py = [14.0, D - 14.0]) {
            translate([px, py, -0.2]) cylinder(d = 2.3, h = 3.2);
            translate([px, py, -0.05]) cylinder(d1 = 4.6, d2 = 2.3, h = 0.85);
        }
        // 4x Silicone Anti-Slip Foot Pockets
        for (fx = [28.0, W - 28.0], fy = [24.0, D - 24.0])
            translate([fx, fy, -0.05]) cylinder(d = 14.5, h = 0.40);
    }
}

module lid_ny1_relief() {
    // 4.80 mm A-cover w/ +0.35 mm stepped inner relief pocket for BOE NE153QDM-NY1 15.3" 120Hz panel + Privacy Shutter!
    difference() {
        rrect(W, D, H_LID, R);
        translate([5.0, 12.0, -0.2]) rrect(W - 10.0, D - 20.0, 2.80, 1.4);
        translate([9.0, 16.0, 2.55]) rrect(W - 18.0, D - 28.0, 0.40, 1.0); // +0.35 mm NY1 120Hz tolerance relief!
        translate([136.0, D - 9.0, -0.2]) cube([42.0, 9.5, 2.4]);
        // Top Camera Bar: 1080p CMOS Lens + Dual DMIC + 4.5mm Mechanical Hardware Privacy Shutter Slider Track
        translate([W/2, 5.8, -0.2]) cylinder(d = 2.6, h = 2.0);
        translate([W/2 - 13.0, 5.8, -0.2]) cylinder(d = 0.95, h = 1.8);
        translate([W/2 + 13.0, 5.8, -0.2]) cylinder(d = 0.95, h = 1.8);
        translate([W/2 - 6.0, 4.1, -0.15]) rrect(12.0, 3.4, 1.10, 0.8);
        // Lid-Close NdFeB Magnet Pocket aligned to palmrest AH1806 Hall sensor
        translate([213.0, 5.2, -0.15]) cylinder(d = 3.4, h = 1.5);
        // Dual Hinge Barrel Attachment Pockets
        for (hx = [28.0, W - 52.0])
            translate([hx, D - 9.0, -0.2]) cube([24.0, 9.5, 2.8]);
        // Top-Left Mark #1 CNC/Laser Dual-Bar Datum (1 : 0.618)
        translate([20.0, D - 24.0, H_LID - 0.25]) cube([20.0, 2.4, 0.5]);
        translate([20.0, D - 29.8, H_LID - 0.25]) cube([12.36, 2.4, 0.5]);
    }
}

module modular_internals() {
    // 1. T-Contoured 6L Workstation Host Board (240 x 92 x 1.2 mm)
    color("#15803d") difference() {
        translate([54.0, 132.0, 4.8]) cube([240.0, 92.0, 1.2]);
        translate([53.5, 184.0, 4.5]) cube([42.5, 40.5, 2.0]);
        translate([252.0, 184.0, 4.5]) cube([42.5, 40.5, 2.0]);
    }
    // 2. Shared Para-Core-P1 (70 x 52 x 1.2 mm CD8180 + LPDDR5 Compute Card — 100% common w/ Para Cube!)
    color("#0284c7") translate([139.0, 152.0, 2.8]) cube([70.0, 52.0, 1.2]);
    // 3. Dual Symmetric 50x50x5.8mm 5V PWM Blowers + Dual Copper Heatpipes + Fin Packs
    for (bx = [44.0, W - 94.0])
        color("#475569") translate([bx, 174.0, 2.6]) rrect(50.0, 50.0, 5.8, 2.5);
    color("#b45309") translate([88.0, 170.0, 2.0]) cube([172.0, 7.0, 1.4]);
    color("#b45309") translate([88.0, 180.0, 2.0]) cube([172.0, 7.0, 1.4]);
    // 4. Dual Tool-Free M.2 2280 Gen4 NVMe SSDs + Bottom-Reach 120Hz eDP Header + M.2 2230 Wi-Fi 7
    color("#2563eb") translate([58.0, 142.0, 2.9]) cube([80.0, 22.0, 1.6]);
    color("#2563eb") translate([210.0, 142.0, 2.9]) cube([80.0, 22.0, 1.6]);
    color("#eab308") translate([154.0, 214.0, 3.2]) cube([20.0, 6.0, 1.6]);
    // 5. Universal L/R Quick-Swap 46 x 17 x 1.2 mm 2L Dual-USB4 + 3.5mm Audio + Charge LED Service Cards!
    color("#0d9488") translate([2.8, 147.0, 5.0]) cube([17.0, 46.0, 1.2]);
    color("#0d9488") translate([W - 19.8, 147.0, 5.0]) cube([17.0, 46.0, 1.2]);
    // 6. Dual 19x76x4.4mm Acoustic Speaker Chambers + Zero-Glue 88.92 / 94 Wh Screw-Tab Battery (295 x 108 x 6.6 mm)
    for (sx = [4.8, W - 22.8]) color("#1e293b") translate([sx, 27.0, 3.0]) rrect(18.0, 74.0, 4.4, 1.5);
    color("#334155") translate([26.5, 14.0, 2.2]) rrect(295.0, 108.0, 6.6, 2.4);
    for (ex = [20.5, 321.5], ey = [32.0, 102.0])
        color("#eab308") translate([ex, ey, 3.0]) cube([6.0, 9.0, 1.6]);
}

if (PART == "upper_deck") upper_deck();
else if (PART == "bottom_pan") bottom_pan();
else if (PART == "lid_ny1_relief") lid_ny1_relief();
else if (PART == "assembly") {
    color("#23262A") upper_deck();
    color("#272B30") bottom_pan();
    translate([0, D - 2.0, H_BASE + 0.8]) rotate([-105, 0, 0]) translate([0, -(D - 2.0), 0])
        color("#23262A") lid_ny1_relief();
} else if (PART == "service_view") {
    color("#23262A") upper_deck();
    modular_internals();
}
