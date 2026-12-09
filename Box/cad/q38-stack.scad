// Firefly ICORE-3572Q38 V0.1, pp. 4–5. All dimensions in mm.
// The local origin is the near-left corner as seen from above the host.
function q38_origin() = [76,13,8.3];
function q38_holes() = [for(x=[2,36],y=[2,36]) [x,y]];
function q38_above_board_bottom() = 5.50 - 1.00;
module q38_substrate(gap){
    translate(q38_origin()+[0,0,gap])
        difference(){
            cube([38,38,1.60]);
            for(p=q38_holes())translate([p.x,p.y,-.1])cylinder(d=2,h=1.8,$fn=64);
        }
}
// Conservatively reserve the whole projected area, including room for the
// lower-side parts and connectors. Never use this solid as a solder footprint.
module q38_installed_envelope(gap){
    assert(gap>=1.00,"Module underside features project 1 mm");
    translate(q38_origin())cube([38,38,gap+q38_above_board_bottom()]);
}
