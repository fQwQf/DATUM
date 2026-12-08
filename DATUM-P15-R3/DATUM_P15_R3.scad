// DATUM P15 enclosure / hinge and harness packaging study 03. Units in mm.
// SHOW_CONTEXT adds visual stand-ins for purchased assemblies.
// Set PRIVACY_ON = false to inspect the other stop.
SHOW_CONTEXT = false;
VIEW = "assembly"; // assembly, service, or section (local hinge cutaway)
SHOW_HARNESSES = true;
SHOW_LID = true;
PRIVACY_ON = true;
LID_OPEN_ANGLE = 105;
W = 348; D = 238; H_BASE = 12.2; H_LID = 5.6;
WALL = 1.8; R_CORNER = 4;
KB_W = 292; KB_D = 106; KB_Y = 106;
TP_W = 130; TP_D = 82; TP_Y = 14;
SW_W = 26; SW_D = 7.2;
SW_X = W-46; SW_Y = D-19-SW_D/2;
SW_GAP = 0.25; SW_TRAVEL = 3.2;
CAP_W = SW_W-2*SW_GAP-SW_TRAVEL; CAP_D = SW_D-2*SW_GAP;
PIVOT_Y = D-3.65; PIVOT_Z = H_BASE+0.45;
LID_D = PIVOT_Y-4.05;
HINGE_LEN = 42; HINGE_R = 3.55;
HINGE_X = [23, W-23-HINGE_LEN];
$fn = 40;
module rounded_rect(w, d, h, r) {
    hull() {
        translate([r, r, 0]) cylinder(r=r, h=h);
        translate([w-r, r, 0]) cylinder(r=r, h=h);
        translate([r, d-r, 0]) cylinder(r=r, h=h);
        translate([w-r, d-r, 0]) cylinder(r=r, h=h);
    }
}

module port_cutouts() {
    z_mid = H_BASE * 0.52;
    // Left Side: 2x USB4, 1x Full HDMI 2.1, 1x USB-A
    for (y_pos = [196, 178]) {
        translate([-2, y_pos - 4.5, z_mid - 1.6]) cube([8, 9.0, 3.2]);
    }
    translate([-2, 154 - 7.5, z_mid - 2.5]) cube([8, 15.0, 5.0]); // HDMI 2.1
    translate([-2, 128 - 7.0, z_mid - 3.0]) cube([8, 14.0, 6.0]); // USB-A

    // Right Side: 1x USB4, 1x USB-A, 1x Full SD UHS-II, 1x 3.5mm Audio
    translate([W - 6, 196 - 4.5, z_mid - 1.6]) cube([8, 9.0, 3.2]);   // USB4
    translate([W - 6, 172 - 7.0, z_mid - 3.0]) cube([8, 14.0, 6.0]);  // USB-A
    translate([W - 6, 142 - 12.5, z_mid - 1.4]) cube([8, 25.0, 2.8]); // SD
    translate([W - 6, 114, z_mid]) rotate([0, 90, 0]) cylinder(d=4.2, h=8); // Audio
}

module d_shell_screw_holes() {
    // 6x Captive Torx T5 standard service screws
    xs = [22.0, W/2.0, W - 22.0];
    ys = [16.0, D - 14.0];
    for (x = xs) for (y = ys) {
        translate([x, y, -0.5]) cylinder(d=3.6, h=2.5);
    }
}

module bottom_intake_vents() {
    // Rear thermal intake louver array
    for (x = [56 : 5.5 : W - 56]) {
        translate([x, D - 62, -0.5]) cube([2.6, 36.0, 3.0]);
    }
}

module base_chassis() {
    difference() {
        rounded_rect(W, D, H_BASE, R_CORNER);

        // Internal cavity for Mainboard (rear) + 88Wh Battery (front)
        translate([WALL, WALL, WALL])
            rounded_rect(W - 2*WALL, D - 2*WALL, H_BASE - WALL - 1.6, R_CORNER - 1.0);

        // C-Deck Keyboard Well (1.5mm+ travel scissor mechanism recess)
        translate([(W - KB_W)/2, KB_Y, H_BASE - 2.2])
            rounded_rect(KB_W, KB_D, 3.0, 2.0);

        // C-Deck Large Haptic Glass Trackpad Recess
        translate([(W - TP_W)/2, TP_Y, H_BASE - 1.2])
            rounded_rect(TP_W, TP_D, 2.0, 2.0);


        translate([SW_X,SW_Y,H_BASE-1.45])
            rounded_rect(SW_W, SW_D, 2.0, 1.3);
        for (x = HINGE_X)
            axial_barrel(x-0.30, HINGE_LEN+0.6, HINGE_R+1.0);
        port_cutouts();
        d_shell_screw_holes();
        bottom_intake_vents();
    }
}

module privacy_track() {
    translate([SW_X+0.08,SW_Y+0.08,H_BASE-1.45])
        rounded_rect(SW_W-0.16, SW_D-0.16, 0.90, 1.22);
}
module signal_inlay() {
    // Right-hand inlay is fully behind the cap at the non-private stop.
    translate([SW_X+SW_W-3.55, SW_Y+0.85,H_BASE-0.54])
        rounded_rect(2.85, SW_D-1.7, 0.17, 0.56);
}
module privacy_cap() {
    translate([SW_X+SW_GAP+(PRIVACY_ON ? 0 : SW_TRAVEL),
               SW_Y+SW_GAP, H_BASE]) difference() {
        // A narrow edge bevel catches light even when the cap is low.
        hull() {
            translate([0,0,-0.32]) rounded_rect(CAP_W,CAP_D,0.43,0.98);
            translate([0.24,0.24,0.33])
                rounded_rect(CAP_W-0.48,CAP_D-0.48,0.02,0.77);
        }
        for (i = [-2:2])
            translate([CAP_W*0.50+i*1.45, 1.15, 0.13])
                rounded_rect(0.43,CAP_D-2.3,0.50,0.20);
    }
}

module axial_barrel(x, length, radius) {
    translate([x,PIVOT_Y,PIVOT_Z]) rotate([0,90,0])
        cylinder(r=radius,h=length,$fn=64);
}
module lid_pose() {
    translate([0,PIVOT_Y,PIVOT_Z]) rotate([-LID_OPEN_ANGLE,0,0])
        translate([0,-PIVOT_Y,0]) children();
}
module display_lid() {
    difference() {
        rounded_rect(W,LID_D,H_LID,R_CORNER);
        translate([5.5,8.5,-0.5]) cube([W-11,D-22.5,2.2]);
        for (x=HINGE_X)
            translate([x-0.35,PIVOT_Y-3.4,-0.1])
                cube([HINGE_LEN+0.7,7,H_LID+0.2]);
    }
}

// Context inserts illustrate scale and appearance; these are not vendor parts.
module glass() {
    translate([5.8,8.8,0.45]) rounded_rect(W-11.6,D-23.1,1.2,1.15);
}
module touch_surface() {
    translate([(W-TP_W)/2+0.45,TP_Y+0.45,H_BASE-1.18])
        rounded_rect(TP_W-0.9,TP_D-0.9,1.05,1.6);
}
module key_tray() {
    translate([(W-KB_W)/2+0.2,KB_Y+0.2,H_BASE-2.1])
        rounded_rect(KB_W-0.4,KB_D-0.4,0.85,1.8);
}
// x, y, cap width, cap depth, legend
KEYS = [
    [31, 199.5, 21.733, 10.1, "Esc"],
    [54.833, 199.5, 17.761, 10.1, "F1"],
    [74.694, 199.5, 17.761, 10.1, "F2"],
    [94.556, 199.5, 17.761, 10.1, "F3"],
    [114.417, 199.5, 17.761, 10.1, "F4"],
    [134.278, 199.5, 17.761, 10.1, "F5"],
    [154.139, 199.5, 17.761, 10.1, "F6"],
    [174.0, 199.5, 17.761, 10.1, "F7"],
    [193.861, 199.5, 17.761, 10.1, "F8"],
    [213.722, 199.5, 17.761, 10.1, "F9"],
    [233.583, 199.5, 17.761, 10.1, "F10"],
    [253.444, 199.5, 17.761, 10.1, "F11"],
    [273.306, 199.5, 17.761, 10.1, "F12"],
    [293.167, 199.5, 21.733, 10.1, "Del"],
    [31, 182, 16.967, 15.3, "`"],
    [50.067, 182, 16.967, 15.3, "1"],
    [69.133, 182, 16.967, 15.3, "2"],
    [88.2, 182, 16.967, 15.3, "3"],
    [107.267, 182, 16.967, 15.3, "4"],
    [126.333, 182, 16.967, 15.3, "5"],
    [145.4, 182, 16.967, 15.3, "6"],
    [164.467, 182, 16.967, 15.3, "7"],
    [183.533, 182, 16.967, 15.3, "8"],
    [202.6, 182, 16.967, 15.3, "9"],
    [221.667, 182, 16.967, 15.3, "0"],
    [240.733, 182, 16.967, 15.3, "-"],
    [259.8, 182, 16.967, 15.3, "="],
    [278.867, 182, 36.033, 15.3, "Backspace"],
    [31, 164, 26.5, 15.3, "Tab"],
    [59.6, 164, 16.967, 15.3, "Q"],
    [78.667, 164, 16.967, 15.3, "W"],
    [97.733, 164, 16.967, 15.3, "E"],
    [116.8, 164, 16.967, 15.3, "R"],
    [135.867, 164, 16.967, 15.3, "T"],
    [154.933, 164, 16.967, 15.3, "Y"],
    [174.0, 164, 16.967, 15.3, "U"],
    [193.067, 164, 16.967, 15.3, "I"],
    [212.133, 164, 16.967, 15.3, "O"],
    [231.2, 164, 16.967, 15.3, "P"],
    [250.267, 164, 16.967, 15.3, "["],
    [269.333, 164, 16.967, 15.3, "]"],
    [288.4, 164, 26.5, 15.3, "\\"],
    [31, 146, 31.267, 15.3, "Caps"],
    [64.367, 146, 16.967, 15.3, "A"],
    [83.433, 146, 16.967, 15.3, "S"],
    [102.5, 146, 16.967, 15.3, "D"],
    [121.567, 146, 16.967, 15.3, "F"],
    [140.633, 146, 16.967, 15.3, "G"],
    [159.7, 146, 16.967, 15.3, "H"],
    [178.767, 146, 16.967, 15.3, "J"],
    [197.833, 146, 16.967, 15.3, "K"],
    [216.9, 146, 16.967, 15.3, "L"],
    [235.967, 146, 16.967, 15.3, ";"],
    [255.033, 146, 16.967, 15.3, "'"],
    [274.1, 146, 40.8, 15.3, "Enter"],
    [31, 128, 40.8, 15.3, "Shift"],
    [73.9, 128, 16.967, 15.3, "Z"],
    [92.967, 128, 16.967, 15.3, "X"],
    [112.033, 128, 16.967, 15.3, "C"],
    [131.1, 128, 16.967, 15.3, "V"],
    [150.167, 128, 16.967, 15.3, "B"],
    [169.233, 128, 16.967, 15.3, "N"],
    [188.3, 128, 16.967, 15.3, "M"],
    [207.367, 128, 16.967, 15.3, ","],
    [226.433, 128, 16.967, 15.3, "."],
    [245.5, 128, 16.967, 15.3, "/"],
    [264.567, 128, 26.5, 15.3, "↑"],
    [293.167, 128, 21.733, 15.3, "End"],
    [31, 110, 20.78, 15.3, "Ctrl"],
    [53.88, 110, 16.967, 15.3, "Fn"],
    [72.947, 110, 21.733, 15.3, "Super"],
    [96.78, 110, 19.827, 15.3, "Alt"],
    [118.707, 110, 94.187, 15.3, ""],
    [214.993, 110, 18.873, 15.3, "Alt"],
    [235.967, 110, 21.733, 15.3, "Ctrl"],
    [259.8, 110, 16.967, 15.3, "←"],
    [278.867, 110, 16.967, 15.3, "↓"],
    [297.933, 110, 16.967, 15.3, "→"]
];

module keycaps() {
    for (k=KEYS) translate([k[0],k[1],H_BASE-1.23])
        hull() {
            rounded_rect(k[2],k[3],0.16,1.45);
            translate([0.58,0.58,1.48])
                rounded_rect(k[2]-1.16,k[3]-1.16,0.06,1.1);
        }
}

// P15 Rev 3. Fastener solids are nominal envelopes without helical threads.
// The friction cartridge is a purchased-part envelope, not a torque specification.
function mirror_x(p,side) = side==0 ? p : [W-p[0],p[1]];
base_holes=[[27,217],[61,217],[44,226.5]];
lid_holes=[[3.1,191],[3.1,213],[45,227.3]];
module side_transform(side) { if(side==0) children(); else translate([W,0,0]) mirror([1,0,0]) children(); }
module hole_at(p,z,h,d) { translate([p[0],p[1],z]) cylinder(h=h,d=d,$fn=28); }
module rect(x,y,z,w,d,h,r=1) { translate([x,y,z]) rounded_rect(w,d,h,r); }
module web(x1,x2) {
    hull() {
        translate([x1,229,6.0]) cube([x2-x1,3,1.5]);
        translate([x1,PIVOT_Y,PIVOT_Z]) rotate([0,90,0]) cylinder(h=x2-x1,r=3.55);
    }
}
module base_leaf() {
    difference() {
        union(){
            rect(23,213.6,6.0,42,18.5,1.5);
            for (x=[23,60]) web(x,x+5);
        }
        for (p=base_holes) hole_at(p,5.5,4,2.65);
        axial_barrel(22,44,1.88);
    }
}
module frame_lands() { // Integral lands merge with the C-frame roof at Z=10.6.
    difference(){
        union(){
            for (p=base_holes) hole_at(p,7.5,3.4,7.2);
            rect(1.3,214.5,9.7,64,5,1.15);
            for(p=base_holes) hull(){hole_at(p,9.7,1.15,5);hole_at([p[0],217],9.7,1.15,5);}
        }
        for(p=base_holes)hole_at(p,7.4,3.0,2.0);
    }
}
module spindle(){axial_barrel(23,42,1.85);}
module rotor_local() {
    difference() {
        union() {
            translate([28.45,PIVOT_Y,0]) rotate([0,90,0]) cylinder(h=31.1,r=HINGE_R);
            // A full-width web is continuous from the sleeve to the steel lid rail.
            hull(){rect(29.1,225.6,2.45,29.8,3.5,1.3);
                   rect(29.1,PIVOT_Y-1.3,0.4,29.8,1.7,1.3);}
        }
        translate([27,PIVOT_Y,0]) rotate([0,90,0]) cylinder(h=34,r=1.91);
    }
}
module rail_blank() {
    union(){
        rect(0.7,186,2.45,4.8,42.8,1.3);
        rect(1.4,225.1,2.45,58.4,4.3,1.3);
    }
}
module lid_rail(){
    difference(){union(){rail_blank();rotor_local();} for(p=lid_holes)hole_at(p,2.3,1.8,2.18);}
}
module screw(p,z,head,shaft,head_h,shank_h) {
    hole_at(p,z,head_h,head);
    hole_at(p,z+head_h,shank_h,shaft);
}
module base_screws(){for(p=base_holes)screw(p,4.65,4.65,2.45,1.35,4.15);}
module lid_screws(){for(p=lid_holes)screw(p,1.25,3.65,1.95,1.2,2.85);}
module nutstrip() { // Captive steel anchors behind the rail in the lid perimeter.
    for(p=lid_holes)difference(){union(){hole_at(p,3.75,0.45,3.1);translate([p[0],p[1],4.16])cylinder(d=4.2,h=1.24,$fn=6);}hole_at(p,3.7,1.8,1.58);}
}

// Lanes are [base entry X, straight span start X, span end X, outer bundle radius].
// Board registration for this study: board (x,y) maps to chassis (40+x,214-y).
lanes=[[218,204,154,1.50],[146,132,82,1.35]];
function bezier(p,t)=pow(1-t,3)*p[0]+3*pow(1-t,2)*t*p[1]+3*(1-t)*t*t*p[2]+t*t*t*p[3];
function curve(p,n=20)=[for(i=[0:n])bezier(p,i/n)];
function fixed_elbow(l) = l[0]==146 ?
    concat(curve([[132,193,7.2],[132,209.5,7.2],[146,208.5,7.2],[146,221,7.2]]),
           [for(t=[1:20])bezier([[146,221,7.2],[146,230,7.2],[140,PIVOT_Y,PIVOT_Z],[132,PIVOT_Y,PIVOT_Z]],t/20)])
    : curve([[l[0],PIVOT_Y-26,7.2],[l[0],PIVOT_Y-13,7.2],
                                 [l[1]+10,PIVOT_Y,PIVOT_Z],[l[1],PIVOT_Y,PIVOT_Z]]);
function moving_elbow(l)=curve([[l[2],PIVOT_Y,0],[l[2]-8,PIVOT_Y,0],
                                [l[2]-13,PIVOT_Y-4,3.65],[l[2]-13,PIVOT_Y-14,3.65]]);
function base_route(i)=let(l=lanes[i])concat(
    i==0 ? [[218,206,7.2]] : [[132,135,7.2]],
    fixed_elbow(l),[[l[2],PIVOT_Y,PIVOT_Z]]);
function lid_route(i)=let(l=lanes[i])concat(moving_elbow(l),[[l[2]-13,214,3.65]]);
function unit(v)=v/norm(v);
function tangent(p,i)=unit(p[min(len(p)-1,i+1)]-p[max(0,i-1)]);
function ring(p,i,r,n)=let(t=tangent(p,i),u=unit(cross(t,[0,0,1])),v=cross(t,u))
    [for(j=[0:n-1])p[i]+r*(u*cos(360*j/n)+v*sin(360*j/n))];
module tube(p,r,n=20){
    k=len(p);
    polyhedron(points=[for(i=[0:k-1])each ring(p,i,r,n)],
        faces=concat([[for(j=[0:n-1])j]],
            [for(i=[0:k-2],j=[0:n-1]) [i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n]],
            [[for(j=[n-1:-1:0])(k-1)*n+j]]),convexity=8);
}

// Each 50 mm torsion span stays on the pivot axis. Its end elbows follow different bodies.
module lane_tube(i,moving=false){
    if(moving)tube(lid_route(i),lanes[i][3]);else tube(base_route(i),lanes[i][3]);
}
module guard(l,upper=false){
    a=l[2]+2; b=l[1]-2;
    difference(){
        intersection(){
            axial_barrel(a,b-a,3.3);
            translate([a-1,PIVOT_Y-4,PIVOT_Z+(upper?0:-4)]) cube([b-a+2,8,4]);
        }
        axial_barrel(a-0.5,b-a+1,2.25);
    }
    // Mounts sit forward of the clear bore. Top cover lifts radially off the wires.
    for(x=[a+4,b-4])difference(){
        translate([x-2.7,PIVOT_Y-6.9,PIVOT_Z+(upper?0:-2.9)])
            cube([5.4,4.55,upper?1.2:2.9]);
        hole_at([x,PIVOT_Y-4.9],PIVOT_Z-3.1,5,upper?1.72:1.3);
    }
}
module shell_base(){
    difference(){
        base_chassis();
        for(l=lanes){
            // Fixed and moving lead-ins have a shared open service recess.
            translate([l[2]-15.5,PIVOT_Y-7.1,8.0])cube([l[0]+2.2-(l[2]-15.5),12,12]);
            tube(fixed_elbow(l),l[3]+0.55);
        }
        for(side=[0,1])side_transform(side)translate([28.1,PIVOT_Y-1.5,7.7])cube([31.8,8,7]);
        for(side=[0,1])side_transform(side) for(x=[23,60]) hull(){
            translate([x-0.35,228.8,5.8])cube([5.7,3.6,1.5]);
            axial_barrel(x-0.35,5.7,4.55);
        }
    }
    for(side=[0,1])side_transform(side)frame_lands();
    for(l=lanes) {
        guard(l);
        // Feet join the lower guide to the forward deck edge without crossing its bore.
        for(x=[l[2]+6,l[1]-6]) translate([x-2.7,PIVOT_Y-7.5,9.78])cube([5.4,4.2,1.25]);
    }
}
module shell_lid(){
    difference(){
        display_lid();
        for(side=[0,1])side_transform(side) {
            rect(0.45,185.7,-0.1,5.3,43.6,3.90);
            rect(1.15,224.85,-0.1,59.0,4.85,3.90);
            for(p=lid_holes){hole_at(p,3.72,0.5,3.15);translate([p[0],p[1],4.15])cylinder(d=4.26,h=1.27,$fn=6);}
            translate([28.1,228,-0.1])cube([31.8,11,4.9]);
        }
        for(l=lanes) {
            // Open the lid-side cable trench toward the removable display assembly.
            translate([l[2]-15.1,212.8,-0.15])cube([4.2,13.0,3.85]);
            translate([l[2]-15.36,215.34,-0.15])cube([4.72,3.32,5.47]);
            tube(concat(moving_elbow(l),[[l[2]-13,213,3.65]]),l[3]+0.35);
            translate([l[1]-1,PIVOT_Y-5.5,-0.1])cube([12,7,0.65]);
            // Clearance for fixed guide lugs in the closed position.
            translate([l[2]+1,PIVOT_Y-7.25,-0.1])cube([l[1]-l[2]-2,9,2.28]);
        }
    }
}
module upper_guard_screws(l){
    for(x=[l[2]+6,l[1]-6])
        translate([x,PIVOT_Y-4.9,PIVOT_Z+1.2])rotate([180,0,0]){
            translate([0,0,-0.6]) cylinder(h=0.6,d=2.7);
            cylinder(h=3.45,d=1.5);
        }
}
module clamp_reserve(i,lid_side=false) {
    l=lanes[i]; x=lid_side?l[2]-13:(i==0?218:132); y=lid_side?217:(i==0?207.2:191); z=lid_side?3.65:7.2;
    // Soft-liner/retainer envelope; lid retainer and panel stack require joint sourcing.
    difference(){translate([x-2.3,y-(lid_side?1.6:1.0),z-1.65])cube([4.6,lid_side?3.2:2.0,3.30]);
        translate([x,y-2,z])rotate([-90,0,0])cylinder(r=l[3]+0.08,h=4);}
}
C_FRAME=[0.27,0.31,0.34]; STEEL=[0.55,0.59,0.62]; DARK=[0.16,0.18,0.20];
function cable_color(i)=i==0?[0.92,0.48,0.13]:[0.10,0.64,0.66];

// Each graphite service cover fastens to the two existing forward tabs.
// The two moving elbows emerge at the inboard ends through individual soft boots.
module service_caps(){
    for(i=[0:1]){
        l=lanes[i]; x0=l[2]+0.5;
        x1=i==1 ? lanes[0][2]-13.8 : l[0]+9.5;
        difference(){
            union(){
                guard(l,true);
                intersection(){
                    difference(){axial_barrel(x0,x1-x0,3.55);axial_barrel(x0-0.1,x1-x0+0.2,2.88);}
                    translate([x0-1,PIVOT_Y-4,PIVOT_Z+0.05])cube([x1-x0+2,8,4]);
                }
            }
            tube(fixed_elbow(l),l[3]+0.62);
        }
    }
}
module moving_boot(i){
    l=lanes[i]; route=moving_elbow(l);
    // Split sleeve around the moving lead-in; grips the moving termination only.
    path=[for(k=[1:16])route[k]];
    difference(){
        tube(path,l[3]+0.32);
        tube(route,l[3]+0.06);
        for(j=[0:len(path)-2])hull()for(k=[j,j+1])
            translate(path[k]+[-0.16,-0.2,-2.2])cube([0.32,0.4,1.3]);
    }
}

module system_view(service=false) {
    if(!service)color(DARK)service_caps();
    if(!service){color(C_FRAME)shell_base(); if(SHOW_LID)color(C_FRAME)lid_pose()shell_lid();}
    for(side=[0,1])side_transform(side){
        color(STEEL)base_leaf();color(DARK)spindle();color(DARK)base_screws();
        if(service)color(C_FRAME)frame_lands();
        if(SHOW_LID)lid_pose(){color(STEEL)lid_rail();color(DARK)lid_screws();color([0.64,0.46,0.2])nutstrip();}
    }
    for(i=[0:1]){
        l=lanes[i];
        if(service)color(C_FRAME)guard(l);
        if(!service){color(STEEL)upper_guard_screws(l);}
        if(SHOW_HARNESSES){color(cable_color(i))lane_tube(i);color(DARK)clamp_reserve(i);
            if(SHOW_LID)lid_pose(){color(cable_color(i))lane_tube(i,true);color(DARK){clamp_reserve(i,true);moving_boot(i);}}}
    }
    if(!service){
        color(DARK)privacy_track();color([0.85,0.32,0.12])signal_inlay();color(DARK)privacy_cap();
        if(SHOW_CONTEXT){color(DARK)keycaps();color(DARK)key_tray();color(C_FRAME)touch_surface();
            if(SHOW_LID)color(DARK)lid_pose()glass();}
    }
}
if(VIEW=="section")intersection(){system_view();translate([38,184,-1])cube([14,86,85]);}
else system_view(VIEW=="service");
