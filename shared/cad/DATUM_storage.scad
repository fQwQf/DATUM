// M-key service assembly. Origin is the centre of the retention notch on the
// card midplane. Local +X points toward the socket, +Z toward the host PCB.
module m2_pose(angle,withdraw,length=80){translate([length,0,0])rotate([0,-angle,0])
    translate([-length-withdraw,0,0])children();}
module m2_card(angle=0,withdraw=0,length=80){m2_pose(angle,withdraw,length)difference(){
    rect(0,-11,-.40,length,22,.80,.35);
    hole_at([0,0],-.48,1.05,3.50);
    translate([length-4.3,5.55,-.51])cube([4.4,1.15,1.1]);
    for(y=[-11.2,9.94])translate([length-5.8,y,-.51])cube([6,1.26,1.1]);
}}
module m2_packages(angle=0,withdraw=0){m2_pose(angle,withdraw)
    for(x=[7,27,47])rect(x,-8,-1.73,15.4,15.8,1.33,.5);}
module m2_socket(){union(){difference(){
    rect(75.75,-10.95,-1.26,7.75,21.90,3.20,.24);
    hull()for(angle=[0,31])translate([80,0,0])rotate([0,-angle,0])
        translate([-7.1,-10.075,-.48])cube([7.23,20.15,.96]);
    }translate([77.55,5.76,-1.04])cube([1.65,.74,1.71]);}}
