// Box RK3572 small-batch packaging trial, dimensions in mm. All ports face +Y.
use <field-terminal.scad>
use <q38-stack.scad>
use <../../P15/cad/ssd-service.scad>
include <../../shared/cad/DATUM_storage.scad>
use <dual-lan-fit.scad>
PART="layout";
Q38_GAP=2.00; // host top to module PCB underside; measured mate pending
SSD_LENGTH=42; // [42,60,80]
$fn=40;
function port_data() = [
    // centre X, max body width/depth/height, board top, renderer colour
    [68,15.50,12.40,6.44,8.30,"#88709d"],     // Molex 208658-1001
    [87.6,15.20,16.71,7.60,7.65,"#477994"],  // Würth 692122030100
    [103.1,9.24,7.65,3.61,7.65,"#a87449"]    // GCT USB4105-GF-A
];
function io_mounts()=[[80.8,61.0],[106,61.8],[110,70.5]];
module points(xys){for(p=xys)translate([p.x,p.y,0]) children();}
module bbox(p){translate([p[0]-p[1]/2,82-p[2],p[4]])cube([p[1],p[2],p[3]]);}
module port_body(i){bbox(port_data()[i]);}
module carrier_profile(){
    polygon([[78,59],[113.4,59],[113.4,77.4],[109.5,77.4],
             [109.5,82],[78,82]]);
}
// Finished holes from the makers' recommended land patterns (before routing).
module slot(x,y,w,d,z,h){
    hull() for(dy=[-(d-w)/2,(d-w)/2])translate([x,y+dy,z])cylinder(d=w,h=h);
}
module hdmi_holes(){
    for(x=[68-7.25,68+7.25]){
        slot(x,82-10.55,.9,2.7,7,1.5);
        slot(x,82-4.59,.9,1.7,7,1.5);
    }
}
module board_holes(){
    for(s=[-1,1]){
        translate([87.6+s*3.4,82-11.78,5.9])cylinder(d=2,h=2);
        slot(87.6+s*6.8,82-11.78,1.12,2,5.9,2);
        translate([103.1+s*2.89,82-6.28,5.9])cylinder(d=.65,h=2);
        slot(103.1+s*4.32,82-6.78,.6,1.7,5.9,2);
        slot(103.1+s*4.32,82-2.60,.6,1.4,5.9,2);
    }
    for(i=[1:6])translate([109.7-2.1*i,68.0,5.8])cylinder(d=.7,h=2.3);
    for(x=[96.1,108.9])translate([x,65.8,5.8])cylinder(d=1.2,h=2.3);
    points(io_mounts())translate([0,0,5.8])cylinder(d=2.2,h=2.3);
}
module io_board(){
    difference(){translate([0,0,6.05])linear_extrude(1.6)carrier_profile();board_holes();}
}
module main_trial(){
    difference(){
        union(){
            port_main();
            // HDMI wing, with clearance over the existing LAN mezzanine.
            translate([59.8,68.5,7.1]) cube([17.7,13.5,1.2]);
        }
        hdmi_holes();
        for(p=[[30,1.1],[50,1.6]])translate([10.75,p.x,6.95])cylinder(d=p.y,h=1.6);
        translate([77.5,58.5,7])cube([38,25,1.5]);
        translate([110,55.4,7])cylinder(d=2.2,h=2);
    }
}
module tray(){
    difference(){
        union(){
            difference(){
                revised_base();
                translate([110,74,1.20])cylinder(d=5.6,h=6.0);
            }
            points(io_mounts())translate([0,0,1.18])cylinder(d=5.4,h=4.87);
            translate([110,55.4,1.18])cylinder(d=5.4,h=5.92);
        }
        points(io_mounts())translate([0,0,2.75])cylinder(d=1.6,h=3.5);
        translate([110,55.4,3.8])cylinder(d=1.6,h=3.5);
    }
}
module screw_heads(){
    points(io_mounts())translate([0,0,7.65])cylinder(d=4,h=1.1);
    translate([110,55.4,8.3])cylinder(d=4,h=1.1);
}
module compute(){q38_installed_envelope(Q38_GAP);}
module radio(){translate([44.7,4,13])cube([30,22,2.4]);}
// Seated finger tip at X9. The existing TE 1-2199119-6 socket and key use
// the same mating datum as P15. The first/last 5.8 mm stay free of packages.
module on_disk(length){
    multmatrix([[-1,0,0,9+length],[0,1,0,40],[0,0,-1,10.24],[0,0,0,1]])children();
}
module disk(length){
    on_disk(length){
        m2_card(0,0,length);
        translate([5.8,-10.5,-1.9])cube([length-11.6,21,1.50]);
    }
}
module disk_pose(length,angle,distance){
    translate([9,40,10.24])rotate([0,-angle,0])translate([distance-9,-40,-10.24])disk(length);
}
module socket(){on_disk(80)m2_socket();}
module anchor(length){
    // Surface-mounted support envelope, no stud protrudes into the battery.
    translate([9+length,40,8.3])cylinder(d=4.6,h=1.54);
}
module ssd_service(length){
    // Bounding each 1-degree interval by its end poses plus 0.01 mm for the arc.
    module pose(a,dist){
        translate([9,40,10.24])rotate([0,-a,0])translate([dist-9,-40,-10.24])
            translate([8.99,28.99,9.83])cube([length+.02,22.02,2.32]);
    }
    for(a=[0:24])hull(){pose(a,0);pose(a+1,0);}
    hull(){pose(25,0);pose(25,8);}
}
// Molex 504050-0691 and 5040510601. Sheet 2 gives 8.15 mm mated.
module inlet_header(){
    translate([99.1-12.75/2,54.65-2.785,8.30])cube([12.75,6.10,2.15]);
    translate([99.1-9.2/2,54.65-2.785+6.10,8.30])cube([9.2,2.05,2.15]);
}
// Installed service-loop gauge, 1.20 mm jacket. Crimped lead and latch
// release are to be checked on the first harness before cutting a batch.
function bez(p,t)=p[0]*pow(1-t,3)+3*p[1]*t*pow(1-t,2)+
                  3*p[2]*t*t*(1-t)+p[3]*pow(t,3);
module lead_curve(p){
    for(j=[0:11])hull()for(t=[j/12,(j+1)/12])
        translate(bez(p,t))sphere(d=1.2,$fn=12);
}
module inlet_wires(){
    for(i=[1:6]){
        x=104.35-1.5*i; end_x=109.7-2.1*i;
        delay=.25*(i-1);
        mid=[end_x,63.8+delay,13.7];
        lead_curve([[x,60.015,9.5],[x,62.2+delay,9.5],[end_x,62.3+delay,13.7],mid]);
        lead_curve([mid,[end_x,65.1+delay/2,13.7],[end_x,65.2,8.4],[end_x,66.2,8.4]]);
        lead_curve([[end_x,66.2,8.4],[end_x,67.0,8.4],[end_x,68.0,8.4],[end_x,68.0,7.65+.60]]);
    }
}
module bridge(){inlet_header();inlet_wires();}
module plugged(i){
    // Test envelope of cable housings outside the mating plane; sizes are design
    // limits, not a promise of compatibility with all commercial cables.
    w=[20,18,12][i]; h=[10,10,6.5][i];p=port_data()[i];
    z=p[4]+[3.15,3.85,1.73][i];
    translate([p[0]-w/2,82,z-h/2])cube([w,25,h]);
}
module hdmi_tail_space(){
    for(x=[68-7.25,68+7.25],y=[82-4.59,82-10.55])
        translate([x-.7,y-1.2,5.75])cube([1.4,2.4,2.55]);
}
module usb_tail_space(){
    // Conservative solder/peg zone below the detachable I/O board.
    translate([80,66,5.2])cube([16,13,.85]);
    translate([99.3,74,5.2])cube([10,7,.85]);
}
module assembly(){
    color("#477e68")main_trial();color("#729996")io_board();
    color("#cbac80")package_body(true);color("#64707c")compute();
    color("#637e9a")disk(SSD_LENGTH);color("#313c37")socket();color("#9990a4")radio();
    color("#788a76")terminal_carrier(); color("#b69555")bridge();
    for(i=[0:2])color(port_data()[i][5])port_body(i);
}
if(PART=="layout")assembly();
if(PART=="tray")tray(); if(PART=="main")main_trial(); if(PART=="io")io_board();
if(PART=="q38_substrate")q38_substrate(Q38_GAP);
if(PART=="module")compute(); if(PART=="radio")radio(); if(PART=="ssd")disk(SSD_LENGTH);
MOVE_ANGLE=0; MOVE_DISTANCE=0;
if(PART=="moving")disk_pose(SSD_LENGTH,MOVE_ANGLE,MOVE_DISTANCE);
if(PART=="socket")socket(); if(PART=="anchor")anchor(SSD_LENGTH); if(PART=="service")ssd_service(SSD_LENGTH);
if(PART=="bridge")bridge(); if(PART=="header_only")inlet_header();
if(PART=="power_leads")inlet_wires();
if(PART=="heads")screw_heads(); if(PART=="hdmi_tails")hdmi_tail_space();
if(PART=="usb_tails")usb_tail_space();
for(i=[0:2]){
    if(PART==str("port",i))port_body(i);
    if(PART==str("plug",i))plugged(i);
}
