// Box dual-LAN engineering trial, mm. Y=82 rear, Z=0 bottom.
// Bel Rev K inch dimensions govern. Bare body and EMI spring gauges are separate.
use <Para_Box_v1.2_RK3572.scad>
use <../../shared/cad/board-mounts.scad>
PART="assembly"; // [assembly,base,hood,main,card,pack,gauge,jacks,pegs,tails,springs,openings,plugs,flex,ssd,wifi,screws,link,section]
$fn=40;
function lan_x()=[22,44];
function seat()=4.10;
function face()=82;
function peg_y()=face()-.520*25.4;
function screws_xy()=[[7,60.3],[57.5,60.3],[57.5,75.8]];
function card_outline()=[[4,57.3],[60,57.3],[60,64],[77,64],[77,75],[60,75],[60,79.5],[11.25,79.5],[11.25,63.2],[4,63.2]];
module at_xy(pts){for(p=pts)translate([p[0],p[1],0]) children();}
module package_body(worst=false){
    w=worst?.700*25.4:.692*25.4;
    d=worst?.950*25.4:.945*25.4;
    h=worst?(.445+.010)*25.4:.440*25.4; // include stand-off in conservative solid
    for(x=lan_x())translate([x-w/2,face()-d,seat()]) cube([w,d,h]);
}
module pins(which,clearance=0){
    // Bosses at .380-inch pitch; two shield lugs at .692-inch pitch.
    // Metal tips are trimmed AFTER soldering to 0.60 below a 1.6 board.
    for(x=lan_x()) {
        if(which=="pegs") for(dx=[-.19,.19])
            translate([x+dx*25.4,peg_y(),seat()-.13*25.4-clearance])
                cylinder(d=3.10+2*clearance,h=.13*25.4+clearance);
        if(which=="metal"){
            for(dx=[-.346,.346])translate([x+dx*25.4,peg_y(),seat()-2.20])
                cylinder(d=1.35,h=2.20);
            for(i=[0:5])for(row=[0,1]) let(dx=row==0? -.20+i*.08 : [-.24,-.16,-.08,.08,.16,.24][i])
                translate([x+dx*25.4,peg_y()-(row==0?.26:.36)*25.4,seat()-2.20])
                    cylinder(d=.50,h=2.20);
            for(side=[-1,1],row=(side<0?[0,1]:[0,1,2]))
                translate([x+side*.296*25.4,peg_y()+(.35-row*.10)*25.4,seat()-2.20])
                    cylinder(d=.55,h=2.20);
        }
    }
}
module io_card(){
    difference(){
        translate([0,0,seat()-1.6])linear_extrude(1.6)polygon(card_outline());
        // CAD board uses the drilled KiCad dimensions for its locating/metal holes.
        for(x=lan_x()){
            for(dx=[-.19,.19])translate([x+dx*25.4,peg_y(),2])cylinder(d=.128*25.4,h=3);
            for(dx=[-.346,.346])translate([x+dx*25.4,peg_y(),2])cylinder(d=.062*25.4,h=3);
            for(i=[0:5])for(row=[0,1]) let(dx=row==0? -.20+i*.08 : [-.24,-.16,-.08,.08,.16,.24][i])
                translate([x+dx*25.4,peg_y()-(row==0?.26:.36)*25.4,2])cylinder(d=.035*25.4,h=3);
            for(side=[-1,1],row=(side<0?[0,1]:[0,1,2]))
                translate([x+side*.296*25.4,peg_y()+(.35-row*.10)*25.4,2])cylinder(d=.050*25.4,h=3);
        }
        at_xy(screws_xy())translate([0,0,2])cylinder(d=2.20,h=3);
    }
}
module pack(gauge=false){
    // CS-CAS310SL.1 / APP00240. Extra half of a displayed .01 inch in X and Y.
    translate([11.1,2.40,1.45]) cube([3.76*25.4+.127,2.13*25.4+.127,
        gauge?(.17*25.4+.127)*1.10+.20+.50:.17*25.4]);
}
module flex(){
    // Exit reservation on the short right edge, below the mainboard; not the unknown mate.
    translate([106.8,22,2.8])cube([6.7,12,2.2]);
    translate([110,24,5])cube([3.5,8,2]);
}
module main(){difference(){board();translate([11,56.9,6])cube([50,23,4]);}}
module lip(){translate([10,79.97,2.48])cube([100,2.05,1.33]);}
module revised_base(){
    difference(){
        union(){
            // Retain the original enclosure, four board bosses and side tabs.
            difference(){
                base();
                for(p=[[13.6,21,.9,33],[103.7,41,.9,18],[27,72.8,10,.9],[81,72.8,10,.9]])
                    translate([p[0]-.02,p[1]-.02,1.20]) cube([p[2]+.04,p[3]+.04,2.2]);
            }
            intersection(){ original_shell(); lip(); }
            // Support the mezzanine mating force directly under the card wing.
            translate([68.5,69,1.18]) cylinder(d=5.5,h=seat()-1.6-1.18);
            // Local PCB pillars for an unpowered fit fixture, major-diameter representation of M2 blind taps.
            at_xy(screws_xy()) translate([0,0,1.18]) cylinder(d=4.3,h=seat()-1.6-1.18);
            for(x=[29,80]) translate([x,56.9,1.18])cube([9,.35,1.0]);
            translate([10,24,1.18])cube([.7,19,1.0]);
            translate([107,40,1.18])cube([.65,9,1.0]);
        }
        pins("pegs",.22);
        at_xy(screws_xy())translate([0,0,.64])cylinder(d=2.02,h=2.2);
    }
}
module webs(){
    // Machined behind the existing window. Open bottom lets the hood lift vertically.
    difference(){
        translate([10,80,3.90])cube([45,.55,12.20]);
        for(x=lan_x())translate([x-9.20,79.98,3.85])cube([18.40,.60,11.93]);
    }
}
module io_screws(){
    // Same pilot M2 short-head, trimmed to 3.00 under head, as A14 board.
    at_xy(screws_xy())union(){
        translate([0,0,seat()-3])cylinder(d=2,h=3.01);
        translate([0,0,seat()])cylinder(d=4,h=1.10);
    }
}
module revised_hood(){
    difference(){
        union(){hood();webs();} lip();
        // Local underside recess for top EMI fingers, retaining 0.55 of top skin.
        for(x=lan_x())translate([x-8.4,72.4,15.98])cube([16.8,7.60,1.47]);
    }
}
module spring_gauges(){
    // Free-state limits, not a model of the stamped finger curvature.
    for(x=lan_x()){
        translate([x-8.0,74.0,seat()+(.445+.010)*25.4])cube([16.0,6.0,.075*25.4]);
        for(side=[-1,1])translate([x+(side<0?-.35*25.4-.075*25.4:.35*25.4),74,8.0])
            cube([.075*25.4,6,3]);
    }
}
module apertures(){
    for(x=lan_x())translate([x-.722*25.4/2,80,seat()-(.465-.455)*25.4])
        cube([.722*25.4,2,.465*25.4]);
}
module plug_tools(){
    // TM21P-88P free latch max 13.4, width max 11.8; axial approach to mating plane.
    for(x=lan_x())translate([x-5.9,82,5.7])cube([11.8,30.5,13.4]);
}
module link_envelope(){
    // Reserve both halves of the 40-contact vertical link, fully mated.
    translate([62.5,66.5,seat()])cube([12,5,3.0]);
}
module layout(){
    color("#66777c") revised_base(); color("#566267") revised_hood();
    color("#376d5e") main(); color("#34765b") io_card();
    color("#96b09b") pack();color("#c8bd9c")package_body();
    color("#a45648")link_envelope();color("#9a7054")io_screws();color("#8a7b64"){pins("pegs");pins("metal");}
    color("#5e798a")translate([9,23,12.4])cube([80,22,2.3]);
    color("#957c99")translate([91,28,12.4])cube([22,30,2.4]);
}
if(PART=="assembly")layout();
if(PART=="section")intersection(){layout();translate([21,0,0])cube([2,83,20]);}
if(PART=="base")revised_base(); if(PART=="hood")revised_hood(); if(PART=="card")io_card();
if(PART=="main")main(); if(PART=="pack")pack(); if(PART=="gauge")pack(true); if(PART=="flex")flex();
if(PART=="jacks")package_body(true); if(PART=="pegs")pins("pegs"); if(PART=="tails")pins("metal");
if(PART=="springs")spring_gauges(); if(PART=="openings")apertures(); if(PART=="plugs")plug_tools();
if(PART=="ssd")translate([9,23,12.4])cube([80,22,2.3]);
if(PART=="wifi")translate([91,28,12.4])cube([22,30,2.4]);

if(PART=="screws")io_screws();
if(PART=="link")link_envelope();
