use <../../shared/cad/cover-fasteners.scad>
use <../../shared/cad/laptop-mounts.scad>
// Packaging experiment, not a released assembly. Y=0 front; heights in mm.
use <DATUM_A14_v44_Fanless.scad>
use <A14-stock-retail.scad>
use <../../shared/cad/DATUM_v44_common.scad>
LAYOUT = "forward"; // [baseline,forward,thin,pad_left,rear_limit]
VIEW = "layout"; // [layout,assembly,shell,gauge,interference,battery_interface]
LID_OPEN_ANGLE = 105;
UNPLUG_MM = 0; // [0:0.5:5]
$fn = 36;

function pack_y(layout) = layout=="baseline" ? 22.65 : 3.2;
function pack_w() = 9.76*25.4 + 0.127;
function pack_d() = 3.92*25.4 + 0.127;
function pack_x() = (308-pack_w())/2;
function key_y(layout) = layout=="rear_limit" ? 103.45 : 88.5;
function key_gain(layout) = (layout=="baseline" || layout=="forward") ? 0 : 0.30;
function pad_x(layout) = layout=="pad_left" ? 8 : 89;

module pack(layout, screened=false) {
    t=0.21*25.4;
    translate([pack_x(),pack_y(layout),0.775])
        cube([pack_w(),pack_d(),screened ? (t+0.127)*1.10+0.20 : t]);
}

module trial_base(layout) {
    ky=key_y(layout); px=pad_x(layout); gain=key_gain(layout);
    difference() {
        a14_base(false,true,ky,2-gain,px);
        if(layout=="baseline") retail_reliefs();
        else {
            translate([pack_x()-0.35,pack_y(layout)-0.25,0.65])
                cube([pack_w()+0.70,pack_d()+0.5,0.12]);
            // Relieve the previously unused palm volume, retain 0.65 mm of top skin.
            difference() {
                translate([pack_x()-0.35,2.95,5.70])
                    cube([pack_w()+0.7,ky-2.95,1.85]);
                translate([px-2,3,5.65]) cube([134,85,2]);
            }
            translate([px-2,3,5.70]) cube([134,85,1.45]);
            translate([7.75,ky,5.70]) cube([292.5,49.5,0.15+gain]);
        }
    }
}

module trial_shell(layout,angle){
    lower_pan("A14") trial_base(layout);
    upper_case("A14") trial_base(layout);
    a14_lid(angle);
}
// Trial routing budget for the nine-way stock pigtail. Dimensions are design
// allowances; bend rating, lead thickness and mating direction need a sample.
function wire_arc(cx,cy,a,b) = [for(i=[0:12])
    let(t=a+(b-a)*i/12) [cx+6*cos(t),cy+6*sin(t)]];
function lead_path(rear,travel) =
    let(right=191+travel/2) concat([[154,rear]],
        wire_arc(160,105.5,180,90), wire_arc(right-6,117.5,-90,0),
        wire_arc(right-6,118.7,0,90), wire_arc(160,130.7,-90,-180),
        [[154,137-travel]]);

module lemur_lead(rear,travel=0) {
    assert(travel>=0 && travel<=5);
    path=lead_path(rear,travel);
    color("#345667") intersection(){
        translate([0,0,3]) linear_extrude(1.8)
            for(i=[1:len(path)-1]) hull()
                for(j=[i-1,i]) translate(path[j]) circle(d=5.4,$fn=24);
        // The root meets the sealed pack; test external routing separately.
        translate([0,rear+.20,0]) cube([308,137-travel-rear-.20,8]);
    }
    color("#e0c476") translate([143.5,137-travel,2.85]) cube([21,5,2.4]);
    color("#8f8a76") translate([142.5,142,2.75]) cube([23,6,2.5]);
}

module trial_part(layout,part) {
    rear=pack_y(layout)+pack_d();
    if(part=="pack") color("#639884") pack(layout);
    if(part=="gauge") pack(layout,true);
    if(part=="keyboard")
        translate([8,key_y(layout),5.55+key_gain(layout)]) cube([292,49,0.30]);
    if(part=="backer")
        translate([pad_x(layout)-89,0,0]) retail_part(true,"backer");
    if(part=="speakers") {
        if(layout=="baseline") retail_part(true,"speakers");
        else for(x=[5,284]) translate([x,9.5,1.1]) rounded_rect(19,76,4.4,2);
    }
    if(part=="other") { laptop_screws("A14"); cover_screw_set("A14"); cover_rings("A14"); }
    if(part=="other")
        for(n=["board","ssd","spreader","wifi","soc","tim","contacts"])
            retail_part(true,n);
    if(layout!="baseline") {
        if(part=="guides") {
            // Four side stops and rear abutments outside the pack; ears not measured.
            for(x=[pack_x()-1.4,308-pack_x()+0.5],y=[13,80])
                translate([x,y,0.75]) cube([0.9,12,1.8]);
            for(x=[49,247]) translate([x,rear+0.45,0.75]) cube([12,0.9,1.8]);
        }
        if(part=="service") translate([71,rear+0.4,0.95]) cube([25,9,2.5]);
        if(part=="cables") {
            lemur_lead(rear);
            for(x=[14,293]) translate([x,85.5,2.8]) cube([2,59.5,1.4]);
            translate([14,145,2.8]) cube([23,2,1.4]);
            translate([271,145,2.8]) cube([24,2,1.4]);
        }
    }
}

module obstacles(layout,angle) {
    trial_shell(layout,angle);
    for(n=["keyboard","backer","other","speakers"]) trial_part(layout,n);
}
assert(search([LAYOUT],["baseline","forward","thin","pad_left","rear_limit"])[0]!=[]);
if(VIEW=="shell" || VIEW=="assembly") trial_shell(LAYOUT,LID_OPEN_ANGLE);
if(VIEW=="assembly" || VIEW=="layout")
    for(n=["pack","speakers","other","backer","guides"]) trial_part(LAYOUT,n);
if(VIEW=="layout") {
    %trial_part(LAYOUT,"keyboard");
    %trial_part(LAYOUT,"cables");
}
if(VIEW=="gauge") trial_part(LAYOUT,"gauge");
if(VIEW=="interference") color("red")
    intersection(){ pack(LAYOUT,true); obstacles(LAYOUT,LID_OPEN_ANGLE); }

if(VIEW=="battery_interface" && LAYOUT!="baseline") {
    trial_part(LAYOUT,"pack"); trial_part(LAYOUT,"other");
    lemur_lead(pack_y(LAYOUT)+pack_d(),UNPLUG_MM);
}
