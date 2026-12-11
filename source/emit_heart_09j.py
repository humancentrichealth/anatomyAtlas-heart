"""Emit heart.vibe 09j: blunt-apex lofts, D-shaped RV, auricles, coronaries, fat."""
from __future__ import annotations

import json
import math
from pathlib import Path

OUT = Path(r"C:\github\anatomy\master\production\organs\heart.vibe")
N = 28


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


def ear_ring(n, cx, cy, cz, length, width, yaw, pitch=0.0):
    """Elongated auricle cross-section. +length along local +Z after yaw about Y."""
    pts = []
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    for i in range(n):
        t = 2.0 * math.pi * i / n
        lx = (width * 0.5) * math.cos(t)
        lz = (length * 0.5) * math.sin(t)
        # pinch the free edge into an ear tip
        if lz > 0.0:
            lx *= 0.72 + 0.28 * (1.0 - lz / (length * 0.5))
        x = cx + lx * cyaw - lz * syaw
        z = cz + lx * syaw + lz * cyaw
        y = cy + lz * sp
        pts.append((x, y, z))
    return pts


# LV: blunt rounded apex, globular mid, modest base. +X patient left.
lv_spec = [
    # y, cx, cz, rx, rz
    (-5.05, 0.88, 0.18, 1.20, 1.00),
    (-4.20, 0.78, 0.24, 2.05, 1.62),
    (-3.20, 0.62, 0.30, 2.70, 2.10),
    (-2.10, 0.48, 0.34, 3.20, 2.42),
    (-1.00, 0.36, 0.36, 3.45, 2.60),
    (0.10, 0.26, 0.34, 3.52, 2.64),
    (1.20, 0.18, 0.28, 3.38, 2.50),
    (2.20, 0.14, 0.18, 3.05, 2.22),
    (3.05, 0.12, 0.08, 2.55, 1.82),
    (3.75, 0.14, 0.00, 1.70, 1.22),
]
lv_rings = [ring(N, cx, y, cz, rx, rz) for y, cx, cz, rx, rz in lv_spec]

# RV: D-shaped wrap on patient-right / anterior, flattened toward LV septum (+X).
rv_spec = [
    # y, cx, cz, rx, rz, flatten
    (-3.55, -0.55, 1.35, 0.85, 0.70, 0.42),
    (-2.40, -0.85, 1.62, 1.45, 1.12, 0.50),
    (-1.10, -1.05, 1.78, 1.75, 1.32, 0.55),
    (0.10, -1.12, 1.82, 1.82, 1.38, 0.58),
    (1.30, -1.00, 1.70, 1.65, 1.22, 0.55),
    (2.40, -0.78, 1.45, 1.28, 0.95, 0.48),
    (3.30, -0.48, 1.12, 0.82, 0.62, 0.38),
]
rv_rings = [
    ring(N, cx, y, cz, rx, rz, flatten=fl, flatten_dir=(1.0, -0.15))
    for y, cx, cz, rx, rz, fl in rv_spec
]

# Right auricle: elongated ear, patient right / anterior.
ra_rings = [
    ear_ring(20, -1.15, 3.15, 1.05, 1.55, 1.35, yaw=0.55, pitch=0.12),
    ear_ring(20, -1.65, 3.45, 1.55, 1.85, 1.28, yaw=0.72, pitch=0.10),
    ear_ring(20, -2.15, 3.55, 2.05, 2.05, 1.10, yaw=0.90, pitch=0.06),
    ear_ring(20, -2.45, 3.35, 2.45, 1.70, 0.82, yaw=1.05, pitch=0.02),
    ear_ring(20, -2.55, 3.05, 2.70, 1.05, 0.48, yaw=1.15, pitch=-0.04),
]

# Left auricle: smaller, patient left / posterior.
la_rings = [
    ear_ring(20, 1.25, 3.45, -0.35, 1.25, 1.15, yaw=-2.35, pitch=0.08),
    ear_ring(20, 1.70, 3.70, -0.75, 1.55, 1.05, yaw=-2.50, pitch=0.06),
    ear_ring(20, 2.15, 3.85, -1.10, 1.70, 0.88, yaw=-2.62, pitch=0.04),
    ear_ring(20, 2.40, 3.70, -1.35, 1.35, 0.62, yaw=-2.72, pitch=0.00),
]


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


parts = []

# myocardium
parts.append(
    '{ key: "myocardium", mesh: myocardium, semantic_id: "UBERON:0000948", color: [0.58, 0.14, 0.16, 1.0], roughness: 0.48, metallic: 0.02 }'
)
parts.append(
    '{ key: "right_auricle", mesh: ra_mass, semantic_id: "UBERON:0002079", color: [0.62, 0.24, 0.30, 1.0], roughness: 0.50, metallic: 0.02 }'
)
parts.append(
    '{ key: "left_auricle", mesh: la_mass, semantic_id: "UBERON:0002078", color: [0.62, 0.24, 0.30, 1.0], roughness: 0.50, metallic: 0.02 }'
)

vessel_color = "[0.64, 0.18, 0.20, 1.0]"
pa_color = "[0.42, 0.28, 0.48, 1.0]"
cor_color = "[0.78, 0.10, 0.12, 1.0]"
fat_color = "[0.82, 0.62, 0.32, 1.0]"

for k in ("aorta", "brachiocephalic", "left_carotid", "left_subclavian"):
    parts.append(
        f'{{ key: "{k}", mesh: {k}, color: {vessel_color}, roughness: 0.36, metallic: 0.04 }}'
    )
for k in ("pulmonary_trunk", "left_pa", "right_pa", "svc", "ivc"):
    parts.append(
        f'{{ key: "{k}", mesh: {k}, color: {pa_color}, roughness: 0.40, metallic: 0.03 }}'
    )
for k in ("lad", "diagonal", "rca", "lcx", "lad_branch"):
    parts.append(
        f'{{ key: "{k}", mesh: {k}, color: {cor_color}, roughness: 0.34, metallic: 0.02 }}'
    )

# Fat pads as native torus / sphere parts (AV groove + anterior fat).
parts.append(
    f'{{ key: "av_fat", shape: "torus", radius: 2.85, minor_radius: 0.42, translation: [0.18, 3.18, 0.22], rotation: [1.18, 0.06, 0.12], color: {fat_color}, roughness: 0.62, metallic: 0.01 }}'
)
parts.append(
    f'{{ key: "anterior_fat", shape: "sphere", radius: 1.15, translation: [0.55, 1.55, 2.05], scale: [1.35, 0.72, 0.55], color: {fat_color}, roughness: 0.64, metallic: 0.01 }}'
)
parts.append(
    f'{{ key: "apex_fat", shape: "sphere", radius: 0.72, translation: [0.82, -3.85, 0.95], scale: [1.10, 0.70, 0.85], color: {fat_color}, roughness: 0.64, metallic: 0.01 }}'
)

parts_src = ",\n        ".join(parts)

vibe = f'''import "vibe:0.3/nquin" as nquin;
requires [capability("capability.invoke")];

let parity = nquin.wire.compute_wire_parity([72, 101, 97, 114, 116]);

// Adult heart CAD 09k. Y-up, +Z anterior, +X patient left.
// Blunt-apex LV loft, D-shaped RV wrap, auricle lofts, vessel extrudes,
// coronary tree, specimen colours, tissue EMF -> CIE visible light,
// Godot Camera3D look-at albedo bake.
// Do not use compile_vertebrate_anatomy_10d.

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
    shape: "circle", radius: 0.52, segments: 22
}});
{extrude("aorta", "aorta_profile", [
    (0.18, 4.55, 0.28),
    (0.12, 5.85, 0.12),
    (0.22, 7.05, -0.22),
    (0.62, 8.05, -0.72),
    (1.15, 8.15, -1.18),
    (1.45, 7.35, -1.48),
    (1.28, 6.05, -1.62),
    (0.95, 4.85, -1.68),
])}

let branch_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.22, segments: 14
}});
{extrude("brachiocephalic", "branch_profile", [(0.55, 8.08, -0.70), (0.38, 9.35, -0.48), (0.22, 10.45, -0.22)])}
{extrude("left_carotid", "branch_profile", [(0.95, 8.18, -0.98), (1.02, 9.45, -0.92), (1.05, 10.40, -0.85)])}
{extrude("left_subclavian", "branch_profile", [(1.28, 8.05, -1.22), (1.55, 9.25, -1.32), (1.72, 10.15, -1.42)])}

let pa_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.42, segments: 18
}});
{extrude("pulmonary_trunk", "pa_profile", [(0.08, 4.40, 1.28), (0.12, 5.65, 1.22), (0.32, 6.75, 0.78)])}

let pa_branch = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.28, segments: 14
}});
{extrude("left_pa", "pa_branch", [(0.32, 6.72, 0.76), (1.05, 6.58, 0.32), (1.85, 6.22, -0.08)])}
{extrude("right_pa", "pa_branch", [(0.26, 6.74, 0.74), (-0.55, 6.58, 0.38), (-1.45, 6.18, 0.10)])}

let cava_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.32, segments: 14
}});
{extrude("svc", "cava_profile", [(-1.05, 4.85, 0.85), (-1.12, 6.55, 0.72), (-1.18, 8.15, 0.58)])}
{extrude("ivc", "cava_profile", [(-1.15, 2.55, 0.55), (-1.22, 1.15, 0.32), (-1.18, -0.25, 0.12)])}

let cor_profile = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.16, segments: 12
}});
let cor_fine = capability.invoke("hypermedia.locus.construct", {{
    shape: "circle", radius: 0.10, segments: 10
}});
{extrude("lad", "cor_profile", [
    (0.22, 3.20, 2.08),
    (0.38, 1.85, 2.38),
    (0.52, 0.45, 2.42),
    (0.68, -1.15, 2.12),
    (0.82, -2.75, 1.52),
    (0.90, -4.15, 0.82),
    (0.86, -4.95, 0.32),
])}
{extrude("diagonal", "cor_fine", [
    (0.42, 1.55, 2.32),
    (1.15, 0.75, 2.08),
    (1.85, -0.25, 1.52),
    (2.35, -1.45, 0.85),
])}
{extrude("lad_branch", "cor_fine", [
    (0.70, -1.40, 2.05),
    (1.35, -2.15, 1.55),
    (1.85, -3.05, 0.95),
])}
{extrude("rca", "cor_profile", [
    (0.02, 3.22, 1.92),
    (-0.85, 2.95, 2.22),
    (-1.75, 2.45, 2.05),
    (-2.25, 1.35, 1.48),
    (-2.38, 0.15, 0.78),
    (-2.12, -1.25, 0.15),
])}
{extrude("lcx", "cor_profile", [
    (0.38, 3.28, 1.68),
    (1.42, 3.08, 1.15),
    (2.32, 2.68, 0.35),
    (2.72, 2.05, -0.55),
    (2.48, 1.15, -1.25),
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
        {{ position: [0.35, 0.20, 0.40], e_amplitude: [90.0, 8.0, 18.0], wavelength_nm: 625.0, phase: 0.0, stokes: [0.22, 0.0, 0.0] }},
        {{ position: [-0.90, 0.35, 1.55], e_amplitude: [48.0, 6.0, 28.0], wavelength_nm: 610.0, phase: 0.35, stokes: [0.12, 0.0, 0.0] }},
        {{ position: [0.55, 1.55, 1.85], e_amplitude: [28.0, 14.0, 8.0], wavelength_nm: 580.0, phase: 0.18, stokes: [0.04, 0.12, 0.0] }},
        {{ position: [0.22, 3.15, 2.05], e_amplitude: [70.0, 4.0, 12.0], wavelength_nm: 670.0, phase: 0.08, stokes: [0.28, 0.0, 0.0] }},
        {{ position: [0.20, 6.40, -0.55], e_amplitude: [55.0, 6.0, 4.0], wavelength_nm: 640.0, phase: 0.0, stokes: [0.16, 0.0, 0.0] }},
        {{ position: [0.18, 6.15, 0.95], e_amplitude: [32.0, 10.0, 22.0], wavelength_nm: 450.0, phase: 0.28, stokes: [0.0, 0.18, 0.0] }},
        {{ position: [-1.10, 3.40, 1.20], e_amplitude: [22.0, 4.0, 6.0], wavelength_nm: 700.0, phase: 0.5, stokes: [0.08, 0.0, 0.0] }}
    ]
}});

let spectral = capability.invoke("hypermedia.electromagnetics.render_spectral_slice", {{
    emf: heart_emf,
    axis: "z",
    slice_index: 8,
    width: 256,
    height: 256,
    exposure: 1.25
}});
let spectral_png = capability.invoke("hypermedia.radiance.encode_rgba_png", {{ image: spectral }});

let marched = capability.invoke("hypermedia.electromagnetics.raymarch_vox0_dda", {{
    emf: heart_emf,
    width: 128,
    height: 128,
    deflection_mass: 0.02,
    step_limit: 64
}});
let marched_png = capability.invoke("hypermedia.radiance.encode_rgba_png", {{ image: marched.image }});

let heart_pbr = capability.invoke("hypermedia.manifold.compile_10d_pbr", {{
    mesh: heart.mesh,
    albedo: photo,
    topology: true,
    spatial_index: true,
    camera_position: [7.20, 2.40, 10.50],
    camera_target: [0.30, 0.40, 0.50],
    camera_up: [0.0, 1.0, 0.0],
    camera_fov: 38.0,
    camera_near: 0.2
}});

let photo_png = capability.invoke("hypermedia.radiance.encode_rgba_png", {{ image: photo }});

let mut asset = {{files: [
    {{key: "heart.10d", resource: heart_pbr}},
    {{key: "heart_assembly.10d", resource: heart.container_10d}},
    {{key: "heart.emf", resource: heart_emf}},
    {{key: "heart_turnaround.png", resource: heart.turntable_png}},
    {{key: "heart_blueprint.svg", resource: heart.blueprint_svg}},
    {{key: "heart_photo.png", resource: photo_png}},
    {{key: "heart_spectral.png", resource: spectral_png}},
    {{key: "heart_raymarch.png", resource: marched_png}}
]}};
'''

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(vibe, encoding="utf-8")
print(f"wrote {OUT} bytes={OUT.stat().st_size} lv={len(lv_rings)} rv={len(rv_rings)}")
