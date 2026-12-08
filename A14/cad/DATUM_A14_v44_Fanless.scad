// Approved v44 shell and the catalogued X12 fit baseline (millimetres).
include <../../shared/cad/DATUM_v44_common.scad>
use <internal-fit.scad>
use <zoned-internals.scad>
LID_OPEN_ANGLE = 105; SHOW_INTERNALS = true; $fn = 36;

module a14_assembly(zoned, flat, angle, internals, keyboard_y=88.5, keyboard_depth=2, pad_x=89) {
    a14_base(zoned,flat,keyboard_y,keyboard_depth,pad_x);
    a14_lid(angle);
    if (internals) {
        if (zoned) a14_zoned(flat);
        else a14_internal_fit();
    }
}
module a14_base(zoned,flat,keyboard_y=88.5,keyboard_depth=2,pad_x=89){
    W=308; D=218; H_REAR=8.2; H_FRONT=flat ? 8.2 : 6.8;
    color([0.18,0.20,0.22]) difference() {
        datum_v44_micro_wedge_base(W,D,H_REAR,H_FRONT,3.0,2.8,3.2);
        translate([1.6,1.6,0.75]) rounded_rect(W-3.2,D-3.2,5,2.2);
        translate([28,D-8.5,H_REAR-3.6]) rounded_rect(W-56,9,4,1.2);
        translate([8,keyboard_y,H_REAR-keyboard_depth]) rounded_rect(292,106,2.5,1.5);
        translate([pad_x,4.2,H_FRONT-1]) rounded_rect(130,82,1.6,1.5);
        if (zoned) a14_palm_reliefs(flat);
    }
}
module a14_lid(angle){
    W=308; D=218; H_REAR=8.2;
    translate([0,D-2,H_REAR+1.05]) rotate([-angle,0,0]) translate([0,-(D-2),0])
        color([0.18,0.20,0.22]) datum_v44_lid(W,D,3.6,1.25,24,3.2);
}
a14_assembly(false,false,LID_OPEN_ANGLE,SHOW_INTERNALS);
