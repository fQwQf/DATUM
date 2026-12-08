// Bench hardware, mm. Local origin at the centre of the drawer face, on its underside.
// +Y rearward, +Z up. The lower toe on the rotor keys under the keeper when closed.
pivot_z=6.60;
module along_y(x,y,z,d,length,fn=48) {
    translate([x,y,z]) rotate([-90,0,0]) cylinder(d=d,h=length,$fn=fn);
}
module rotor_outline() {
    union() {
        circle(r=6.10,$fn=72);
        polygon([[-2.0,0],[-2.0,-11.40],[6.1,-11.40],[6.1,-9.30],[1.8,-9.30],[1.8,0]]);
        hull() {
            translate([-4.2,2.6]) circle(r=1.9,$fn=36);
            translate([-7.85,3.9]) circle(r=1.55,$fn=36);
        }
    }
}
module rotor_plate(angle,front,thickness) {
    translate([0,front+thickness,pivot_z]) rotate([90,0,0]) linear_extrude(thickness)
        rotate(-angle) children();
}
module lock_rotor(angle=0) {
    rotor_plate(angle,5.00,2.40) difference() {
        rotor_outline();
        circle(d=4.30,$fn=48);
        // A fixed pin rides this 90-degree sector; the ends are the angular stops.
        for(a=[45:5:130]) hull(){
            for(b=[a,a+5]) translate([4.55*cos(b),4.55*sin(b)]) circle(d=1.60,$fn=24);
        }
    }
}
module rotor_sweep(a0=0,a1=90,radial=0,axial=0) {
    // Adjacent 2.5 degree poses are hulled in local sections, not across the whole swing.
    // Three convex lobes cover the cam profile, independently swept to preserve the toe.
    rotor_plate(0,5-axial,2.4+2*axial)
        for(a=[a0:2.5:a1-2.49]) for(lobe=[0:2]) hull() {
            for(b=[a,a+2.5]) rotate(-b) offset(r=radial,$fn=32) {
                if(lobe==0) circle(r=6.10,$fn=72);
                if(lobe==1) polygon([[-2,0],[-2,-11.40],[1.8,-11.40],[1.8,0]]);
                if(lobe==2) translate([-2,-11.40]) square([8.1,2.10]);
            }
        }
}
module pivot_pedestal() {
    difference(){
        union(){
            along_y(0,.60,pivot_z,11.6,4.00);
            translate([-5.8,.75,.30]) cube([11.6,3.85,pivot_z-.30]);
            along_y(0,4.50,pivot_z,4.00,2.90);
            along_y(4.55*cos(45),4.50,pivot_z+4.55*sin(45),1.30,1.70);
        }
        along_y(0,1.35,pivot_z,2.25,6.20);
        // Drop an M2 nut in from above before fitting the rotor. Flats resist rotation.
        translate([0,3.47,pivot_z]) rotate([90,0,0]) linear_extrude(1.75)
            hull() for(lift=[0,8]) translate([0,lift]) rotate(30) circle(d=4.20/cos(30),$fn=6);
    }
}
module lock_axle(){
    // 6 mm screw, nut, rear washer, and compressed 0.50 mm silicone drag washer.
    // Fastener models describe the installed envelopes (thread profiles omitted).
    difference(){
        translate([0,3.35,pivot_z]) rotate([90,0,0]) linear_extrude(1.60)
            rotate(30) circle(d=4.0/cos(30),$fn=6);
        along_y(0,1.70,pivot_z,2.0,1.8);
    }
    along_y(0,1.70,pivot_z,2.0,6.0);
    along_y(0,7.70,pivot_z,3.8,1.55);
    difference(){
        along_y(0,7.40,pivot_z,5.0,.30);
        along_y(0,7.35,pivot_z,2.20,.40);
    }
    difference(){
        along_y(0,4.60,pivot_z,6.0,.40);
        along_y(0,4.55,pivot_z,4.20,.50);
    }
}
module keeper_seat(){
    difference(){
        translate([-17.50,3.90,-8.60]) cube([35,7.45,3.10]);
        // Open-topped relief, accessible to an end mill with the keeper removed.
        translate([-13,4.25,-7.75]) cube([26,4.25,2.50]);
        for(x=[-14.5,14.5]) translate([x,8.20,-8.40]) cylinder(d=1.65,h=3.1);
    }
}
module keeper(){
    difference(){
        translate([-17.50,3.75,-5.50]) cube([35,7.6,4.88]);
        rotor_sweep(radial=.65,axial=.50);
        for(x=[-14.5,14.5]) {
            translate([x,8.2,-5.55]) cylinder(d=2.25,h=5.2);
            translate([x,8.2,-2.70]) cylinder(d=4.40,h=2.2);
        }
    }
}
module keeper_screws() {
    for(x=[-14.5,14.5]) translate([x,8.2,-2.70]) {
        translate([0,0,-5]) cylinder(d=1.60,h=5);
        cylinder(d=3.80,h=1.55);
    }
}
