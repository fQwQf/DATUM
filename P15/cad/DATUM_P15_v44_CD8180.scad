use <../../shared/cad/cover-fasteners.scad>
use <../../shared/cad/laptop-mounts.scad>
// DATUM P15 v44 Final — Cixin P1 (CD8180, 28W TDP) Quiet Active Cooling (348 x 238 x 16.8 mm)
// 88.92 Wh retail trial envelope (94 Wh target) + 320 mm extended engineering keyboard + LPCAMM2 + Dual M.2 2280
include <../../shared/cad/DATUM_v44_common.scad>
use <internal-fit.scad>
use <display-lead.scad>
use <ssd-service.scad>
W = 348.0; D = 238.0; H_BASE = 12.0; H_LID = 4.8;
LID_OPEN_ANGLE = 105; SHOW_INTERNALS = true; $fn = 36;

SERVICE_PART="assembly"; // [assembly,upper,lower,board,screws,cover_screws,keepers,battery_interface,display_lead,storage,storage_clip]
SSD_ANGLE=0; // [0:1:30]
SSD_PULL=0; // [0:1:8]
module p15_base(){
color([0.18, 0.20, 0.22]) difference(){
    datum_v44_micro_wedge_base(W, D, H_BASE, H_BASE - 0.8, 4.2, 3.4, 3.5);
    translate([1.8, 1.8, 1.0]) rounded_rect(W-3.6, D-3.6, H_BASE-2.8, 2.4);
    translate([28.0, D - 8.5, H_BASE - 3.6]) rounded_rect(W - 56.0, 9.0, 4.0, 1.2);
    translate([14.0, 106.0, H_BASE - 2.0]) rounded_rect(320.0, 106.0, 2.6, 1.5);
    translate([95.0, 14.0,  H_BASE - 1.4]) rounded_rect(130.0, 82.0,  1.8, 1.5);
}

}
if(SERVICE_PART=="lower" || SERVICE_PART=="assembly") lower_pan("P15") p15_base();
if(SERVICE_PART=="upper" || SERVICE_PART=="assembly") upper_case("P15") p15_base();
if(SERVICE_PART=="board") p15_internal_fit("board");
if(SERVICE_PART=="screws" || (SERVICE_PART=="assembly" && SHOW_INTERNALS)) laptop_screws("P15");
module p15_lid_pose(angle){
    translate([0,D-2,H_BASE+1.05]) rotate([-angle,0,0]) translate([0,-(D-2),0]) children();
}
if(SERVICE_PART=="assembly") p15_lid_pose(LID_OPEN_ANGLE)
    color([0.18, 0.20, 0.22]) datum_v44_lid(W, D, H_LID, 1.40, 28.0, 3.5);

if (SERVICE_PART=="assembly" && SHOW_INTERNALS) p15_internal_fit();

if(SERVICE_PART=="cover_screws" || (SERVICE_PART=="assembly" && SHOW_INTERNALS)) cover_screw_set("P15");
if(SERVICE_PART=="keepers" || (SERVICE_PART=="assembly" && SHOW_INTERNALS)) cover_rings("P15");

if(SERVICE_PART=="display_lead") {
    for(n=["board","ssds","ram","soc","wifi","cooler"]) p15_internal_fit(n);
    p15_edp_fixed();
}

if(SERVICE_PART=="battery_interface")
    for(n=["board","ssds","pack","battery_interface"]) p15_internal_fit(n);

if(SERVICE_PART=="storage"){
    for(p=["board","ram","wifi","pack","ssd_power"]) p15_internal_fit(p);
    for(p=["sockets","clips"]) p15_storage(p);
    ssd_card(106,SSD_ANGLE,SSD_PULL); ssd_card(242);
}
if(SERVICE_PART=="storage_clip") translate([-106,-106.8,-1.58]) tail_clip(106);
