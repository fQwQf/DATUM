// Box front-port trial on the S31/dual-LAN layout. Dimensions in mm.
// PCB component side faces the battery. Station X=27, mating face Y=1.60.
use <dual-lan-fit.scad>
PART="assembly";
POSITIONS=7; // [6:RS-485 test carrier,7:seven-wire carrier with removable JST SH]
assert(POSITIONS==6 || POSITIONS==7);
added_width=(POSITIONS-6)*2.5;
$fn=48;
module carrier_holes(d,h,z) {
    for(x=[13.5,40.5]) translate([x,16,z]) cylinder(d=d,h=h);
}
module terminal_carrier(){
    difference(){
        translate([10,2.2,12.60]) cube([34,18,1]);
        carrier_holes(2.3,2,12.4);
        for(x=[19.65-added_width/2,34.35+added_width/2]) translate([x,4.45,12.4]) cylinder(d=1.10,h=2);
    }
}
module terminal_body(upright=false){
    translate([16.7-added_width/2,1.60,upright?8.30:7.60]) cube([20.6+added_width,9.50,5.00]);
    // Seating holes are Ø1.10; peg Ø1.0 is a trial assumption. Height .70 from drawing.
    for(x=[19.65-added_width/2,34.35+added_width/2])
        translate([x,4.45,upright?7.6:12.6]) cylinder(d=1,h=.70);
}
module plug_sweep(){
    // Conservative full-width prism up to the 4.5 mm nose insertion limit.
    translate([18.95-added_width/2,-24,7.60]) cube([16.10+added_width,30.10,5]);
}
module carrier_bosses(){
    difference(){
        carrier_holes(5,2.44,13.60);
        carrier_holes(2.02,2.50,13.57);
    }
}
module trial_hood(){
    difference(){
        union(){
            revised_hood();carrier_bosses();
            for(x=[11,37]) translate([x,20.4,12.6]) cube([6,1.2,3.43]);
        }
        carrier_holes(2.02,3.55,13.59);
        // Local CNC relief opens toward the board; top skin above pocket is 1.05 mm.
        if(POSITIONS==7) translate([21.35,13.35,13.6]) linear_extrude(3.35) translate([.75,.75]) offset(r=.75) square([9.8,6.05]);
    }
}
module port_main(){
    difference(){
        main();
        if(POSITIONS==7){
            // R1 internal router corners. Extra stock clearance for XY stack-up.
            translate([0,0,6.9]) linear_extrude(1.7) hull(){
                translate([14.65,-1]) square([24.70,1]);
                for(x=[15.65,38.35]) translate([x,10.90]) circle(r=1,$fn=48);
            }
        } else translate([16.2,-1,6.9]) cube([21.6,12.60,1.7]);
    }
}
module terminal_screws(){
    for(x=[13.5,40.5]) translate([x,16,12.6]){
        translate([0,0,-1.6]) cylinder(d=4,h=1.6);
        cylinder(d=2,h=4);
    }
}
if(PART=="carrier" || PART=="assembly") color("#476961") terminal_carrier();
if(PART=="header" || PART=="assembly") color("#4d514f") terminal_body();
if(PART=="upright") terminal_body(true);
if(PART=="plug") plug_sweep();
if(PART=="hood") trial_hood();
if(PART=="screws" || PART=="assembly") color("#8e989b") terminal_screws();
if(PART=="main" || PART=="assembly") color("#778c93") port_main();
if(PART=="pack" || PART=="assembly") color("#c6a46e") pack(true);

// J2 on the face opposite the front terminal. Installed JST body faces the metal roof.
// Bounding gauge includes the mated housing, mounting tabs and 6.25 mm mated depth.
module sh_mated() { translate([22,13.975,13.60]) cube([10,6.25,2.95]); }
module sh_leads(){
    // Seven AWG28 starter leads. Ramped guide height and wire exit height await a physical sample.
    for(dx=[-3:3]) for(pair=[[[20.225,15.10],[23.0,15.45]],[[23.0,15.45],[29.0,15.45]]])
        hull() for(p=pair) translate([27+dx,p[0],p[1]]) sphere(d=.80,$fn=24);
}
module sh_strap(){
    // Removable 0.10 mm tape under the wires, returns onto two inner-roof flats.
    for(side=[-1,1]) hull(){
        translate([side<0?23.35:30.45,24,14.94]) cube([.2,3,.10]);
        translate([side<0?21.3:32.5,24,15.90]) cube([.2,3,.10]);
    }
    translate([23.35,24,14.94]) cube([7.3,3,.1]);
    for(x=[17.5,32.5]) translate([x,24,15.90]) cube([4,3,.1]);
}
if(POSITIONS==7 && (PART=="internal_header" || PART=="assembly")) color("#d9d4c0") sh_mated();
if(POSITIONS==7 && (PART=="leads" || PART=="assembly")) color("#6e7887") sh_leads();
if(POSITIONS==7 && (PART=="strap" || PART=="assembly")) color("#c69045") sh_strap();
