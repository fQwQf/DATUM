// Para Book (P15) — 348.0 x 238.0 x 16.8 mm Modular CIX P1 CD8180 35W Workstation Laptop
// Production Mechanical Architecture:
//   1. Smooth Exterior Stamped 1.40 mm 5052-H32 Anodized Sheet-Metal Service Bottom Pan (D-Cover) w/ dual 2x11 precision micro-stadium blower intake arrays,
//      4 internal-only longitudinal stiffening beads, & 6 captive Torx T5 screws (-52 CNY @ 1k, -75 g!)
//   2. 6061-T6 Unibody C-Deck w/ 320 mm Engineering Keyboard + Nav Column, 136x82 mm Glass PTP Trackpad,
//      Left 2x USB4 + Bi-Color Charge LED, Right 2x USB4 + 3.5mm TRRS Audio Jack, 2x 19x76x4.4mm Speaker Chambers w/ 45-deg lower-bevel concealed micro-slots,
//      Central Concealed Drop-Barrel Hinge Trough (X = 100..248 mm, zero collision w/ exhaust!), & Dual 360-deg Framed 13-Fin Vertical Stadium Rear Exhaust Grilles (X = 36..90 & 258..312 mm)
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

module stadium_slot_xz_rear(w_x, h_z, depth_y) {
    rotate([90, 0, 0])
    linear_extrude(height = depth_y, center = true)
    hull() {
        translate([0, -(h_z - w_x)/2]) circle(d = w_x);
        translate([0,  (h_z - w_x)/2]) circle(d = w_x);
    }
}

module stadium_slot_xy_bot(w_x, h_y, depth_z) {
    linear_extrude(height = depth_z, center = true)
    hull() {
        translate([-(w_x - h_y)/2, 0]) circle(d = h_y);
        translate([ (w_x - h_y)/2, 0]) circle(d = h_y);
    }
}

module upper_deck() {
    union() {
        difference() {
            // C-deck unibody shell (Z = 1.60 .. 12.00 mm) with clean lower perimeter acoustic bevel
            hull() {
                translate([0.95, 0.95, 1.60]) rrect(W - 1.90, D - 1.90, 0.65, R - 0.5);
                translate([0.00, 0.00, 2.65]) rrect(W, D, H_BASE - 2.65, R);
            }
            translate([2.2, 2.2, 1.4]) rrect(W - 4.4, D - 4.4, H_BASE - 3.05, 2.2);
            // 320 mm Full Engineering Keyboard + Right Navigation Column + 136x82 mm Centered Glass PTP Trackpad
            translate([14.0, 112.0, H_BASE - 1.75]) rrect(320.0, 106.0, 2.2, 1.5);
            translate([106.0, 14.0, H_BASE - 1.05]) rrect(136.0, 82.0, 1.4, 1.5);
            // Keyboard & Trackpad FPC pass-through slots
            translate([154.0, 142.0, H_BASE - 3.5]) cube([40.0, 4.5, 3.2]);
            translate([164.0, 98.0,  H_BASE - 3.5]) cube([20.0, 4.0, 3.2]);

            // Central Concealed Drop-Barrel Hinge & Wi-Fi 7 RF Trough (X = 100.0 .. 248.0 mm — 100% isolated from rear exhaust shoulders!)
            translate([100.0, D - 8.6, H_BASE - 4.0]) rrect(W - 200.0, 9.2, 4.4, 1.2);

            // Dual Symmetric 360-deg Framed 13-Fin Vertical Stadium Rear Exhaust Grilles (matching Para Cube family DNA!)
            // Left Bank: X_center = 64.0 mm (X = 35.8 .. 92.2 mm); Right Bank: X_center = W - 64.0 = 284.0 mm (X = 255.8 .. 312.2 mm)
            // Centered vertically at Z = 6.90 mm -> unbroken 2.35 mm solid top bridge (Z = 9.65..12.00 mm) & 2.55 mm solid bottom bridge!
            for (bank_cx = [64.0, W - 64.0]) {
                // Shallow 0.90 mm outer recessed stadium frame
                translate([bank_cx, D - 0.35, 6.90])
                    rotate([90, 0, 0])
                        linear_extrude(height = 1.10, center = true)
                            hull() {
                                translate([-26.2, 0]) circle(d = 5.50);
                                translate([ 26.2, 0]) circle(d = 5.50);
                            }
                // 13 Precision Vertical Stadium Exhaust Slots (2.55 x 4.90 mm, pitch = 4.15 mm)
                for (fi = [-6 : 6])
                    translate([bank_cx + fi * 4.15, D - 1.5, 6.90])
                        stadium_slot_xz_rear(2.55, 4.90, 5.2);
            }

            // LEFT SIDE (-X): Dual USB4/PD 100W (Y = 182.0 & 164.0 mm) + Bi-Color Charge Status LED Pinhole (Y = 173.0 mm)
            for (uy = [164.0, 182.0])
                translate([1.1, uy, 6.6]) stadium_slot_yz(9.24, 3.46, 4.2);
            translate([1.1, 173.0, 6.6]) rotate([0, 90, 0]) cylinder(d = 1.15, h = 4.2, center = true);

            // RIGHT SIDE (+X): Dual USB4/PD 100W (Y = 182.0 & 164.0 mm) + Chamfered 3.5mm TRRS Headset Jack (Y = 151.5 mm)
            for (uy = [164.0, 182.0])
                translate([W - 1.1, uy, 6.6]) stadium_slot_yz(9.24, 3.46, 4.2);
            translate([W - 1.1, 151.5, 6.6]) rotate([0, 90, 0]) cylinder(d = 3.70, h = 4.4, center = true);

            // Concealed 45-deg Lower-Bevel Down-Firing Stereo Speaker Micro-Slots (Y = 38..87.5 mm — vertical sidewalls stay 100% clean!)
            for (sy = [38 : 4.5 : 88]) {
                translate([1.45, sy, 2.05]) rotate([0, 42, 0]) stadium_slot_yz(2.90, 0.86, 3.4);
                translate([W - 1.45, sy, 2.05]) rotate([0, -42, 0]) stadium_slot_yz(2.90, 0.86, 3.4);
            }
            // Front thumb-open scoop + AH1806 Hall pocket
            translate([W/2 - 38.0, -0.8, 1.6]) rrect(76.0, 3.2, 2.1, 1.0);
            translate([210.0, 3.5, 8.6]) cube([6.0, 4.0, 1.8]);
        }

        // Integral Bosses, Heavy-Duty Steel Hinge Saddles, Blower Shroud Baffles, & 19x76mm Acoustic Speaker Chambers
        for (px = [16.0, W/2, W - 16.0], py = [14.0, D - 14.0])
            difference() {
                translate([px, py, 1.6]) cylinder(d = 5.8, h = H_BASE - 3.25);
                translate([px, py, 1.4]) cylinder(d = 2.0, h = H_BASE - 2.8);
            }
        for (hx = [104.0, 115.0, W - 115.0, W - 104.0])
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
    // Smooth Exterior Formed 1.40 mm 5052-H32 Sheet-Metal Service Bottom Cover w/ Precision 2-Column Micro-Stadium Blower Intakes
    difference() {
        union() {
            hull() {
                translate([2.5, 2.5, 0.0]) rrect(W - 5.0, D - 5.0, 0.30, 2.4);
                translate([0.95, 0.95, 1.30]) rrect(W - 1.90, D - 1.90, 0.30, R - 0.5);
            }
            difference() {
                translate([2.5, 2.5, 1.60]) rrect(W - 5.0, D - 5.0, 0.85, 2.0);
                translate([3.9, 3.9, 1.50]) rrect(W - 7.8, D - 7.8, 1.10, 1.5);
            }
            // 4x Internal-only longitudinal stiffening beads (Z = +1.60..+2.20 mm inside cavity; exterior Z = 0.00 mm stays silky smooth!)
            for (ry = [44.0, 92.0, 138.0, 166.0])
                translate([26.0, ry, 1.60]) rrect(W - 52.0, 4.6, 0.60, 1.2);
        }
        // Dual Symmetric 2-Column x 11-Row Precision Laser-Milled Micro-Stadium Blower Intake Arrays (X_center = 69.0 & 279.0, Y = 179..214 mm)
        for (bcx = [69.0, W - 69.0], col_dx = [-11.8, 11.8], iy = [179.0 : 3.5 : 214.0])
            translate([bcx + col_dx, iy, 0.8])
                stadium_slot_xy_bot(20.6, 1.55, 3.2);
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
        translate([213.0, 5.2, -0.15]) cylinder(d = 3.4, h = 1.5);
        // Central Concealed Clutch Hinge Barrel Pocket (aligned 1:1 with X = 100..248 mm trough!)
        translate([100.5, D - 8.2, -0.2]) cube([W - 201.0, 8.6, 2.6]);
        // Top-Left Mark #1 CNC/Laser Dual-Bar Datum (1 : 0.618)
        translate([20.0, D - 24.0, H_LID - 0.25]) cube([20.0, 2.4, 0.5]);
        translate([20.0, D - 29.8, H_LID - 0.25]) cube([12.36, 2.4, 0.5]);
    }
}

module modular_internals() {
    color("#15803d") difference() {
        translate([54.0, 132.0, 4.8]) cube([240.0, 92.0, 1.2]);
        translate([53.5, 184.0, 4.5]) cube([42.5, 40.5, 2.0]);
        translate([252.0, 184.0, 4.5]) cube([42.5, 40.5, 2.0]);
    }
    color("#0284c7") translate([139.0, 152.0, 2.8]) cube([70.0, 52.0, 1.2]);
    for (bx = [44.0, W - 94.0])
        color("#475569") translate([bx, 174.0, 2.6]) rrect(50.0, 50.0, 5.8, 2.5);
    color("#b45309") translate([88.0, 170.0, 2.0]) cube([172.0, 7.0, 1.4]);
    color("#b45309") translate([88.0, 180.0, 2.0]) cube([172.0, 7.0, 1.4]);
    color("#2563eb") translate([58.0, 142.0, 2.9]) cube([80.0, 22.0, 1.6]);
    color("#2563eb") translate([210.0, 142.0, 2.9]) cube([80.0, 22.0, 1.6]);
    color("#eab308") translate([154.0, 214.0, 3.2]) cube([20.0, 6.0, 1.6]);
    color("#0d9488") translate([2.8, 147.0, 5.0]) cube([17.0, 46.0, 1.2]);
    color("#0d9488") translate([W - 19.8, 147.0, 5.0]) cube([17.0, 46.0, 1.2]);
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
    translate([0, D - 1.8, H_BASE + 0.14]) rotate([-105, 0, 0]) translate([0, -(D - 1.8), 0])
        color("#23262A") lid_ny1_relief();
} else if (PART == "service_view") {
    color("#23262A") upper_deck();
    modular_internals();
}
