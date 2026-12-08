// Unpowered bench stand, four independent feet. Print four, then locate on a
// marked base using the model's KiCad drill file. Captive M2 hex nut from below.
$fn=48;
module foot(){
    difference(){
        union(){ cylinder(d=12,h=2); translate([0,0,2]) cylinder(d=6,h=3); }
        translate([0,0,-0.1]) cylinder(d=2.35,h=5.2);
        translate([0,0,-0.1]) cylinder(d=4.25/cos(30),h=2,$fn=6);
    }
}
for(x=[0,15],y=[0,15]) translate([x,y,0]) foot();
