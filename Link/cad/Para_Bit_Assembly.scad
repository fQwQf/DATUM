// Para Bit (公粒) — Reversible Full-Featured 20Gbps / DP 1.4 / 100W 5A E-Marked Rigid USB-C Male-to-Male Bridge
// Universal Desktop Datum Alignment:
//   - Collar Envelope: 12.40 x 5.24 x 5.00 mm (6061-T6 same-bath #23262A anodized aluminum, 180-deg reversible!)
//   - When mated at Universal Z_port = 4.18 mm above tabletop, collar top sits at 4.18 + 2.62 = 6.80 mm (100.0% flush with Para Card!)
//     in BOTH reversible orientations while leaving a 1.56 mm anti-rocking desk clearance undercut underneath.
//   - Houses: Para_Bit_Coupler_4L (14.40 x 10.00 x 0.80 mm 4L ENIG + HUSB332A E-Marker) + Dual 6.65 mm Stainless 24P Male Shells.
//   - Signature Top-Left Left-Aligned IDE-File Mark #1 Para Logo (4.20 mm / 2.60 mm, 1 : 0.618) laser-abraded on both top & bottom faces.

$fn = 120;
part = "assembly"; // "assembly", "collar", "plug_shell", "collar_dxf"

CW = 12.40;
CH = 5.24;
CL = 5.00;
PLUG_W = 8.26;
PLUG_H = 2.42;
PLUG_L = 6.65;

module rrect2d(w, h, r) { offset(r = r) offset(delta = -r) square([w, h], center = true); }
module stadium2d(w, h) { dx = (w - h) / 2.0; hull() { translate([-dx, 0]) circle(d = h); translate([dx, 0]) circle(d = h); } }

module bit_collar_3d() {
    difference() {
        hull() {
            linear_extrude(height = CL - 0.50, center = true) rrect2d(CW, CH, 1.45);
            linear_extrude(height = CL, center = true) rrect2d(CW - 0.50, CH - 0.50, 1.25);
        }
        // Internal 10.16 x 3.20 mm electronics cavity + through USB-C plug shell bores
        cube([10.16, 3.20, CL - 1.10], center = true);
        linear_extrude(height = CL + 1.0, center = true) stadium2d(PLUG_W + 0.10, PLUG_H + 0.10);
        // Reversible Top-Left Left-Aligned IDE-File Mark #1 Para Logo on both +Y and -Y faces (1 : 0.618)
        for (sy = [-1, 1]) {
            translate([-2.30, sy * (CH/2 - 0.08), -1.15]) cube([4.20, 0.22, 0.62], center = true);
            translate([-3.10, sy * (CH/2 - 0.08),  0.05]) cube([2.60, 0.22, 0.62], center = true);
        }
    }
}

module bit_plug_shells_3d() {
    for (sz = [-1, 1])
        translate([0, 0, sz * (CL/2 + PLUG_L/2 - 0.25)])
            difference() {
                linear_extrude(height = PLUG_L + 0.50, center = true) stadium2d(PLUG_W, PLUG_H);
                linear_extrude(height = PLUG_L + 1.20, center = true) stadium2d(PLUG_W - 0.56, PLUG_H - 0.56);
            }
}

if (part == "collar") bit_collar_3d();
else if (part == "plug_shell") bit_plug_shells_3d();
else if (part == "collar_dxf") {
    difference() {
        rrect2d(CW, CH, 1.45);
        stadium2d(PLUG_W + 0.10, PLUG_H + 0.10);
    }
} else {
    color("#23262A") bit_collar_3d();
    color("#cfd6e0") bit_plug_shells_3d();
}
