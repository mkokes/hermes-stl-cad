// Parametric part starter — every dimension is a named mm variable.
// Regenerate variants without editing:  openscad -o out.stl -D 'w=80' -D 'holes=0' part.scad
// NOTE: OpenSCAD exits 0 even on errors — always run scripts/check_stl.py after export.

$fn = 64;                        // 64 -> round holes; lower = faster, coarser

/* [Dimensions] */
w        = 60;                   // overall X (mm)
d        = 40;                   // overall Y (mm)
h        = 6;                    // plate thickness / height Z (mm)
corner_r = 0;                    // corner radius (0 = sharp); keep <= min(w,d)/2

/* [Holes] */
holes      = 2;                  // 0, 1 or 2 through-holes
hole_d     = 5;                  // hole diameter (mm) — nominal + clearance; M3 ~= 3.4
hole_span  = 40;                 // centre-to-centre distance along X (mm)

module plate() {
    // rounded rectangle prism (falls back to sharp corners when corner_r == 0)
    linear_extrude(height = h)
        offset(r = corner_r) offset(delta = -corner_r)
            square([w, d], center = true);
}

module through_holes() {
    // 2 mm oversize in Z guarantees a clean boolean on any tessellation
    if (holes >= 1) translate([-hole_span / 2, 0, -1])
        cylinder(d = hole_d, h = h + 2);
    if (holes >= 2) translate([ hole_span / 2, 0, -1])
        cylinder(d = hole_d, h = h + 2);
}

difference() {
    plate();
    through_holes();
}
