# Case follow-up for the decagon Main (D-070) — REPORT

Follow-up to REPORT-case-south-margin.md on branch
`case-redesign-overlap`. Board inputs refreshed from branch
`interface-overlap-solder` tip `8e5cabf65` (PO approved
processing that branch's content in this chat, 2026-12-06):
Main is now the symmetric decagon (D-070; board sha256
`e7e9865bfb4c…`, span 75.000 × 66.379, area 3,740.12 mm²,
10 segments, mirror-symmetric about board X 100) with the
east JINT row translated; Wing R's assembly pose shifts by
**t = (+2.313, −0.450)** (variant V1 — the Wing board files
are byte-identical, sha256 unchanged); Wing L untouched.
Extract: the Wing R Kabsch fit reproduces θ −11.0000° with
residual 0.000087 mm at translation (−39.217, −71.566) —
exactly the old pose + t; the Main JINT pad parse expects
(and finds) the east row at design + t (max err 0.0023 mm).
Frame: asm/case (X centred, +Y south), Z as in the build
header.

## The five required changes

1. **East wall out.** Envelope east vertical 143.55 →
   **145.86** (now equal in magnitude to the west vertical;
   the hex is X-symmetric). Assembly span **291.72 ×
   139.07 mm** (was 289.41 × 139.07); envelope plan area
   31,353 → **31,767 mm²**. Without the move, Wing R's rim
   at its east tip would have collapsed from 1.39 to ~0 —
   measured now: **1.390 mm** at the tip (142.47, 11.79),
   i.e. the wall and the Wing moved together and the design
   value is preserved.
2. **Main seat re-cut.** All Main-derived case geometry
   (bosses, shell blanket checks, the south offset union)
   re-derived from the decagon outline. Main H1/H2/H3 asm
   positions are **unchanged** — (0, 9.268), (−31.893,
   64.4), (31.893, 64.4) — so the bosses stand as before
   (verified in the extract diff: no Main footprint moved;
   only the outline and JINT_R changed).
3. **Wing R at the shifted pose.** Seats, ledges, bosses,
   bay-wall band coverage and plate-right are all re-derived
   from the shifted outline/keys (plate-right now spans
   X 21.26..141.09). Wing R H2 (9.83, −28.33) still falls on
   the power-board envelope and gets **no boss** (it is now
   reported under the infill slice — same hole, same
   disposition; Wing R is held by 3 bosses + ledge). Wing L
   numbers **reproduce exactly** (transform, area, bbox,
   keys all byte-identical in the extract diff); Wing L H4
   remains boss-less on the PB envelope, as before.
   One geometry consequence: Wing R's west edge now crosses
   the bay south wall band at X ≈ 11.7..12.1, **east of the
   east hinge boss post** (8.9..10.9) — the passage slot cut
   is a no-op in this build (infill volume unchanged by that
   step) and the Wing passes over the 4.45 sill span with
   the usual 0.25 to its underside.
4. **USB pocket re-derived at the moved wall.** Wing-R east
   edge over the pocket span 132.49 → **134.89**; Fly west
   face 136.85, Fly **centre (141.00, −40.00)**, Fly east
   145.15, mouth 145.38, pocket wall face **145.68 ≤
   envelope max 145.86** — zero footprint growth, same
   relation as before (143.28 ≤ 143.55). Opening W14 × H5.5
   unchanged, mouth setback 0.30, Wing-east ↔ Fly-west gap
   1.96, seat Z **3.00** (local-floor datum, unchanged).
   EZmate route: centreline **155 mm**, +15 % = **178 <
   300** (Molex 0369200403); the corridor notch re-moulded
   at the shifted start point (EZ X 139.88), tube × trays
   0.0000 mm³.
5. **Envelope re-derived** with the standing recipe
   (straight lines, R3 corners, south = +3.2 mitre offset of
   the board/key union, island 3-facet front). Rim minimum
   over all boards: **1.200 mm** (dense-sampled, at Wing R
   south (81.37, 27.42) — the +3.2 − 2.0 construction
   floor), meeting the ≥ 1.200 requirement; the Wing R east
   tip measures 1.390 (above).

## Verification — full suite, 42 checks, all PASS

Identical check set to the south-margin run:

| Invariant | Result |
|---|---|
| max Z | **22.000** |
| built span | 291.72 × 139.07 (== envelope, no clip loss) |
| north flush | full width, 0 bad columns (trays + shelf) |
| board→inner-wall rim | min **1.200 mm** (all boards ≥ 1.200) |
| plate frame (any direction) | min **1.999 mm** |
| boards × case / part × part | **0.0000 mm³** |
| Wing underside bodies × seats | 0.0000 mm³ |
| Main envelopes × shell (U1 / L1 / J4 plug / JPAD / blanket) | all 0.0000 mm³ |
| hinge | sweeps clear 15–90°; at 94.5° distance 0.000 to the shell stop post, no overlap |
| joint-band iron access (new poses) | 0.0000 mm³ in both bands |
| USB pocket | Fly / shell / housing envelopes × tray 0.0000; wall 145.68 ≤ 145.86 |
| EZmate corridor | tube × trays 0.0000; 178 < 300 with margin |
| cells × case parts | rest + removal path (lift +4 → slide 0.8 N → lift to +12) all 0.0000 mm³ |
| SW1 / LED reservations | carried (SW1 disc 87 % material — same pre-existing note) |
| trackpad module × shell / cover | 0.0000 mm³ |

## P2 zone re-measured (side effect of the shift)

Wing R ∩ trackpad island disc: 60.56 → **27.89 mm²** (Wing
L: 27.92, unchanged) — the two slivers are now near-mirror.
Still plan-only: island skirt Z 9.50 over Wing top 5.90 =
3.60 mm separation, no 3D interference. The Wing R thumb
keycap at its new centre (31.81, 41.97) now **clears the
disc in plan entirely** (16.5 mm cap ∩ disc: 20.46 →
0.00 mm²); the L cap still clears by 0.62 mm. The keycap
profile decision itself remains open with the PO, but the
disc-rim watch item recorded in the earlier reports no
longer binds in plan.

## P3 — re-measured, NOT resolved (stop-and-report stands)

Same analytic method as Step 2b of the south-margin report
(plan overlap × the 1.20 mm Wing slab, which lies fully
inside the cells' Z span 0.15..14.65). Cell discs 3 × r 7.25
at X −16.5 / 0 / +16.5, centre Y −33.62:

| | bay rect | cavity | PB envelope (+0.3) | cell discs | ≈ volume |
|---|---|---|---|---|---|
| Wing R before | 778.26 | 670.40 | 584.98 | 80.24 | ≈ 96 mm³ |
| **Wing R now** | 705.10 | 602.04 | 520.70 | **75.40** | **≈ 90 mm³** |
| Wing L (unchanged) | 705.87 | 602.75 | 521.36 | 75.86 | ≈ 91 mm³ |

(mm² except the last column. Per cell, R: east 75.03 +
centre 0.38 (was 5.22); L: west 75.46 + centre 0.40.)

The V1 shift moved Wing R's tip (now (6.14, −31.08)) mostly
off the centre cell, but the tip edges still cut across the
**east** cell disc by the same 75.03 mm² — the interference
is reduced (≈ 96 → ≈ 90 mm³ on R; total ≈ 187 → ≈ 181 mm³)
and **not eliminated**: the outer cells still cannot be
seated with the Wings in place. Over the PB envelope the
separation remains clean (Wing underside 4.70 vs PB top
0.15 = 4.55 mm, plan-only), and the removal path against
**case parts only** re-verifies clear (table above) — but
the path cannot start, exactly as recorded before. This
pass did not attempt a fix; the PO options A / B / C in
REPORT-case-south-margin.md Step 2b stand unchanged.

## Residuals

- **P3 open** (≈ 90 mm³ R / ≈ 91 mm³ L, PO decision
  pending) — see above. No full cell seating is claimed.
- Wing R H2 / Wing L H4: no case boss (power-board
  envelope); Wings held by 3 bosses + ledge each —
  unchanged disposition.
- Audit row 15 (mated EZmate plug protrusion below the
  Fly) still **unverifiable** — the PO caliper measurement
  remains outstanding; seat Z stays bounded 3.00–3.49 and
  nothing in this pass depends on it.
- SW1 case-side form and the keycap profile remain open PO
  decisions; the case keeps the neutral reservations.

Renders: `renders/render-top.png`,
`renders/render-section-centre.png`,
`renders/render-section-usb.png` (regenerated).
Scratch (P3 / P2 measurement scripts) under /tmp, not
committed.
