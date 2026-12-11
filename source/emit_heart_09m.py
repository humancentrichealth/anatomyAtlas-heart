"""Emit heart.vibe 09m: globular CAD, ear auricles, no gold torus, camera bake, EMF."""
from __future__ import annotations

import math
from pathlib import Path

OUT = Path(r"C:\github\anatomy\master\production\organs\heart.vibe")
N = 32


def fmt_pt(p):
    return "[{:.4f}, {:.4f}, {:.4f}]".format(*p)


def fmt_ring(ring):
    return "[" + ", ".join(fmt_pt(p) for p in ring) + "]"


def ring(n, cx, cy, cz, rx, rz, flatten=0.0, flatten_dir=(1.0, 0.0)):
    fx, fz = flatten_dir
    fl = math.hypot(fx, fz) or 1.0
    fx, fz = fx / fl, fz / fl
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        dx, dz = math.cos(t), math.sin(t)
        scale = 1.0
        if flatten > 0.0:
            dot = dx * fx + dz * fz
            if dot > 0.0:
                scale = 1.0 - flatten * (dot ** 1.15)
        pts.append((cx + rx * dx * scale, cy, cz + rz * dz * scale))
    return pts


def ear_ring(n, cx, cy, cz, length, width, height, yaw, pitch=0.0):
    pts = []
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    sp = math.sin(pitch)
    for i in range(n):
        t = 2.0 * math.pi * i / n
        lx = (width * 0.5) * math.cos(t)
        lz = (length * 0.5) * math.sin(t)
        ly = (height * 0.5) * math.sin(t) * 0.35
        if lz > 0.0:
            lx *= 0.62 + 0.38 * (1.0 - lz / max(length * 0.5, 1e-6))
        x = cx + lx * cyaw - lz * syaw
        z = cz + lx * syaw + lz * cyaw
        y = cy + ly + lz * sp
        pts.append((x, y, z))
    return pts


def sections_block(rings):
    inner = ",\n        ".join(fmt_ring(r) for r in rings)
    return "[\n        " + inner + "\n    ]"


def path_block(pts, indent=8):
    sp = " " * indent
    return "[\n" + ",\n".join(sp + fmt_pt(p) for p in pts) + "\n" + (" " * (indent - 4)) + "]"


def extrude(name, profile, pts):
    return f"""let {name} = capability.invoke("hypermedia.manifold.extrude", {{
    profile: {profile},
    path: {path_block(pts)},
    caps: true
}});"""


# Globular LV: blunt apex, wide mid, closed base (no bowl hole).
lv_spec = [
    (-5.00, 0.92, 0.22, 1.45, 1.22),
    (-4.10, 0.78, 0.30, 2.45, 1.95),
    (-3.05, 0.58, 0.38, 3.20, 2.48),
    (-1.85, 0.42, 0.42, 3.62, 2.78),
    (-0.60, 0.28, 0.40, 3.78, 2.88),
    (0.55, 0.20, 0.34, 3.72, 2.80),
    (1.65, 0.16, 0.24, 3.42, 2.52),
    (2.60, 0.14, 0.12, 2.85, 2.05),
    (3.35, 0.14, 0.04, 1.85, 1.28),
    (3.85, 0.16, 0.00, 0.72, 0.52),
]
lv_rings = [ring(N, cx, y, cz, rx, rz) for y, cx, cz, rx, rz in lv_spec]

# RV wrap sits on anterior-right, flattened into the septum.
rv_spec = [
    (-3.35, -0.35, 1.62, 1.15, 0.95, 0.48),
    (-2.15, -0.62, 1.95, 1.72, 1.35, 0.55),
    (-0.75, -0.88, 2.18, 2.05, 1.58, 0.60),
    (0.55, -0.92, 2.12, 2.00, 1.52, 0.58),
    (1.75, -0.78, 1.85, 1.68, 1.22, 0.52),
    (2.80, -0.50, 1.42, 1.18, 0.85, 0.44),
    (3.50, -0.28, 0.98, 0.68, 0.48, 0.32),
]
rv_rings = [
    ring(N, cx, y, cz, rx, rz, flatten=fl, flatten_dir=(1.0, -0.22))
    for y, cx, cz, rx, rz, fl in rv_spec
]

ra_rings = [
    ear_ring(24, -1.25, 2.55, 1.05, 2.05, 1.85, 1.35, yaw=0.62, pitch=0.14),
    ear_ring(24, -1.85, 2.95, 1.65, 2.45, 1.75, 1.25, yaw=0.82, pitch=0.10),
    ear_ring(24, -2.45, 3.15, 2.25, 2.75, 1.55, 1.05, yaw=1.02, pitch=0.05),
    ear_ring(24, -2.85, 2.85, 2.75, 2.35, 1.15, 0.75, yaw=1.18, pitch=-0.02),
    ear_ring(24, -2.95, 2.45, 2.95, 1.55, 0.65, 0.45, yaw=1.28, pitch=-0.06),
]
la_rings = [
    ear_ring(24, 1.25, 2.85, -0.15, 1.65, 1.55, 1.15, yaw=-2.32, pitch=0.08),
    ear_ring(24, 1.80, 3.25, -0.65, 2.05, 1.45, 1.05, yaw=-2.48, pitch=0.05),
    ear_ring(24, 2.30, 3.45, -1.10, 2.25, 1.25, 0.85, yaw=-2.62, pitch=0.02),
    ear_ring(24, 2.60, 3.20, -1.40, 1.75, 0.85, 0.55, yaw=-2.72, pitch=-0.02),
]

parts = [
    '{ key: "myocardium", mesh: myocardium, semantic_id: "UBERON:0000948", color: [0.58, 0.14, 0.16, 1.0], roughness: 0.48, metallic: 0.02 }',
    '{ key: "right_auricle", mesh: ra_mass, semantic_id: "UBERON:0002079", color: [0.66, 0.28, 0.32, 1.0], roughness: 0.52, metallic: 0.02 }',
    '{ key: "left_auricle", mesh: la_mass, semantic_id: "UBERON:0002078", color: [0.66, 0.28, 0.32, 1.0], roughness: 0.52, metallic: 0.02 }',
]
vessel_color = "[0.64, 0.18, 0.20, 1.0]"
pa_color = "[0.42, 0.28, 0.48, 1.0]"
cor_color = "[0.82, 0.10, 0.12, 1.0]"
fat_color = "[0.84, 0.64, 0.34, 1.0]"
for k in ("aorta", "brachiocephalic", "left_carotid", "left_subclavian"):
    parts.append(f'{{ key: "{k}", mesh: {k}, color: {vessel_color}, roughness: 0.36, metallic: 0.04 }}')
for k in ("pulmonary_trunk", "left_pa", "right_pa", "svc", "ivc"):
    parts.append(f'{{ key: "{k}", mesh: {k}, color: {pa_color}, roughness: 0.40, metallic: 0.03 }}')
for k in ("lad", "diagonal", "rca", "lcx", "lad_branch"):
    parts.append(f'{{ key: "{k}", mesh: {k}, color: {cor_color}, roughness: 0.34, metallic: 0.02 }}')
parts.append(
    f'{{ key: "anterior_fat", shape: "sphere", radius: 0.85, translation: [0.45, 2.05, 2.15], scale: [1.55, 0.55, 0.72], color: {fat_color}, roughness: 0.64, metallic: 0.01 }}'
)
parts.append(
    f'{{ key: "groove_fat", shape: "sphere", radius: 0.55, translation: [0.62, 0.15, 2.35], scale: [0.85, 1.35, 0.45], color: {fat_color}, roughness: 0.64, metallic: 0.01 }}'
)
parts_src = ",\n        ".join(parts)

# Preview three-quarter: yaw 0.72, pitch 0.28. Eye on a 22 cm orbit.
yaw, pitch, dist = 0.72, 0.28, 22.0
tx, ty, tz = 0.30, 0.45, 0.40
cam_x = tx + dist * math.sin(yaw) * math.cos(pitch)
cam_y = ty + dist * math.sin(pitch)
cam_z = tz + dist * math.cos(yaw) * math.cos(pitch)

vibe = f'''import "vibe:0.3/nquin" as nquin;
requires [capability("capability.invoke")];

let parity = nquin.wire.compute_wire_parity([72, 101, 97, 114, 116]);

// Adult heart 09m. Y-up, +Z anterior, +X patient left, centimetres.
// Globular LV, D-wrap RV, volumetric auricles, vessels, coronaries,
// tissue EMF -> CIE visible light, Godot Camera3D look-at albedo bake.
// Do not use compile_vertebrate_anatomy_10d.

let silhouette = capability.invoke("hypermedia.locus.spline", {{
    points: [[0.9, -5.1], [2.6, -3.6], [3.7, -1.2], [3.8, 0.8], [3.2, 2.6], [2.2, 3.8], [1.2, 5.4], [-0.2, 4.6], [-1.6, 5.2], [-3.1, 3.4], [-3.4, 1.0], [-2.8, -1.4], [-1.6, -3.6], [0.1, -4.8]],
    closed: true,
    tolerance: 0.22
}});
let silhouette_off = capability.invoke("hypermedia.locus.offset", {{
    profile: silhouette,
    distance: 0.12
}});
let silhouette_svg = capability.invoke("hypermedia.locus.project_svg", {{
    profile: silhouette_off,
    fill: [160, 36, 42, 255]
}});

let lv_mass = capability.invoke("hypermedia.manifold.loft", {{
    sections: {sections_block(lv_rings)},
    caps: true
}});
let rv_mass = capability.invoke("hypermedia.manifold.loft", {{
    sections: {sections_block(rv_rings)},
    caps: true
}});
let myocardium = capability.invoke("hypermedia.manifold.boolean_3d", {{
    a: lv_mass,
    b: rv_mass,
    op: "union"
}});
let ra_mass = capability.invoke("hypermedia.manifold.loft", {{
    sections: {sections_block(ra_rings)},
    caps: true
}});
let la_mass = capability.invoke("hypermedia.manifold.loft", {{
    sections: {sections_block(la_rings)},
    caps: true
}});

let aorta_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.58, segments: 24
}});
{extrude("aorta", "aorta_profile", [
    (0.16, 3.45, 0.30),
    (0.12, 4.85, 0.16),
    (0.22, 6.35, -0.12),
    (0.62, 7.65, -0.62),
    (1.18, 8.05, -1.12),
    (1.48, 7.15, -1.48),
    (1.28, 5.75, -1.62),
    (0.95, 4.35, -1.68),
])}
let branch_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.24, segments: 16
}});
{extrude("brachiocephalic", "branch_profile", [(0.58, 8.18, -0.72), (0.40, 9.55, -0.48), (0.22, 10.65, -0.20)])}
{extrude("left_carotid", "branch_profile", [(0.98, 8.24, -1.02), (1.05, 9.55, -0.95), (1.08, 10.55, -0.88)])}
{extrude("left_subclavian", "branch_profile", [(1.32, 8.12, -1.28), (1.62, 9.35, -1.38), (1.78, 10.28, -1.48)])}

let pa_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.46, segments: 20
}});
{extrude("pulmonary_trunk", "pa_profile", [(0.08, 3.50, 1.18), (0.12, 5.05, 1.22), (0.28, 6.55, 0.82)])}
let pa_branch = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.30, segments: 16
}});
{extrude("left_pa", "pa_branch", [(0.28, 6.82, 0.80), (1.15, 6.62, 0.28), (2.05, 6.18, -0.12)])}
{extrude("right_pa", "pa_branch", [(0.22, 6.84, 0.78), (-0.62, 6.62, 0.35), (-1.58, 6.15, 0.08)])}

let cava_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.34, segments: 16
}});
{extrude("svc", "cava_profile", [(-1.15, 4.75, 0.88), (-1.22, 6.55, 0.72), (-1.28, 8.25, 0.55)])}
{extrude("ivc", "cava_profile", [(-1.18, 2.45, 0.52), (-1.25, 0.95, 0.28), (-1.20, -0.45, 0.08)])}

let cor_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.18, segments: 14
}});
let cor_fine = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.11, segments: 12
}});
{extrude("lad", "cor_profile", [
    (0.18, 3.05, 2.22),
    (0.35, 1.65, 2.52),
    (0.52, 0.15, 2.58),
    (0.70, -1.45, 2.28),
    (0.85, -3.05, 1.62),
    (0.92, -4.35, 0.88),
    (0.88, -5.05, 0.28),
])}
{extrude("diagonal", "cor_fine", [
    (0.40, 1.45, 2.48),
    (1.25, 0.55, 2.18),
    (2.05, -0.45, 1.58),
    (2.55, -1.65, 0.88),
])}
{extrude("lad_branch", "cor_fine", [
    (0.72, -1.55, 2.22),
    (1.42, -2.35, 1.62),
    (1.95, -3.25, 0.98),
])}
{extrude("rca", "cor_profile", [
    (0.00, 3.12, 2.05),
    (-0.95, 2.85, 2.38),
    (-1.95, 2.25, 2.18),
    (-2.48, 1.15, 1.55),
    (-2.55, -0.15, 0.82),
    (-2.22, -1.45, 0.12),
])}
{extrude("lcx", "cor_profile", [
    (0.42, 3.18, 1.78),
    (1.55, 2.95, 1.18),
    (2.48, 2.52, 0.32),
    (2.85, 1.85, -0.62),
    (2.55, 0.95, -1.32),
])}

let photo = capability.invoke("hypermedia.radiance.import_rgba_png", {{
    input: "heart_photo.png"
}});

let heart = capability.invoke("hypermedia.manifold.sweep_assembly_profile", {{
    title: "Adult heart CAD matching gen specimen stills",
    parts: [
        {parts_src}
    ]
}});

let heart_emf = capability.invoke("hypermedia.electromagnetics.compile_emf", {{
    origin: [-4.0, -6.5, -4.0],
    voxel_size: 0.5,
    grid_dims: [2, 3, 2],
    epoch_s: 1700000000.0,
    sources: [
        {{ position: [0.40, 0.20, 0.45], e_amplitude: [420.0, 40.0, 90.0], wavelength_nm: 625.0, phase: 0.0, stokes: [0.22, 0.0, 0.0] }},
        {{ position: [-0.80, 0.40, 1.70], e_amplitude: [260.0, 30.0, 120.0], wavelength_nm: 610.0, phase: 0.35, stokes: [0.12, 0.0, 0.0] }},
        {{ position: [0.50, 1.70, 2.00], e_amplitude: [180.0, 90.0, 40.0], wavelength_nm: 580.0, phase: 0.18, stokes: [0.04, 0.12, 0.0] }},
        {{ position: [0.22, 3.00, 2.20], e_amplitude: [380.0, 20.0, 60.0], wavelength_nm: 670.0, phase: 0.08, stokes: [0.28, 0.0, 0.0] }},
        {{ position: [0.20, 6.40, -0.50], e_amplitude: [300.0, 30.0, 20.0], wavelength_nm: 640.0, phase: 0.0, stokes: [0.16, 0.0, 0.0] }},
        {{ position: [0.18, 6.20, 0.95], e_amplitude: [220.0, 50.0, 140.0], wavelength_nm: 450.0, phase: 0.28, stokes: [0.0, 0.18, 0.0] }},
        {{ position: [-1.80, 3.30, 1.80], e_amplitude: [160.0, 25.0, 40.0], wavelength_nm: 700.0, phase: 0.5, stokes: [0.08, 0.0, 0.0] }}
    ]
}});

let spectral = capability.invoke("hypermedia.electromagnetics.render_spectral_slice", {{
    emf: heart_emf,
    axis: "z",
    slice_index: 8,
    width: 256,
    height: 256,
    exposure: 12.0
}});
let spectral_png = capability.invoke("hypermedia.radiance.encode_rgba_png", {{ image: spectral }});
let marched = capability.invoke("hypermedia.electromagnetics.raymarch_vox0_dda", {{
    emf: heart_emf,
    width: 160,
    height: 160,
    deflection_mass: 0.02,
    step_limit: 80,
    camera_position: [8.0, 12.0, -10.0]
}});
let marched_png = capability.invoke("hypermedia.radiance.encode_rgba_png", {{ image: marched.image }});

let heart_pbr = capability.invoke("hypermedia.manifold.compile_10d_pbr", {{
    mesh: heart.mesh,
    albedo: photo,
    topology: true,
    spatial_index: true,
    camera_position: [{cam_x:.4f}, {cam_y:.4f}, {cam_z:.4f}],
    camera_target: [{tx:.4f}, {ty:.4f}, {tz:.4f}],
    camera_up: [0.0, 1.0, 0.0],
    camera_fov: 36.0,
    camera_near: 0.2
}});

let photo_png = capability.invoke("hypermedia.radiance.encode_rgba_png", {{ image: photo }});

let mut asset = {{files: [
    {{key: "heart.10d", resource: heart_pbr}},
    {{key: "heart_assembly.10d", resource: heart.container_10d}},
    {{key: "heart.emf", resource: heart_emf}},
    {{key: "heart_turnaround.png", resource: heart.turntable_png}},
    {{key: "heart_blueprint.svg", resource: heart.blueprint_svg}},
    {{key: "heart_silhouette.svg", resource: silhouette_svg}},
    {{key: "heart_photo.png", resource: photo_png}},
    {{key: "heart_spectral.png", resource: spectral_png}},
    {{key: "heart_raymarch.png", resource: marched_png}}
]}};
'''

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(vibe, encoding="utf-8")
print(f"wrote {OUT} bytes={OUT.stat().st_size} cam=({cam_x:.2f},{cam_y:.2f},{cam_z:.2f})")
