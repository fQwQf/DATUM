// Top-side 2280 service hardware, in chassis coordinates. Y increases towards hinge.
use <../../shared/cad/DATUM_v44_common.scad>
include <../../shared/cad/DATUM_storage.scad>
module rect(x,y,z,w,d,h,r=1) { translate([x,y,z]) rounded_rect(w,d,h,r); }
module hole_at(p,z,h,d) { translate([p.x,p.y,z]) cylinder(h=h,d=d,$fn=48); }

function ssd_tail_y() = 112.5;
function ssd_centres() = [106,242];
module on_card(x) {
    // Card mid-plane is 1.94 above PCB; local Z points towards host.
    multmatrix([[0,1,0,x],[1,0,0,ssd_tail_y()],[0,0,-1,6.14],[0,0,0,1]]) children();
}
module ssd_card(x,angle=0,pull=0) {
    on_card(x){m2_card(angle,pull); m2_packages(angle,pull);}
}
module ssd_drills(){
    for(x=ssd_centres()) {
        hole_at([x,ssd_tail_y()],2.8,1.6,2.2);
        hole_at([x-10,ssd_tail_y()+78.25],2.8,1.6,1.1);
        hole_at([x+10,ssd_tail_y()+78.25],2.8,1.6,1.6);
    }
}
module tail_clip(x) {
    // Slide over the PCB's front edge, Y108. Hex bolt head is captured below the board.
    // Two bearing lands are integral with a removable clip. No adhesive on the SSD.
    translate([x,ssd_tail_y(),0]) difference(){
        union(){
            translate([-3.8,-5.7,1.58]) cube([7.6,9.2,1.37]);
            translate([-3.8,-5.7,4.25]) cube([7.6,9.2,1.49]);
            translate([-3.8,-5.7,2.93]) cube([7.6,1.15,1.34]);
        }
        translate([0,0,1.50]) cylinder(d=4.17/cos(30),h=1.50,$fn=6);
        translate([0,0,1.05]) cylinder(d=2.32,h=4.8,$fn=48);
    }
}
// DIN 933 / ISO 4017 M2 x 6, head AF4 x 1.4 max. A die-cut 0.05 mm
// insulating tape strip retains the head off the machine without carrying clamp load.
module captive_bolt(x){
    translate([x,ssd_tail_y(),0]){
        translate([0,0,1.60]) cylinder(d=4/cos(30),h=1.40,$fn=6);
        translate([0,0,3]) cylinder(d=1.95,h=6,$fn=48);
        translate([-3.8,-4.9,1.53]) cube([7.6,8.4,.05]);
    }
}
module tail_fasteners(x){
    captive_bolt(x);
    translate([x,ssd_tail_y(),0]) difference(){
        union(){
            translate([0,0,6.54]) cylinder(d=5,h=.30,$fn=48);
            translate([0,0,6.84]) cylinder(d=4/cos(30),h=1.6,$fn=6);
        }
        translate([0,0,6.52]) cylinder(d=2.15,h=1.95,$fn=48);
    }
}
module p15_storage(part="all") {
    for(x=ssd_centres()){
        if(part=="all" || part=="cards") color("#43624d") ssd_card(x);
        if(part=="all" || part=="sockets") color("#353b3d") on_card(x) m2_socket();
        if(part=="all" || part=="clips") color("#a77148") tail_clip(x);
        if(part=="all" || part=="fasteners") color("#a6a7a4") tail_fasteners(x);
    }
}
