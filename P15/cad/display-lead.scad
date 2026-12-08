// Fixed base-side section only. Units mm in P15 assembly coordinates.
// The envelope beyond the wire exit is a sample acceptance volume, not a measured wire.
function p15_edp_row() = [131.7,164.0,4.2];
// Proposed strain-relief reference at the lid face, inside the unmachined hinge strip.
function p15_lid_anchor() = [130,230.5,0];
function p15_edp_stations() = [
    // [X centre, Y, Z centre, width, thickness]. Accommodate the 45 mm fan-out.
    [131.7,169.5,4.90,23.5,1.2], [130.0,184,5.65,20.0,2.20],
    [126.05,197,5.90,14.1,2.40], [127.1,204,5.90,10.3,2.40],
    [129.35,214.5,5.90,6.0,2.40], [130.0,226.6,5.90,6.0,2.40]
];

module p15_edp_connector(){
    p=p15_edp_row();
    // Mated fit at maximum receptacle width; pull bar has its own maximum.
    translate([p.x-13.325,p.y-0.50,p.z]) cube([26.65,6.0,1.10]);
}

module p15_edp_unlock(){
    p=p15_edp_row();
    // 10.4 mm horizontal pull-bar travel envelope from 20455 drawing.
    // 5.8 mm nominal bar + 0.5 length tolerance + 1.1 stack, conservative block.
    translate([p.x-13.55,p.y-0.5,p.z]) cube([27.1,10.9,7.4]);
}

module p15_edp_fan(){
    s=p15_edp_stations();
    for(i=[1:len(s)-1]) hull()
        for(p=[s[i-1],s[i]])
            translate([p[0]-p[3]/2,p[1]-.01,p[2]-p[4]/2])
                cube([p[3],.02,p[4]]);
}

module p15_edp_upturn(){
    // Trial centreline R5.5, constant 6 x 2.4 section, then stop below the closed lid.
    // Cross sections are normal to the centreline, including throughout the bend.
    for(i=[0:17]) hull()
        for(a=[i*5,(i+1)*5])
            translate([130,226.6+5.5*sin(a),5.9+5.5*(1-cos(a))])
                rotate([a,0,0]) translate([-3,-.01,-1.2]) cube([6,.02,2.4]);
    translate([127,230.9,11.4]) cube([6,2.4,0.8]);
}

module p15_edp_fixed(part="all"){
    if(part=="all" || part=="plug") color("#8d98a8") p15_edp_connector();
    if(part=="all" || part=="bundle") color("#de9761") {
        p15_edp_fan(); p15_edp_upturn();
    }
    if(part=="unlock") p15_edp_unlock();
}

// Loose two-piece inspection gauge; seat the lid on the shoulders without compressing wires.
module p15_bundle_gauge(cap=false){
    difference(){
        cube([20,8,cap ? 2.0 : 5.2]);
        if(!cap) translate([7,-1,2.8]) cube([6,10,3]);
        for(x=[3,17]) translate([x,4,-1]) cylinder(d=2.3,h=8,$fn=48);
    }
}

PART="route"; // route, gauge_base, gauge_cap, unlock
if(PART=="route") p15_edp_fixed();
if(PART=="unlock") p15_edp_fixed("unlock");
if(PART=="gauge_base") p15_bundle_gauge();
if(PART=="gauge_cap") p15_bundle_gauge(true);
