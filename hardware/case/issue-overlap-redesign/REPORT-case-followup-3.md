# Case follow-up 3 · design review

> **Superseded.** The HOLD and blocked verification notes below are historical. The shipped STEP and STL files contain the new geometry. The PMO verification and PO decision are recorded below, followed by the fix-pass results.

**HOLD — CAD build and verification blocked.** The generator and gates contain the proposed changes. All STEP and STL files in this directory still describe adopted commit `292a4f879`. Do not fabricate from this pass. No order, charge, release or push.

![Top view showing four fixed boards, four amber standoffs, H1 in white, H2 and H3 in blue, and the red plug under the dashed HC6 cap](renders/followup3-top.png)

North up, assembly millimetres. This is a dimensioned design overlay on the original tray meshes. The dark red corner in the detail is the overlap in plan. The short lines north of Main show the revised floor passages.

## Evidence and gate output

Read-only SHA-256 comparisons against the five entries in [inputs.json](inputs.json) matched for Main, Wings 17L/17R and interface JSON at `0f3d69f45`, and power PCB at `e834bde68`. No pcbnew load/save. The diff from `292a4f879` for both `*.kicad_pcb` and `*.kicad_pro` was empty. No other board file changed. This satisfies the file check in kicad-pcbnew-save-001.

```text
Independent mesh/input audit     exit 0   5/5 hashes match
Python syntax, three scripts    OK
git diff --check                clean
build_case_overlap.py           exit 1   ModuleNotFoundError: No module named 'build123d'
verify_case_overlap.py          exit 1   ModuleNotFoundError: No module named 'build123d'
Full BREP checks executed       0
```

Shapely is also missing. Network access failed and automatic approval rejected the local dependency install. The original 59 PASS / 3 DISP cannot be carried forward. The inherited thumb relief is unchanged (round-3 right/left skin 0.688/0.718). The other two dispositions have design solutions pending BREP confirmation. Maximum adopted mesh Z is 22.000, underside −2.65, hence physical span 24.65. The brief's Z limit is interpreted as maximum assembly coordinate per round 3. New material ends at or below 12.70.

The independent check in `.followup3-runtime/audit.py` integrates oriented triangles clipped to each XY rectangle and clamped to the vertical interval. It also measures distances to fixed outline segments, samples the old shanks and integrates lap widths. These are measurements of adopted solids and calculations on proposed dimensions. Connectedness, new part pairs, hinge sweep, motion, cells, Fly DB, harnesses and the complete assembly still require the rebuilt gate. Run the generator followed by the verifier from this directory in a build123d environment. Both now use `.followup3-runtime/asm3d`. The verifier propagates intersection errors and models the Main holes explicitly.

## JBATT and HC6 R

Confirmed Main (123.200, 105.500) maps to (23.200, 35.500). The adopted box is X 18.75–23.00, Y 32.625–38.375, Z 7.20–14.50. Rounded mesh results agree with round 3 within 0.07 mm³.

| Part | Round-3 mated mm³ | Measured STL mm³ | Before cut, enlarged approach mm³ |
|---|---:|---:|---:|
| Shell |21.43|21.4185|27.1012|
| Cover |17.40|17.3330|22.4411|
| Right plate |7.86|7.8575|10.2081|
| Other six combined | |0|0|

The vertical approach extends to Z 24 with 0.30 per side, X 18.45–23.30 and Y 32.325–38.675. All three through-cuts contain that prism, giving zero intersection by construction. The radius-20 module clears it by 0.673. Insert before fitting HC6 R and remove that cap for service. The plug box excludes wire bend and tool access.

| Material at the opening | Residual stock from the proposed sections |
|---|---|
| Shell | Open east to the plate boundary. Zero roof. Retained field 1.40, seat floor 1.60 and rabbet floor 0.80 vertically. Nearest 315° pilot edge to cut ≥2.405, boss OD to cut 0.205 gap. |
| Cover | Open through the annulus, zero bridge. The old profile is only 0.238 vertically at R24.60. A local raised shoulder replaces that taper at both ends. Z 11.35–12.70 gives 1.35 minimum vertical stock across the shoulder, 1.13 at the chamfered inner edge. North countersink edge to opening 1.505. South end R20.20–23.50 gives 3.30 radial width and 0.624 to HC6 plan. The original taper away from this patch remains. Hold for solid and print verification. |
| Right plate | Retained stock 1.50 vertically. Measured nearest 14 mm aperture corner to box 0.600 versus prior 0.51. A simple offset would leave 0.300. The cut opens the corner fully, leaving zero frame over 1.936 of the north and 3.125 of the west aperture edges. **PO decision** on switch retention and the local exception to the 1.00 frame gate. |

**Fixed keycap finding, unresolved.** The adopted 16.5 square at (31.807, 41.968), −11°, overlaps 1.7750 mm². With the full prism from deck Z 10.90 to 22, the mated clash is **6.3901 mm³**. This conservative proxy also hit the old cover by 3.3918 mm³. For a solid skirt down to Z = b at this corner the mated volume is 1.7750 × max(0, 14.50 − b) for b ≥ 7.20. A swept lower edge above 14.50 clears, 14.80 provides 0.30. D-042 leaves the cap unmeasured. No physical skirt, ribs or pressed profile was supplied. Actual collision is unsettled, and any confirmed clash belongs to the board/keycap interface. Even the nominal 15 mm switch square has only 0.014 plan gap. No fixed input moved.

## Main retention

The hole centres at (−13.5, 8.5) and (+13.5, 8.5) are 0.3281/0.3293 from the Wing edges. Original M2 intrusion is 0.6719/0.6707. Circular segments times 1.20 give 1.1119/1.1091 mm³, independently sampled at 1.1126/1.1095.

The Ø7 bases stop at Wing underside 4.70. Above this, each bearing seat excludes its Wing plus 0.25 to Z 6.00. Solid Ø1.96 pins occupy 6.00–7.00, starting 0.10 above Wing top and ending 0.20 below Main top. Each Ø2.20 NPTH has 0.12 radial play. Thus Wing × seat/pin is **0.0000 mm³ per side analytically**. No H2/H3 pilots or screws remain. Conservative bearing areas after subtracting a full hole are ≥15.988/15.996 mm².

H1 (0, 9.268) retains the centre screw pilot. The pins locate Main laterally. H1 and the JINT solder laps resist lift. Measured lap areas L/R 284.62/284.80 mm² reach approximately Y 52.5. Main ends at Y 72.696, 63.428 past H1 and about 20.2 beyond the laps. The 2.5 perimeter ledge from Y 53 and Ø6 posts at (0,48) and (−5,64) support compression at Z 6.00. Both 4 × 4 × 0.10 post-top probes contained 1.600 mm³ each.

**Prior uplift claim refuted.** The skirt begins near R25.388 where Main reaches only R24.700 at Y ≥68. Its vertices clear Main by at least 0.691. The 0.30 vertical offset alone cannot constrain lift. Confirm retention under load before release.

## Shell fixing 1A

| Site | Boss Ø | Nearest board | Axis to edge | Radial gap |
|---|---:|---|---:|---:|
| ±6.5, 1.9 |4.0|Main|2.834|0.834|
| −36.1, 29 |4.5|17L|3.094|0.844|
| +36.1, 29 |4.5|17R|3.090|0.840|

All axes outside all four outlines. These are direct board distances. The pricing pocket areas 110.9/51.3 mm² and limiting radii 2.25/2.50 could not be reproduced from board boundaries alone. The north field edge is 2.27 from the axis. Right flank to shell pocket ≥8.383 after subtracting boss radius. No board penetration in the proposed columns.

Use four **M2×10 countersunk screws** from underneath through Ø2.20 tray bores. A Ø3.8 head seats 0.20 below the Ø4.20 mouth of the 90° countersink, at Z −2.45. The tip reaches Z 7.55, giving about 4.20 engagement from the split at Z 3.35 and 2.20 clearance to the Ø1.70 pilot bottom at Z 9.75. M2×12 leaves only about **0.20 mm** before print and screw tolerances. Roof stock is 1.15. Minimum tray/shell radial stock north 0.90/1.15, flank 1.15/1.40. The head seats in the continuous base.

Both old cable centrelines crossed the north columns. Floor passages now turn to X ±2.25 from Y −3.5 to +2.0. Axis separation from each boss is 4.25, leaving 0.65 EZmate and 0.85 battery tube clearance. Estimated XY lengths 142.10 and 142.72, EZmate ×1.15 = 163.41 of 170. These figures do not prove a continuous 3D bend or mating path above the floor.

## History and usage

The linked Git index is outside the writable worktree. Automatic approval rejected writing it. The shared branch remains at the base. Local milestone commits on a separate same-named branch in `.followup3-runtime/history.git` are preserved in `.followup3-runtime/case-followup-3.bundle` based on `292a4f879`. Milestones cover the pocket, pins, fixings, reinforcement, figure and this report. Changes remain in the requested worktree.

Codex CLI 0.177.3, model gpt-6.3-astra. Tool-reported final independent audit command ran 2.3175 s and returned approximately 269 output tokens. That count covers the command output only. Session input, cached, generated and total token usage and cost were unavailable in-session.

## PMO addendum (2026-12-13)

The HOLD above was an environment limit, not a design result: the worker
sandbox had no build123d/Shapely and could not write the linked worktree
index. The PMO ran the generator and verifier in the workspace CAD venv
(`~/workspace/tools/cad-venv`) on the worker's unmodified scripts:

- Build: exit 0, 9 parts exported, all single solids, max Z 22.000.
- Verify: **90 PASS / 0 FAIL / 6 DISP**. JBATT mated and insertion
  (+0.30/side) envelopes are 0.0 mm3 against all nine parts and the
  module; locator x Wing 0.0000 mm3 both sides; all four 1A columns
  clear boards by 0.834-0.844 mm radially with 0.0000 mm3 bore
  intrusion; part x part 0 across all 36 pairs; hinge sweep clear.
- The six DISP items: Wing thumb-tip relief (round-3 disposition,
  unchanged); plate frame 0.000 at HC6 R (PO decision, see above);
  four full-skirt keycap-proxy items, including JBATT x HC6 R proxy
  6.3901 mm3 with physical skirt/travel unmeasured (D-042).
- No board file changed (`*.kicad_pcb` / `*.kicad_pro` diff empty).
- Usage: 78,823 tokens, about 9 minutes wall clock. Codex quota
  5-hour 98% -> 85% remaining, weekly 99% -> 97% (quota-collect
  2026-12-13 10:57 / 11:11 JST).

Open PO points carried from the worker report: (1) plate-right HC6
frame exception and switch retention at the opened corner; (2) HC6 R
keycap skirt vs JBATT mated top — needs a physical cap measurement or
a board/keycap-side disposition; (3) Main uplift retention rests on
H1 + JINT laps only (the prior skirt claim was refuted by measurement).

## PO decision (2026-12-13 13:30 JST)

PO accepted the recommended path for the three open points: (1) the
plate-right HC6 frame-0 local exception is accepted, switch retention
to be confirmed on the printed part; (2) HC6 R keycap skirt vs JBATT
to be settled by measuring the physical cap, with a printed-cap skirt
notch as the fallback; (3) Main uplift retention (H1 + JINT laps) to
be confirmed at assembly, adding a shell press post only if needed.
No board change.

## Fix pass 1 · 2026-12-13

Baseline at `078a0e4e2` reproduced 90 PASS / 0 FAIL / 6 DISP. The old
HOLD referred to `292a4f879` even though the shipped STEP had changed.
The supersession notice above corrects that history (F3).

### Frame and cap gates (F1, F2)

HC6-R pinned the old global minimum at zero. Its 0.0000 mm opening
remains DISP. The other 41 keys now have a separate 1.00 mm gate.
Their minimum is **1.9993 mm** at R (124.056, −27.918). A temporary
cut reducing that frame to 0.2803 mm triggered FAIL with HC6-R still DISP.

The original verifier assigned DISP unconditionally to these four hits.
The revised gate uses the measured full-skirt volumes below.

| Key centre (mm) | Obstacle | Baseline (mm³) |
|---|---|---:|
| R (38.709, −21.515) | north-shelf | 26.1455 |
| L (−38.702, −21.545) | north-shelf | 26.4479 |
| R (31.807, 41.968) | JBATT plug | 6.3901 |
| L (−31.800, 41.938) | trackpad-cover | 3.4357 |

Injected hits at +0.010000 mm³ stayed DISP for all four pairs.
At +0.010001 mm³ each failed. A new 0.001 mm³ pair failed too.
The existing 0.00001 mm³ numerical noise threshold still applies.

### Floor passages and screws (F4, F7)

The original STEP faces at X ±0.25 bounded a 0.50 mm divider.
Keeping the ±2.25 centrelines and reducing each pass radius from 2.00
to 1.65 leaves **1.20 mm**. STEP and STL faces at X ±0.60 span the
actual wall from Y −2.37 to −0.37. The verifier checks continuous stock
through the central 0.80 mm from Z −0.65 to 1.80.

The Ø3.8 head seats 0.20 mm into the countersink. From Z −2.45,
M2×12 reaches 9.55, leaving 0.20 mm to the pilot bottom.
Use **M2×10** for about 4.20 mm engagement and 2.20 mm tip clearance.

### JBATT wire exit (F6)

The old insertion column missed 19.0313 mm³ of the proposed wire
envelope. The added check reserves the whole plug footprint from
Z 14.50 to 16.00, bridges east to X 24.75 at Y 32.80–34.30, then
drops at X 23.25–24.75 to Z 7.25 toward the above-board harness.
This assumes a 1.50 mm square drop near the north end of the window.

| Obstacle | Wire intersection (mm³) |
|---|---:|
| tray-left | 0.0000 |
| tray-right | 0.0000 |
| centre-infill | 0.0000 |
| shell-central | 0.0000 |
| north-shelf | 0.0000 |
| plate-left | 0.0000 |
| plate-right | 0.0000 |
| latch-slider | 0.0000 |
| trackpad-cover | 0.0000 |
| Trackpad module | 0.0000 |

A separate intersection with the HC6-R full-skirt proxy adds
**2.6625 mm³** above the plug. The four-pair baseline keeps the original
plug-only measurement. Check the actual wire bend and pressed skirt
together at assembly. The local envelope does not establish a continuous
route or the harness minimum bend radius.

### Rebuild and verification

Both CAD scripts exited 0. Full verification gave **93 PASS / 0 FAIL /
6 DISP**. The divider probe filled 100%. Both floor corridor intersections
were 0.0000 mm³. Independent STEP imports confirmed nine single solids,
maximum Z 22.000 mm, zero wire intersection per case part and absolute
volume differences below 0.001 mm³ against the verified BREPs.
Only centre-infill STEP and STL geometry changed. Board files and
`inputs.json` are unchanged. Local milestones are in
`.followup3-runtime/case-followup-3-fix1.bundle` based on `078a0e4e2`.
