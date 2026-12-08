// Para Cube v1.1 (Scheme A) — Tool-less 4-Bay All-Flash + Dual 2.5" SATA Hybrid NAS (156 x 156 x 68 mm)
W = 156.0; D = 156.0; H = 68.0; R = 4.0; $fn = 36;
module rounded_rect(w, d, h, r){ hull(){ translate([r,r,0]) cylinder(r=r,h=h); translate([w-r,r,0]) cylinder(r=r,h=h); translate([r,d-r,0]) cylinder(r=r,h=h); translate([w-r,d-r,0]) cylinder(r=r,h=h); } }
color([0.08,0.09,0.10]) translate([4,4,0]) rounded_rect(W-8, D-8, 6.0, 2.5);
color([0.18,0.20,0.22]) difference(){
    union(){
        hull(){ translate([4,4,6.0]) rounded_rect(W-8, D-8, 0.01, 2.5); translate([0,0,11.0]) rounded_rect(W, D, 0.01, R); }
        translate([0,0,11.0]) rounded_rect(W, D, H - 18.5, R);
    }
    translate([2.2, 2.2, 6.5]) rounded_rect(W-4.4, D-4.4, H-15.0, 2.5);
    translate([16, -1, 46]) cube([10, 5, 3.5]);
    translate([8,  -1, 14.5]) cube([68, 105, 17.0]);
    translate([80, -1, 14.5]) cube([68, 105, 17.0]);
    translate([14, D-4, 39]) cube([128, 6, 15]);
}
color([0.18,0.20,0.22]) difference(){
    union(){
        translate([0,0,H-4.0]) rounded_rect(W, D, 2.5, R);
        hull(){ translate([0,0,H-1.5]) rounded_rect(W, D, 0.01, R); translate([1.5,1.5,H-0.01]) rounded_rect(W-3, D-3, 0.01, R-1.5); }
    }
    translate([20.0, D - 26.0, H - 0.25]) cube([22.0, 2.8, 0.5]);
    translate([20.0, D - 32.6, H - 0.25]) cube([13.6, 2.8, 0.5]);
}
