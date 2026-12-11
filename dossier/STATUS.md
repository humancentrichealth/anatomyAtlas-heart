# Asset status — heart

Copyright (c) 2026 Timothy Charles Holborn. CC BY-NC-ND 4.0.

**Alleged state only. Do not claim more or less than this page.**

Living CARD-HEART CAD lives under `working/medical-atlas/card-heart/` (`card_heart.vibe`). `master/production/organs/heart.vibe` is the 09m source and must not be overwritten.

| Field | Value |
|---|---|
| id | `heart` |
| system | circulatory, muscular |
| sex | common |
| catalog_status | `working_cad` |
| alleged | **teaching_cut** |
| visual_gate | **FAIL** |
| master_vibe | `master/production/organs/heart.vibe` (32768 bytes) |
| working_dir | `working/heart/` |
| working_10d_bytes | 1036512 |
| stills_present | true |
| teaching_cut | working/medical-atlas/card-heart/gold-v31/  
  stamp `20261201-203318-953231-11284-df0a7778`  
  HMC SHA-256 `54746e9df233eefd5913a1da6621c72f209d4d2a28c17d1b7df92ade0352a89f` |
| named_parts | four chambers on cut (gold-v31d), LV free wall thicker than RV, overlay papillary cones LV AL/PM, RV ant/sep, arch + 3 branches, PA, PV, cavae, AV-groove / AIV fat spheres |
| recipe | outer loft minus four chambers, fill_cap false, remesh 0.36, CC1, named cut overlays. Living CAD in card_heart.vibe (not 09m heart.vibe). |
| last_reviewed | 2026-12-02 |

## Welfare claim

Named chambers, wall ratio, overlay papillae/valves, and coronary map so MI, HFrEF, valve disease, dehydration and haemorrhage can be pointed at.

## Evidence

gold-v31d teaching cut. gold-v32 remesh-before-subtract failed (holes). gold-v33 wall-placed LV bases, RV overlays poke out, --present OOM. Visual gate FAIL (papillae not wall-grown). load_emf remount hangs QualiaPortal WASM. Do not promote r2.

## Blockers

- Catalog `working_cad` is not a visual pass.
- Faceted encyclopedia lofts cannot host pathology overlays until named territories exist.
- QualiaPortal `load_emf` remount hang is a kernel issue (recorded on CARD-HEART). Not a reason to coarsen this organ.

## Next delta

Do not start gold-v34. Teaching cut stays gold-v31d. Next heart polish is wall-grown papillae only if a later session returns; encyclopedia fan-out is the live queue.

## History

- 2026-12-02 — Independent supervisor **overlay_ok=true** (yellow LAD IVS/apex, green RCA RV free wall, blue LCx LV lateral nameable on all six native stills; four chambers kept). Keep **teaching_cut** gold-v31d. Visual gate **FAIL**. Next: seat the three sleeves flush to the cut-face so they read as wall territories rather than floating bars. Not gold-v34. Not promoted.
- 2026-12-02 — WP-R8-HEART: named LAD/RCA/LCx territory overlay sleeves on the gold-v31d cut (chambers kept, myocardium loft not rewritten). Stamp `20261202-144116-982370-22164-958f553c`, HMC SHA-256 `fa6bc4bc32c32c6a1582d5bec814b00e0ab288d8bec3c0f2f0f703407dc8d526`. Named parts `cut_lad_territory` FMA:58200-lad-territory (yellow), `cut_rca_territory` FMA:6790-rca-territory (green), `cut_lcx_territory` FMA:50095-lcx-territory (blue). Stills `working/heart/r8-coronary/`. Vibe `working/encyclopedia/card_heart_r8.vibe`. Not gold-v34. Not promoted. visual_gate stays **FAIL**. Teaching cut remains gold-v31d.
- 2026-12-02 — Status log created. Alleged **teaching_cut** (gold-v31d). Visual gate **FAIL**. gold-v33 wall-placed papilla experiment not promoted (`20261202-113922-159919-40984-6e90fc7b`, HMC `04a38d99…57df84`). gold-v32 remesh-before-subtract not the teaching cut. User redirected the queue to other organs plus this log.
- 2026-12-01 — gold-v31d teaching CAD stamp `20261201-203318-953231-11284-df0a7778`. Named overlay papillae visible on native cut and headed QualiaPortal. Cones are extra loft parts, not remesh-surviving wall lumps.
- 2026-12-01 — gold-v3..v30 CAD loop on one organ (unified solid, fill_cap false, physiology EMF, living portal). Do not repeat that serialization.
