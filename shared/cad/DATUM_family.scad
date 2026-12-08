// Family geometry. All dimensions are millimetres in the chassis datum.
module datum_lid_blank(){
    // A 45-degree perimeter break at the top catches light without a trim strip.
    hull(){
        rounded_rect(W,LID_D,H_LID-0.57,R_CORNER);
        translate([0.55,0.55,H_LID-0.57])
            rounded_rect(W-1.10,LID_D-1.10,0.57,R_CORNER-0.55);
    }
}
module front_thumb_cut(){
    // Long shallow scoop in the upper front rim, leaving the lid edge accessible.
    hull() for(x=[W/2-31,W/2+31])
        translate([x,-1.35,H_BASE+0.35])scale([6,2.8,1.65])sphere(r=1,$fn=32);
}
module light_pipe(bore=false){
    // The stationary indicator beside the right hinge has no moving wires.
    t=bore?0.055:0;
    translate([W-18,D+0.02,H_BASE-3.3])rotate([90,0,0]){
        translate([0,0,bore?-0.22:0.06])cylinder(d=1.80+2*t,h=bore?2.85:2.56,$fn=36);
        translate([0,0,2.13])cylinder(d=2.60+2*t,h=0.53,$fn=36);
    }
}
module camera_holes(){
    translate([W/2,3.15,-0.2])cylinder(d=2.35,h=1.95);
    for(dx=[-11,11])translate([W/2+dx,3.15,-0.2])cylinder(d=.58,h=1.9,$fn=20);
}
module camera_window(){translate([W/2,3.15,0.08])cylinder(d=2.23,h=.43);}
module fascia_lid_relief(){
    rect(66.35,PIVOT_Y-8.6,-0.15,W-132.7,9.2,2.12,0.55);
}
module fascia_deck_seat(){
    rect(66.45,PIVOT_Y-10.30,PIVOT_Z-0.88,W-132.9,7.55,2.9,0.65);
}
module yz_extrude(x,len,profile){
    translate([x,0,0])multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
        linear_extrude(height=len)polygon(points=profile);
}
module swept_elbow_clearance(i,extra=0.64){
    points=moving_elbow(lanes[i]);radius=lanes[i][3]+extra;
    // Conservative solid of revolution around the actual pivot for the covered region.
    translate([0,PIVOT_Y,PIVOT_Z])rotate([0,90,0])rotate_extrude($fn=64)
        intersection(){
            translate([0,0])square([25,W]);
            union()for(k=[0:len(points)-2])hull() for(j=[k,k+1])
                translate([norm([points[j][1]-PIVOT_Y,points[j][2]]),points[j][0]])circle(r=radius,$fn=20);
        }
}
module fascia_outer(){
    translate([0,PIVOT_Y,PIVOT_Z])
        yz_extrude(67,W-134,[[-10,-.17],[-6.9,-.17],[-3.28,1.32],[-2.78,1.69],[-2.68,.94],[-6.76,-.78],[-10,-.78]]);
    intersection(){
        difference(){axial_barrel(67,W-134,3.55);axial_barrel(66,W-132,2.90);}
        translate([66,PIVOT_Y-4,PIVOT_Z+0.09])cube([W-132,8,4]);
    }
}
module family_fascia(clearance=0.64){
    difference(){
        union(){
            for(l=lanes)guard(l,true);
            difference(){fascia_outer();for(i=[0:1])swept_elbow_clearance(i,clearance);}
            // Forward tie keeps the two access slots part of one removable cover.
            rect(67,PIVOT_Y-10,PIVOT_Z-0.77,W-134,1.45,.59,.6);
        }
        for(l=lanes){
            tube(fixed_elbow(l),l[3]+.53);
            for(x=[l[2]+6,l[1]-6])
                hole_at([x,PIVOT_Y-4.9],PIVOT_Z-0.05,3.25,1.76);
        }
    }
}

// Candidate pressure-sensing carrier and four compliant mounts under the side rims.
module touch_carrier(){
    x=(W-TP_W)/2;
    rect(x+1.6,TP_Y+1.65,H_BASE-2.20,TP_W-3.2,TP_D-3.30,1.02,1.3);
    for(right=[0,1]) for(y=[TP_Y+14,TP_Y+TP_D-19]){
        side_transform(right) {
            rect(x-4.2,y,H_BASE-2.13,6.8,5.0,.35,.7);
            rect(x-4.05,y+.15,H_BASE-1.80,3.12,4.7,TOUCH_MOUNT_TOP-(H_BASE-1.80),.65);
        }
    }
}
