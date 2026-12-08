// PCB-local coordinates: x right, y toward the front; all dimensions mm.
function board_mounts(model) =
    model=="A14" ? [[5,5],[243,5],[5,60],[243,60]] :
    model=="P15" ? [[86,5],[180,5],[14,108],[260,108]] :
    model=="Cube" ? [[4,4],[138,4],[4,138],[138,138]] :
    model=="Box" ? [[4,4],[106,4],[3,70],[107,70]] : [];
function board_origin(model) =
    model=="A14" ? [30,202,1.95] : model=="P15" ? [37,222,3] :
    model=="Cube" ? [7,149,36.7] : [4,78,7.1];
module at_board_mounts(model) {
    origin=board_origin(model);
    for(p=board_mounts(model))
        translate([origin[0]+p[0],origin[1]-p[1],0]) children();
}
module board_drills(model) {
    at_board_mounts(model) translate([0,0,-1]) cylinder(d=2.2,h=70,$fn=48);
}
