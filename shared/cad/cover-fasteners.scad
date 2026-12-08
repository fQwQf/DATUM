// Six captive, bottom-accessible T5 fasteners. Dimensions in assembly coordinates.
// Screw and drive are inspection envelopes; threads are represented at major diameter.
function cover_points(m) = m=="A14"
    ? [[5.8,5.6],[302.2,5.6],[5.8,152],[302.2,152],[12,206],[296,206]]
    : [[10,12],[338,12],[10,104],[338,104],[11,224],[337,224]];

module at_cover_points(m){
    for(p=cover_points(m)) translate([p.x,p.y,0]) children();
}

module cover_lands(m){
    // Reinforce the thin floor locally; keep the original exterior surface.
    at_cover_points(m) translate([0,0,.64]) cylinder(d=6,h=.86,$fn=60);
}

module cover_anchors(m){
    // Lower face lands at Z=1.50; an annular face clamps the panel around the washer.
    top=m=="A14"?5.78:10.23;
    at_cover_points(m) translate([0,0,1.50]) cylinder(d=6,h=top-1.50,$fn=60);
}

module cover_lower_cuts(m){
    at_cover_points(m){
        translate([0,0,-.1]) cylinder(d=4.55,h=.90,$fn=60);
        translate([0,0,.79]) cylinder(d=2.30,h=.71,$fn=60);
    }
}

module cover_upper_cuts(m){
    at_cover_points(m){
        translate([0,0,1.50]) cylinder(d=5.00,h=.65,$fn=60);
        translate([0,0,2.14]) cylinder(d=2.45,h=1.86,$fn=60);
        translate([0,0,3.99]) cylinder(d=2.02,h=2.26,$fn=60);
    }
}

module cover_rings(m){
    color("#9b7958") at_cover_points(m) translate([0,0,1.50]) difference(){
        cylinder(d=4.2,h=.30,$fn=60);
        translate([0,0,-.01]) cylinder(d=1.65,h=.32,$fn=60);
    }
}

module cover_screw_set(m,release=0){
    color("#60696b") at_cover_points(m) translate([0,0,-release]) difference(){
        union(){
            translate([0,0,.08]) cylinder(d=4,h=.72,$fn=60);
            translate([0,0,.79]) cylinder(d=1.40,h=3.17,$fn=60);
            translate([0,0,3.95]) cylinder(d=2,h=1.85,$fn=60);
        }
        // Index mark shows drive orientation. The purchased T5 recess governs.
        translate([0,0,.07]) linear_extrude(.39)
            polygon([for(i=[0:59]) let(a=6*i,r=.59+.13*cos(6*a)) [r*cos(a),r*sin(a)]]);
    }
}
