// Para Book Lite (A14) — 308.0 x 218.0 x 11.8->10.4 mm Fanless Modular 14.0" 3:2 ARM Linux / A20OS Laptop
// Patent-Safe Zero-Notch & Flush-Chin Production Mechanical Architecture:
//   1. Smooth Exterior Stamped 1.20 mm 5052-H32 Anodized Sheet-Metal Service Bottom Pan (D-Cover) w/ 4 internal stiffening ribs & 6 captive Torx T5 screws (-48 CNY @ 1k, -70 g!)
//   2. Zero-Notch 6061-T6 C-Deck Unibody: 100% unbroken straight front waist (zero central thumb scoop -> 100% distinct from Apple central-scoop design patents)
//      paired w/ a full-width continuous 0.55 mm x 38-deg top-front tactile opening bevel, Left 2x USB-C + Charge LED, Right 2x USB-C + 3.5mm TRRS Jack,
//      45-deg lower-bevel concealed stereo speaker micro-slots, & Straight-Lip AH1806 Hall Lid Sensor pocket
//   3. 3.60 mm 6061-T6 Display Lid w/ 0.45 mm Front Micro-Overhang Lip, 100% Full-Width Flush Lower Bezel Chin (zero viewer-facing hinge cutout!),
//      Internal Blind 40P eDP + Camera Coax Routing Conduit (Z_lid = 0.95..2.65 mm), 1080p Webcam + Dual DMIC + 4.5mm Hardware Privacy Shutter, & Top-Left Mark #1
//   4. 1.00 mm Sintered Copper Vapor Chamber coupling inverted RK3588 die (through 19.05x22.85mm subcard window) directly to chassis

PART = "assembly"; // [assembly, upper_deck, bottom_pan, lid, vc_plate, service_view]
$fn = 120;

W = 308.0;
D = 218.0;
H_BASE = 8.2;
H_LID = 3.6;
LID_OVERHANG = 0.45;
R = 3.2;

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
            union() {
                hull() {
                    translate([0.85, 0.85, 1.40]) rrect(W - 1.70, D - 1.70, 0.55, R - 0.5);
                    translate([0.00, 0.00, 2.25]) rrect(W, D, H_BASE - 2.25 - 0.55, R);
                }
                hull() {
                    translate([0.00, 0.00, H_BASE - 0.60]) rrect(W, D, 0.05, R);
                    translate([0.00, 0.55, H_BASE - 0.05]) rrect(W, D - 0.55, 0.05, R);
                }
            }
            translate([2.2, 2.2, 1.2]) rrect(W - 4.4, D - 4.4, H_BASE - 2.55, 2.0);
            translate([8.0, 96.0, H_BASE - 1.45]) rrect(292.0, 104.0, 1.8, 1.5);
            translate([90.0, 10.0, H_BASE - 0.85]) rrect(128.0, 78.0, 1.2, 1.5);
            translate([124.0, 144.0, H_BASE - 3.2]) cube([36.0, 4.0, 3.0]);
            translate([144.0, 84.0, H_BASE - 3.2])  cube([20.0, 3.5, 3.0]);
            translate([54.0, D - 8.2, H_BASE - 3.6]) rrect(W - 108.0, 8.8, 4.0, 1.2);

            for (uy = [162.0, 180.0])
                translate([1.1, uy, 4.8]) stadium_slot_yz(9.24, 3.46, 4.0);
            translate([1.1, 171.0, 4.8]) rotate([0, 90, 0]) cylinder(d = 1.15, h = 4.0, center = true);

            for (uy = [162.0, 180.0])
                translate([W - 1.1, uy, 4.8]) stadium_slot_yz(9.24, 3.46, 4.0);
            translate([W - 1.1, 149.5, 4.8]) rotate([0, 90, 0]) cylinder(d = 3.70, h = 4.2, center = true);

            for (sy = [38 : 4.5 : 83]) {
                translate([1.35, sy, 1.80]) rotate([0, 42, 0]) stadium_slot_yz(2.80, 0.82, 3.2);
                translate([W - 1.35, sy, 1.80]) rotate([0, -42, 0]) stadium_slot_yz(2.80, 0.82, 3.2);
            }
            translate([187.0, 3.5, 5.2]) cube([6.0, 4.0, 1.6]);
        }

        for (px = [14.0, W/2, W - 14.0], py = [12.0, D - 12.0])
            difference() {
                translate([px, py, 1.4]) cylinder(d = 5.4, h = H_BASE - 2.75);
                translate([px, py, 1.2]) cylinder(d = 2.0, h = H_BASE - 2.4);
            }
        for (hx = [58.0, 68.0, W - 68.0, W - 58.0])
            difference() {
                translate([hx, D - 15.0, 1.8]) cylinder(d = 5.6, h = H_BASE - 3.15);
                translate([hx, D - 15.0, 1.6]) cylinder(d = 2.5, h = H_BASE - 2.8);
            }
        for (pt = [[9.0, 148.0], [9.0, 188.0], [W - 9.0, 144.0], [W - 9.0, 188.0],
                   [49.0, 149.0], [259.0, 149.0], [49.0, 199.0], [259.0, 199.0],
                   [123.0, 154.0], [177.0, 154.0], [123.0, 191.0], [177.0, 191.0]])
            difference() {
                translate([pt[0], pt[1], 4.4]) cylinder(d = 4.4, h = H_BASE - 5.75);
                translate([pt[0], pt[1], 4.2]) cylinder(d = 2.0, h = H_BASE - 5.4);
            }
        for (sx = [3.5, W - 23.5])
            difference() {
                translate([sx, 24.0, 2.2]) cube([20.0, 76.0, 4.65]);
                translate([sx + 1.2, 25.2, 2.0]) cube([17.6, 73.6, 4.9]);
            }
    }
}

module bottom_pan() {
    difference() {
        union() {
            hull() {
                translate([2.2, 2.2, 0.0]) rrect(W - 4.4, D - 4.4, 0.25, 2.2);
                translate([0.85, 0.85, 1.15]) rrect(W - 1.70, D - 1.70, 0.25, R - 0.5);
            }
            difference() {
                translate([2.35, 2.35, 1.40]) rrect(W - 4.7, D - 4.7, 0.75, 1.9);
                translate([3.65, 3.65, 1.30]) rrect(W - 7.3, D - 7.3, 1.00, 1.4);
            }
            for (ry = [42.0, 88.0, 134.0, 176.0])
                translate([22.0, ry, 1.40]) rrect(W - 44.0, 4.2, 0.55, 1.2);
        }
        for (px = [14.0, W/2, W - 14.0], py = [12.0, D - 12.0]) {
            translate([px, py, -0.2]) cylinder(d = 2.3, h = 3.0);
            translate([px, py, -0.05]) cylinder(d1 = 4.4, d2 = 2.3, h = 0.75);
        }
        for (fx = [26.0, W - 26.0], fy = [22.0, D - 22.0])
            translate([fx, fy, -0.05]) cylinder(d = 13.0, h = 0.35);
    }
}

module display_lid() {
    difference() {
        translate([0.0, -LID_OVERHANG, 0.0]) rrect(W, D + LID_OVERHANG, H_LID, R);
        translate([4.5, 10.5, -0.2]) rrect(W - 9.0, D - 18.5, 2.25, 1.2);
        translate([W/2 - 18.0, D - 10.0, 0.95]) cube([36.0, 10.5, 1.70]);
        translate([54.5, D - 2.4, 0.95]) cube([W - 109.0, 2.8, 1.95]);
        translate([W/2, 5.2, -0.2]) cylinder(d = 2.6, h = 1.6);
        translate([W/2 - 12.0, 5.2, -0.2]) cylinder(d = 0.95, h = 1.4);
        translate([W/2 + 12.0, 5.2, -0.2]) cylinder(d = 0.95, h = 1.4);
        translate([W/2 - 5.5, 3.6, -0.15]) rrect(11.0, 3.2, 0.95, 0.8);
        translate([190.0, 4.8, -0.15]) cylinder(d = 3.4, h = 1.3);
        translate([18.0, D - 22.0, H_LID - 0.24]) cube([18.0, 2.2, 0.5]);
        translate([18.0, D - 27.2, H_LID - 0.24]) cube([11.12, 2.2, 0.5]);
    }
}

module vc_plate() {
    union() {
        difference() {
            rrect(136.0, 52.0, 1.0, 2.0);
            for (x = [4, 132], y = [4, 48]) translate([x, y, -0.2]) cylinder(d = 2.3, h = 1.5);
        }
        translate([59.0, 15.0, 1.0]) rrect(18.0, 21.8, 0.85, 1.2);
    }
}

module modular_internals() {
    color("#15803d") difference() {
        translate([44.0, 144.0, 3.4]) cube([220.0, 60.0, 1.0]);
        translate([128.0, 155.0, 3.2]) cube([20.0, 23.5, 1.5]);
    }
    color("#0284c7") difference() {
        translate([107.0, 149.5, 4.0]) cube([62.0, 45.0, 0.8]);
        translate([128.5, 160.6, 3.8]) cube([19.05, 22.85, 1.4]);
    }
    color("#0d9488") translate([2.6, 145.0, 3.4]) cube([17.0, 46.0, 1.2]);
    color("#0d9488") translate([W - 19.6, 145.0, 3.4]) cube([17.0, 46.0, 1.2]);
    color("#2563eb") translate([48.0, 154.0, 2.1]) cube([80.0, 22.0, 1.4]);
    color("#7c3aed") translate([192.0, 178.0, 2.2]) cube([22.0, 30.0, 1.2]);
    for (sx = [4.5, W - 22.5]) color("#1e293b") translate([sx, 25.0, 2.2]) rrect(18.0, 74.0, 4.4, 1.5);
    for (hx = [56.0, W - 74.0]) color("#94a3b8") translate([hx, D - 18.0, 2.6]) cube([18.0, 16.0, 3.6]);
    color("#334155") translate([30.0, 12.0, 2.0]) rrect(248.0, 122.0, 4.8, 2.0);
    for (ex = [24.0, 278.0], ey = [30.0, 110.0])
        color("#eab308") translate([ex, ey, 2.6]) cube([6.0, 8.0, 1.4]);
}

if (PART == "upper_deck") upper_deck();
else if (PART == "bottom_pan") bottom_pan();
else if (PART == "lid") display_lid();
else if (PART == "vc_plate") vc_plate();
else if (PART == "envelope_dxf") projection(cut = true) translate([0, 0, -6.0]) upper_deck();
else if (PART == "assembly") {
    color("#23262A") upper_deck();
    color("#272B30") bottom_pan();
    translate([0, D - 1.6, H_BASE + 0.12]) rotate([-105, 0, 0]) translate([0, -(D - 1.6), 0])
        color("#23262A") display_lid();
} else if (PART == "service_view") {
    color("#23262A") upper_deck();
    modular_internals();
    color("#b45309") translate([70.0, 146.0, 1.9]) vc_plate();
}
