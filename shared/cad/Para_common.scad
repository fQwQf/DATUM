// DATUM v44 Final Common CAD Library
// Finish: Obsidian Slate (#23262A) Monolithic Full-Metal | Mark #1 at Placement A (Open-Back Top-Left)
// Hinge:  Recessed Drop-Down Seamless Clutch with Integrated Non-Metal RF Antenna Bay

module rounded_rect(w, d, h, r){
    hull(){
        translate([r,r,0]) cylinder(r=r,h=h);
        translate([w-r,r,0]) cylinder(r=r,h=h);
        translate([r,d-r,0]) cylinder(r=r,h=h);
        translate([w-r,d-r,0]) cylinder(r=r,h=h);
    }
}

module datum_v44_micro_wedge_base(w, d, h_rear, h_front, uc_h, uc_in, r_c=3.2){
    // Micro-wedge profile: gently tapers from h_rear (Y=d) to h_front (Y=0) while preserving a full rectangular battery cavity!
    hull(){
        translate([uc_in, uc_in, 0]) rounded_rect(w - 2*uc_in, d - 2*uc_in, 0.01, max(1.0, r_c - 1.2));
        translate([0, 0, uc_h])      rounded_rect(w, d, 0.01, r_c);
    }
    hull(){
        translate([0, 0, uc_h])            rounded_rect(w, d, 0.01, r_c);
        translate([0.5, 0.5, h_front-0.01]) cube([w-1.0, 1.0, 0.01]);
        translate([0.5, d-1.5, h_rear-0.01]) cube([w-1.0, 1.0, 0.01]);
    }
}

module datum_v44_mark1_engraving(w, d, h_lid, bar_w){
    w2 = bar_w * 0.618; bh = bar_w * 0.13; gap = bar_w * 0.18;
    mx_right = w * 0.88; my_top = d * 0.17;
    translate([mx_right - bar_w, my_top, h_lid - 0.22]) cube([bar_w, bh, 0.40]);
    translate([mx_right - w2,    my_top + bh + gap, h_lid - 0.22]) cube([w2, bh, 0.40]);
}

module datum_v44_lid(w, d, h_lid, ch, bar_w, r_c=3.2){
    difference(){
        union(){
            rounded_rect(w, d, h_lid - ch, r_c);
            hull(){
                translate([0, 0, h_lid - ch])     rounded_rect(w, d, 0.01, r_c);
                translate([ch, ch, h_lid - 0.01]) rounded_rect(w - 2*ch, d - 2*ch, 0.01, max(0.8, r_c - ch));
            }
        }
        datum_v44_mark1_engraving(w, d, h_lid, bar_w);
    }
}
