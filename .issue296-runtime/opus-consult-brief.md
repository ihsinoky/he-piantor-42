# Consultation request — he-piantor-42 wireless keyboard case (Issue #296)

You are being consulted as a design advisor (second opinion) on a mechanical
enclosure modelling problem. Read the materials, then write your consultation
answer to `.issue296-runtime/opus-consult-answer.md` in this worktree, and also
print a short summary to stdout.

## Materials to read first

- `.issue296-runtime/case-3d.md` — the full case design log (all rounds).
- `.issue296-runtime/build_case3d.py` — the build123d construction script
  (skim its structure: how the shell/tray/shelf are built up).
- `.issue296-runtime/po-annotated-1.jpg` — owner's photo annotation #1:
  red = openings at the north shelf hinge area to be closed;
  purple = two holes (later identified as Main board screw-access holes —
  those are functional and not part of this consultation).
- `.issue296-runtime/po-annotated-2.jpg` — owner's photo annotation #2,
  taken AFTER the closure round: red circle at the hinge area, west of the
  trackpad, where dark triangular recesses are still visible.

## Background

The case is a parametric build123d model (PETG, FDM print) for a split
wireless keyboard: outline 310.04 × 146.07 mm, height ≤ Z 22.00. The top
surface around the centre bay has accreted many design rounds, each
implemented as boolean additions/trims on the previous geometry:

1. North battery shelf integrated as one removable part (lid + band).
2. Hinge design (shelf opens on a hinge at its south edge, 95.0°, tool-less
   battery swap in 12 steps, slider latch).
3. Trackpad cover + shiplap (相欠き) lap joint around the pad seat.
4. Wing↔case groove filled with a flush rib + under-tongue lap.
5. Hinge-area closure round (the latest): the openings at the hinge were a
   composite of (a) hinge-boss notch pockets exposing the wall top,
   (b) a band where the shell skin did not reach the wall (interior cavity
   visible), (c) triangular pockets flanking the spine, open to the cavity.
   Closed with three patch pieces (notch-range curtains, a shell apron,
   flank patches). All through-gaps verified closed (0.000 interference,
   hinge sweep regression identical). BUT the round honestly recorded a
   residual: the mouths of the blind notch pockets south of the hinge
   barrel and a 0.40 mm annular clearance under the lap remain, and the
   worker judged they "do not read as openings" in the renders.

The owner looked at the new render and rejected that judgment:
「穴が残ってるよ」 ("there are still holes") — the dark triangular recesses
at the hinge are plainly visible in po-annotated-2.jpg. The owner's
standard is a flush, clean surface, not merely "no through-gap".

The owner then asked: 「根本的にモデリングのし直しをした方が良いのでは？」
("Wouldn't it be better to fundamentally redo the modelling?") and directed
us to consult you before deciding.

## Questions

Q1. Diagnosis. Is the recurring pattern — every round fixes the measured
defect but leaves a new visible seam/recess at the hinge/bay boundary — a
modelling-approach problem (patch-on-patch booleans over a surface assembled
from many local trims) rather than a per-round execution problem? Point at
the specific structural causes you find in build_case3d.py / case-3d.md.

Q2. Options. Compare:
  (A) one more targeted patch round aimed at surface flushness;
  (B) remodel only the centre-bay + hinge region as one clean construction,
      integrated with the shelf and the pad seat;
  (C) remodel the whole shell top surface as one clean parametric
      construction with deliberately designed seams.
For each: expected robustness against this defect class recurring, risk to
the verified results listed below, and rough effort.

Q3. If a remodel: what construction discipline prevents recurrence?
(e.g. one continuous designed top surface; seams placed deliberately and
modelled as joints, not accidents; hinge pockets designed as recesses with
flush closures from the start; a single source of truth for the bay
boundary curve; anything else you consider essential.)

Q4. Recommendation. Weigh the owner's priorities, in order:
1. cost (hobby project, no revenue — spend is pure loss; this is about
   engineering effort and rework, not money),
2. low backtracking (avoid approving a direction that later has to be
   undone; no margin-less designs),
3. freedom (don't narrow future options),
4. speed (lowest; there is no deadline).

## Invariants any direction must preserve

Outline 310.04 × 146.07; Z ≤ 22.00 everywhere; hinge opens 95.0° and the
tool-less battery swap stays 12 steps; latch engagement unchanged; shelf
span X ±152.30; north face flush; trackpad cover (window Ø40.4, top ring
flush at Z 12.70) and its shiplap seat; the Wing lap rib + tongue; Main
board H2/H3 screw-access holes at (±31.89, +64.40); SW1 plunger position;
assembly order (power board before Wing boards); pairwise interference
0.000 except the accepted artifacts already on record (J_WING study
envelope, Ø44 probe disc).

## Answer format

Write `opus-consult-answer.md` with: Q1 diagnosis (with the specific
structural causes), Q2 option comparison, Q3 construction discipline,
Q4 recommendation with reasoning. Be concrete and honest about uncertainty;
do not hedge the recommendation into a non-answer.
