// Box front-port trial on the S31/dual-LAN layout. Dimensions in mm.
// PCB component side faces the battery. Station X=27, mating face Y=1.60.
use <dual-lan-fit.scad>
PART="assembly";
$fn=48;
module carrier_holes(d,h,z) {
    for(x=[13.5,40.5]) translate([x,16,z]) cylinder(d=d,h=h);
}
module terminal_carrier(){
    difference(){
        translate([10,2.2,12.60]) cube([34,18,1]);
        carrier_holes(2.3,2,12.4);
        for(x=[19.65,34.35]) translate([x,4.45,12.4]) cylinder(d=1.10,h=2);
    }
}
module terminal_body(upright=false){
    translate([16.7,1.60,upright?8.30:7.60]) cube([20.6,9.50,5.00]);
    // Seating holes are Ø1.10; peg Ø1.0 is a trial assumption. Height .70 from drawing.
    for(x=[19.65,34.35])
        translate([x,4.45,upright?7.6:12.6]) cylinder(d=1,h=.70);
}
module plug_sweep(){
    // Conservative full-width prism up to the 4.5 mm nose insertion limit.
    translate([18.95,-24,7.60]) cube([16.10,30.10,5]);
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
    }
}
module port_main(){
    difference(){main();translate([16.2,-1,6.9]) cube([21.6,12.60,1.7]);}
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
