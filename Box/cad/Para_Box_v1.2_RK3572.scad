// Para Box v1.2 (RK3572) — 18 mm Ultra-Slim Finless CNC Monolith Pocket Linux Box (118 x 82 x 18 mm)
// Platform: Rockchip RK3572 (1W typ / 3.5W max, 3x PCIe2.1/SATA/USB3 combo lanes, 2x native GMAC, 4/8/16GB LPDDR4X)
W = 118.0; D = 82.0; H = 18.0; R = 3.0; $fn = 36;
module rounded_rect(w, d, h, r){ hull(){ translate([r,r,0]) cylinder(r=r,h=h); translate([w-r,r,0]) cylinder(r=r,h=h); translate([r,d-r,0]) cylinder(r=r,h=h); translate([w-r,d-r,0]) cylinder(r=r,h=h); } }
color([0.18,0.20,0.22]) difference(){
    union(){
        hull(){ translate([2.0,2.0,0]) rounded_rect(W-4.0, D-4.0, 0.01, 1.5); translate([0,0,2.5]) rounded_rect(W, D, 0.01, R); }
        translate([0,0,2.5]) rounded_rect(W, D, H - 3.7, R);
        hull(){ translate([0,0,H-1.2]) rounded_rect(W, D, 0.01, R); translate([1.2,1.2,H-0.01]) rounded_rect(W-2.4, D-2.4, 0.01, R-1.2); }
    }
    translate([2.0, 2.0, 1.2]) rounded_rect(W-4, D-4, H-3.2, 1.8);
    // Front 2.5kV Isolated Phoenix Terminal + 14P GPIO + USB-C 3.0 OTG
    translate([10, -1, 4.2]) cube([34, 5, 8.8]);
    translate([52, -1, 5.2]) cube([26, 5, 7.0]);
    translate([88, -1, 7.0]) cube([9.5, 5, 3.5]);
    // Rear Dual Native 1GbE + HDMI 2.1 + USB-A + 5V/PD USB-C
    translate([10, D-4, 3.8]) cube([100, 6, 12.0]);
    // Mark #1 CNC engraving (top-left golden margin)
    translate([14.0, D - 18.0, H - 0.25]) cube([16.5, 2.2, 0.5]);
    translate([14.0, D - 23.1, H - 0.25]) cube([10.2, 2.2, 0.5]);
}
