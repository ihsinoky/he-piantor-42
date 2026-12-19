# Design Decisions

This file records decisions that materially affect hardware, firmware, manufacturing, or enclosure design.

> **監査案内（2026-11-08、Issue #205）:** 状態・PO 根拠・適用範囲・後継関係は [全34件の監査報告](issue-205-adr-audit.md) を参照。既存 Status／本文／見出しは履歴として保存し、訂正・補足は監査注記で示す。採択根拠不足は「未確認」に分離している。

## D-001 - One-piece geometry

> **Supersession pointer (2026-12-02, Issue #308):** the geometry of this entry (internal angle 120°) is superseded by **D-065** (internal angle 158°, symmetric ±11° per side). This entry stands as the historical record of the original interpretation.

Status: provisional

Interpret "120-degree reverse-V" as an internal angle of 120 degrees between left and right key fields, with the left field at +30 degrees and right field at -30 degrees in the project coordinate convention (+x right, +y down).

Reason: this is the simplest consistent geometric interpretation and is easy to review visually once the Piantor key centers are transformed.

## D-002 - Key pitch

Status: historical provisional baseline; fixed production pitch superseded/reopened by D-015

Historical decision (retained): Use 17.0 mm pitch rather than 16.5 mm.

Reason: 16.5 mm square narrow MX-stem keycaps exist. At 17.0 mm center spacing this leaves a nominal 0.5 mm cap-to-cap gap. A 16.5 mm pitch would leave no nominal gap.

D-015 reopens production pitch: 17.0 mm remains an evaluation candidate alongside
16.5 and 16.0 mm. The historical clearance rationale above remains evidence,
not a final production-pitch requirement.

## D-003 - Magnetic switch

Status: provisional baseline

Use Gateron Magnetic Jade Pro HE / KS-20-compatible as the primary design reference.

Reason: it is a full-height HE switch, has published magnetic values at 1.2 mm PCB thickness, and has current Japanese availability.

Do not release the 42-key production PCB based only on nominal switch data. Validate the sensor range with a small evaluation board first.

## D-004 - Power indication

Status: accepted

> **監査注記（2026-11-08、Issue #205）:** 原文 accepted に対応する PO の明示採択／マージゲートと決定日は未確認。初出 42caa276 は記録の根拠であり採択の代用ではない。本監査では「未確認」とする。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Use a dedicated power indicator LED independent of the MCU.

Reason: it provides a basic hardware diagnostic when firmware or USB enumeration fails.

## D-005 - Layer indication

Status: accepted

> **監査注記（2026-11-08、Issue #205）:** 原文 accepted に対応する PO の明示採択／マージゲートと決定日は未確認。初出 42caa276 と採択判断を分け、本監査では「未確認」とする。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Use a separate MCU-controlled RGB LED for four-layer indication.

## D-006 - Manufacturing strategy

Status: accepted

> **監査注記（2026-11-08、Issue #205）:** 原文 accepted に対応する初期方針全体の PO 採択根拠と決定日は未確認。後続の個別 PCBA 方針を全体の採択に遡及させず、本監査では「未確認」とする。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Target JLCPCB PCBA for the assembled PCB and FDM printing for the first enclosure.

## D-007 - Project tracking

Status: accepted

The documents under `docs/` are the authoritative record of project state and
decisions. The Dashboard is a human-readable project overview and read model,
not a source of truth. Production Dashboard deployments represent merged
`main`; a PR Preview may be used to inspect a proposed state before merge.

Reason: separating the reviewed project record from its presentation prevents
stale runtime, GitHub, or deployment snapshots from overriding design decisions.


## D-008 - PCB thickness

Status: provisional baseline

Use 1.2 mm PCB thickness for both the Hall evaluation board and the 42-key production board.

Reason: the Gateron Magnetic Jade Pro reference data publishes switch magnetic-flux values at 1.2 mm PCB thickness. Keeping the evaluation and production geometry equal avoids adding PCB thickness as an uncontrolled magnetic-distance variable.

## D-009 - Hall analog power rail

Status: provisional baseline pending current measurement

Power Hall sensors and analog multiplexers from a switched USB VBUS rail named HALL_5V. Use TPS22919DCKR as the baseline load switch controlled by GPIO7.

Reason: forty-two linear Hall sensors are a significant continuous load. Supplying them through the 3.3 V logic LDO would add unnecessary regulator dissipation. A switched 5 V rail also permits controlled startup and fault isolation.

## D-010 - Hall multiplexing topology

Status: provisional baseline pending evaluation

Use TMUX1208 rather than 5 V 74HC4067 devices. The production board uses six TMUX1208 devices as two banks of three, with seven used sensor inputs per mux.

Shared address lines are MUX_A0..A2. MUX_EN0 and MUX_EN1 select the 21-key bank. Three mux outputs feed RP2040 ADC0..ADC2 through 6.8 kOhm / 10 kOhm dividers and 1 nF ADC-node capacitors.

Reason: TMUX1208 explicitly supports low-voltage digital control while operating from the 5 V analog rail. Three ADC channels sampled per address reduce the number of sequential acquisition slots to 14 for all 42 keys.

## D-011 - Evaluation board before main PCB

Status: accepted measurement intent; one-piece four-key physical implementation assumption superseded by D-015

> **監査注記（2026-11-08、Issue #205）:** 初期の accepted measurement intent の PO 採択根拠と決定日は未確認。D-015 の物理形態変更、D-017 の後続測定枠組み採択とは区別する。量産前実測の意図を失効させたり実測済みと判定したりする注記ではない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Do not release the 42-key PCB until a four-key Hall evaluation board has measured:
- switch travel curve and polarity,
- usable ADC span and clipping margin,
- noise and repeatability,
- mux settling time,
- adjacent-key magnetic coupling,
- Hall-rail current and turn-on behavior,
- short-term thermal drift.

Reason: Hall switch behavior depends on the switch magnet, Hall sensor, PCB thickness, physical alignment, analog path and firmware timing as one system. Nominal component specifications alone are not sufficient for the production PCB.

D-015 replaces the one-piece four-key physical implementation with a reusable
Main + Evaluation Wing(s). The historical requirement above to physically
validate Hall behavior before releasing the 42-key design remains valid.

## D-012 - PCB layer baseline

Status: accepted

> **監査注記（2026-11-08、Issue #205）:** D-019 は Main に限り4層へ改定。D-021 は代表21キー Wing の独立した2層／ルール採択で、その Amendment は同じ ID の幅条件改定。D-028 は Matrix への適用を明示する。1.2mm厚は維持。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Use a two-layer PCB for the evaluation board and as the current production
baseline. Prioritize JLCPCB's low-cost manufacturing options. Four-layer
capability is not a current project requirement; if it becomes necessary, it
must be reconsidered through a separate design decision and Human Gate.

This layer baseline does not change D-008: both the Hall evaluation board and
the production board retain the 1.2 mm PCB-thickness baseline.

Reason: a two-layer baseline keeps the current evaluation aligned with the
project's low-cost manufacturing objective without treating an unneeded
four-layer capability as an EDA acceptance criterion.

## D-013 - EDA backend evaluation strategy

Status: accepted evaluation baseline

Do not adopt automatic KiCad-to-tscircuit import as the authoritative migration
path. Evaluate a greenfield design written in native TypeScript / TSX, using
stock tscircuit, before implementing the evaluation PCB. The intended flow is:

```text
requirements / datasheets / verified geometry
    -> native TypeScript / TSX
    -> stock tscircuit
    -> 2-layer PCB
    -> Gerber / Drill / BOM / PnP
    -> JLCPCB
```

Before a GO decision, do not introduce a tscircuit fork, Circuit JSON fork, or
custom Gerber exporter. Generated Circuit JSON and Gerber files must not be
edited directly. Repository-owned validation and tests are permitted. Existing
KiCad designs remain available as fallback, reference, and prior-design
evidence, and must not be removed before the migration GO decision.

Reason: the earlier Issue #13 spike proved a reproducible non-interactive setup:
a committed dependency lock, a fresh GitHub Actions `npm ci`, Bun 1.2.22,
tscircuit 0.0.2646, and CI bootstrap all passed. However, PR #16's conversion of
`SW_MX_HE_0deg_1u.kicad_mod` with `kicad-to-circuit-json` 0.0.117 reached
**STOP 1 - FOOTPRINT INTEGRITY**. It preserved the Hall SMD pads, plated
through-hole pad, duplicate pad-number semantics, two NPTH switch holes,
plated/non-plated distinction, mechanical alignment, and the observed Y-axis
inversion, but lost two copper-pour keepout zones. This rejects the import path;
it does not establish that a native tscircuit design is impossible. Native
stock-tscircuit feasibility therefore requires a separate technical gate.

## D-014 - Native tscircuit is the M1 electrical source

Status: accepted

Use native TypeScript / TSX through unmodified stock tscircuit to generate
Circuit JSON for the M1 four-key Hall evaluation board. The Issue #19 Human
Gate is **GO**: Checkpoints A, B, and C demonstrated the required Hall geometry,
source-level electrical connectivity, and two-layer manufacturing pipeline.
The KiCad design is retired as fallback/reference evidence (`EDA-000`), not an
authoritative source and not converter input.

This freezes the M1 electrical architecture; it does not approve placement,
routing, a manufacturing package, an order, or G1. The current evaluation and
production baselines are two copper layers and 1.2 mm thickness.

Reason: the native spike preserved the Hall geometry and keepouts, resolved
real source ports/nets/traces, and produced stock outputs without an importer,
Circuit JSON patch, fork, custom schema, or exporter.

## D-015 - Rev.M1 reusable Main + Evaluation Wing architecture

Status: accepted

Physical Rev.M1 is a new modular design, separate from the permanent frozen
four-key EDA qualification fixture. D-014 remains unchanged as historical native
tscircuit electrical authority for that fixture. C2 electrical graph parity is
accepted PASS; C3 geometry discrepancies remain valid historical evidence, not
resolved by this decision. Exact geometric convergence to the legacy golden is
no longer a JITX adoption criterion. Manufacturer evidence should inform the new
production design; no legacy geometry is corrected in EDA-002C4A (issue #41).

The reusable Main carries RP2040, USB, 3.3 V logic/core power, switched HALL_5V
generation, three RP2040 ADC channels, ADC dividers and filters, the Wing
connection interface, and M1 debug/bring-up facilities. Reuse this Main unchanged
in Rev.A, or with only explicitly approved corrections.

The Evaluation Wing carries Hall sensor positions, TMUX1208, the board-to-board
or cable connection to Main, and switch geometry for pitch/interference tests.
No board or exact connector is designed or selected in C4A.

First-choice Rev.A reuses the accepted Main with a Left 21-key Wing and a Right
21-key Wing, three TMUX1208 devices per Wing. Both Wings are generated from the
same project-owned design definition; separate manufacturing datasets are
allowed. A single reversible left/right PCBA is not required. Future geometry
must be project-owned or explicitly approved; its source approval remains a
later Human Gate. `hardware/layout/**` must not be consumed.

The logical Main/Wing interface includes HALL_5V, GND, MUX_A0/A1/A2, Wing/bank
enable, three analog MUX outputs for production-compatible Wings, and any
additional required control/reference signals identified at interface design.
ADC dividers/filters stay on Main. At D-015 acceptance, exact connector, pin
count/order, shielding, ground allocation and mechanical implementation were
TBD at G0B. D-017 now records the accepted interface and evaluation harness;
final Rev.A cable mechanics remain open.

Compare 17.0, 16.5 and 16.0 mm pitches experimentally for typing feel/mechanical
usability, neighboring-magnet Hall interference, signal range, repeatability,
and practical switch/keycap interference. 16.0 mm is interesting because it may
allow a 21-key Wing inside JLCPCB's low-cost 100 x 100 mm region. Fitting that
region is an optimization target, not a pitch requirement. Magnetic performance
and usability take priority over PCB cost.

Use the [Rev.M1 DFM policy](../hardware/rev-m1/dfm-policy.md): prefer Economic
PCBA where practical, two copper layers, 1.2 mm thickness and SMD on one side.
Prefer Basic, then Promotional Extended parts; minimize unnecessary distinct
Extended types without sacrificing performance. Main + Evaluation Wing within
100 x 100 mm is a cost experiment, with separate orders allowed. No panel is
designed here.

Main reuse is intended to reduce Rev.A risk by retaining the power, MCU, ADC
and analog conditioning path once physically validated, while scaling the sensor Wings. G0A selects an active
EDA through C4B pipeline proof and C4C GO/NO-GO; G0B freezes architecture,
interface and experiments before physical implementation. C4A does not adopt
JITX or create D-016. See [architecture](../hardware/rev-m1/architecture.md),
[interface](../hardware/rev-m1/main-wing-interface.md) and
[evaluation plan](../hardware/rev-m1/evaluation-plan.md).

## D-016 - JITX physical backend NO-GO; native tscircuit resumes as active Rev.M1 EDA candidate

Status: accepted

The [Product Owner decision on Issue #55](https://github.com/ihsinoky/he-piantor-42/issues/55#issuecomment-5991285003)
completes EDA-002C4C / G0A: **NO-GO — JITX physical backend** for Rev.M1 / Rev.A.
JITX is not selected as the active physical EDA backend under the qualified
versions and workflow. Native stock tscircuit resumes as the active forward EDA
candidate/path for physical Rev.M1, subject to G0B and later product,
ERC/DRC and manufacturing gates. This is a project-fit decision, not a claim
that JITX is generally incapable or that routing completion is impossible.

Primary reason: [C4B5's accepted BLOCKED evidence](../hardware/jitx/physical/EDA-002C4B5.md).
Source-level routing worked materially, reducing the historical 147 downstream
unconnected items substantially. The retained multilayer experiment still had
39 downstream unconnected items plus a dangling via. No supported public
headless global multilayer routing workflow was demonstrated in the pinned
JITX environment. The complete, reproducible AI/source-controlled physical-routing
workflow required by this project was therefore not demonstrated. Further
investment in global fanout, layer allocation, via placement, route ordering
and conflict avoidance would require substantial routing strategy/tooling or
interactive work; the PO judged that investment a poor fit for completing the
keyboard. These bounded results do not prove that an expert cannot route the
board or that other placements and strategies cannot succeed.

Accepted positive results remain valid: graph introspection, manufacturer
component modeling, electrical parity, source-controlled design representation,
headless build and verification, and the downstream KiCad/CAM path with known
limitations. Retain all JITX source, manufacturer models, qualification code and
C0-C4B5 evidence unchanged for reference or possible future reevaluation. Carry
forward useful manufacturer-model, DFM, architecture and validation knowledge.

USB NPTH DFM is **OPEN — PRE-ORDER DFM REVIEW REQUIRED**, a separate product
manufacturing risk and not a reason for JITX NO-GO. The generated 1.6 mm
overall-thickness metadata problem remains historical JITX downstream-path
evidence/limitation, not the primary NO-GO reason; that path requires an
independent 1.2 mm finished-thickness handoff.

D-014 remains valid historical authority for the permanent frozen M1 electrical
fixture and is not rewritten. D-015 remains valid and continues to define the
reusable Main + Evaluation Wing architecture. No historical C0-C4B5 verdict
is changed by this adoption decision.

**At D-016 acceptance, G0A was complete and G0B was next / not-ready.**
D-017 below now completes G0B; EDA-003B acceptance remains necessary before
full Rev.M1 implementation. This decision does not authorize physical Rev.M1
implementation. Physical Main/Wing remains unimplemented; at this decision,
G0B acceptance was still required. Native
tscircuit is the forward candidate/path, not an already implemented or
production-qualified physical Rev.M1 design.


## D-017 - Rev.M1 Main/Wing architecture and interface freeze

Status: accepted

> **監査注記（2026-11-08、Issue #205）:** D-024 は GH14 電気契約を維持して2ポートへ拡張。D-033 は Main Rev.4 に限り100mm前提を200mm×2へ置換し、D-034 が保持する。層・ルールの後継は Main が D-019、Wing が D-021、Matrix 評価構成は D-028。G0B 全体の取消ではない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

The [Issue #57 PO GO](https://github.com/ihsinoky/he-piantor-42/issues/57#issuecomment-6010634587)
on 2026-10-06 accepts the [reviewed G0B record](../hardware/rev-m1/g0b-freeze-proposal.md).
**G0B is complete.** The frozen values are authoritative within this boundary;
implementation items explicitly left open remain open. D-014/D-015/D-016 and
historical qualification evidence remain valid.

### Connector and interface

JST GH 14-position: `BM14B-GHS-TBT(LF)(SN)` Main/Wing headers,
`GHR-14V-S` housings, `SSHL-002T-P0.2` contacts. The exact accepted pin allocation
is in [G0B section 3](../hardware/rev-m1/g0b-freeze-proposal.md#3-accepted-exact-14-pin-interface):
`HALL_5V`, six physical GND/return contacts on common `GND`, `MUX_A0`, `MUX_A1`,
`MUX_A2`, `WING_EN`, `MUX_OUT_A`, `MUX_OUT_B`, `MUX_OUT_C`.

Switched `HALL_5V` remains default-off. Each `WING_EN` requires its own explicit
external Main-side hardware pull-down; firmware/internal pulls are insufficient.
The exact resistor value remains implementation work. The evaluation harness
is nominal 100 mm, 14 conductors, wired 1:1.

### Evaluation and current planning basis

Use three pitch-specific Evaluation Wings: **17.0 / 16.5 / 16.0 mm**. Preserve
production-equivalent/full-load electrical coverage, three TMUX1208 / three ADC
path coverage and the 21-sensor full-load/electrical-load path. The reviewed
[G0B coverage, test-access and measurement framework](../hardware/rev-m1/g0b-freeze-proposal.md#6-production-equivalent-mux-and-bank-evidence)
is accepted. Production pitch is not selected.

DRV5055 at 5 V: **3 mA typical / 5 mA maximum**. Planning estimates are
approximately **127 mA per 21-key Wing / 254 mA for 42 sensors / two Wings**.
These are planning estimates, not final USB/system power qualification; MCU,
other loads and startup/inrush remain subject to later verification. The final
Hall sensor is not selected by this planning basis.

### PCB / DFM

Two copper layers, 1.2 mm thickness, SMD one side preferred, and JLCPCB Economic
PCBA preferred where practical. **100 x 100 mm is optimization only.**

**USB NPTH — OPEN — PRE-ORDER DFM REVIEW REQUIRED**

No manufacturing exception or release is approved.

### EDA authority and sequence

Native stock tscircuit remains active forward physical EDA; native TSX remains
authoritative. [EDA-003A](tscircuit-kicad-importer-requalification.md) / merged
PR #59 is accepted as **UPSTREAM_FIX_CANDIDATE**: both copper-pour keepouts were
silently lost, warnings did not report the material loss, and rounded-pad
corner radius was incorrect. Current KiCad footprint importer reuse is **NOT
approved**. KiCad assets remain reference / secondary evidence. Future importer
reuse requires separately accepted fidelity evidence after fixes.

**G0B accepted -> EDA-003B representative stock-tscircuit physical/routing proof
-> if accepted, full Rev.M1 implementation.** EVT-002's G0B prerequisite is
satisfied; full implementation is not yet active. No schematic/PCB/manufacturing
package completion is claimed.

### Remaining open

Production key pitch; final Hall sensor choice; final Rev.A cable mechanics/length;
exact `WING_EN` pull-down resistor; final placement; PCB routing; representative
stock-tscircuit routing capability; USB NPTH manufacturing disposition; final
USB/system power budget; manufacturing release. Planning values do not become
final production requirements.


## D-018 - Bounded alternate physical backend qualification planning

Status: accepted PO planning decision; qualification execution not authorized

The [Issue #71 PO Human Gate comment](https://github.com/ihsinoky/he-piantor-42/issues/71#issuecomment-6046244229)
on 2026-10-07 approves decision recording, documentation/Dashboard alignment,
a bounded qualification plan and a draft of the next execution Issue body.
It approves ending additional product-track exploration of the internal
tscircuit router evaluated in EDA-003F. The accepted EDA-003F result remains
**INTERVENTION_UNSAFE_REGRESSION**, terminal **K1**: zero required unrouted,
but two wrong-net copper components. Neither reduced diagnostic counts nor
signature disappearance establishes a safe improvement.

Retention of the tscircuit frontend is still being evaluated; it has not been
abandoned. **Candidate B is the first qualification candidate, not an adopted
backend**: native TSX -> genuinely unrouted Circuit JSON -> KiCad -> DSN ->
local headless Freerouting -> SES -> KiCad verification/manufacturing.
Prefer existing converters and public APIs. No private API, permanent fork,
large custom interchange implementation or new manufacturing exporter is
approved. A and C remain comparison candidates, with no automatic fallback.

The first Main evaluation has a **two-workday engineering-effort cap**, including
preparation, interchange and reconciliation. Permit one initial Main routing
run and one fresh confirmation only if the first passes. Preserve components,
connectivity, placement, outline, two copper layers, 1.2 mm thickness and the
unchanged **0.20 mm material-clearance requirement**. Stop on material transfer
loss, headless failure, shorts, incomplete routing, targeted physical violations,
non-reproducibility, excessive adapter work or exceeded budget. Main must pass
before Wing/export work advances. Candidate/placement changes, retries/tuning
or exceptions require a new PO decision.

Issue #71 authorizes **documentation and planning only**. Actual qualification
requires a separate **PO-created execution Issue** and a subsequent **PO
instruction after its number is confirmed**. Full Rev.M1 implementation,
backend adoption and ordering remain blocked. CI success cannot pass these
gates. Existing G0A/G0B decisions remain completed; no Human Gate is reopened
or newly passed by Codex.

D-014 remains historical electrical authority for the permanent frozen fixture.
D-015/D-017 Main/Wing architecture and interface, D-016 JITX physical backend
NO-GO, all historical verdicts and design/evidence bytes remain unchanged.
Production **tscircuit 0.0.2646** remains pinned. **USB NPTH OPEN — PRE-ORDER
DFM REVIEW REQUIRED** remains a product risk with no manufacturing exception.
Production pitch is unselected; final Hall choice, Rev.A cable mechanics,
exact WING_EN pull-down, final placement/routing and USB/system power remain
open. This forward planning decision supersedes the old future EDA-003B
sequence without rewriting D-016/D-017's historical authority.

See the [bounded qualification plan](alternate-physical-backend-qualification-plan.md)
and [execution Issue body draft](alternate-physical-backend-main-qualification-issue-draft.md).


## D-019 - Rev.M1 Main four-layer and 0.10 mm design-rule baseline

Status: accepted

The [Issue #123 PO decision](https://github.com/ihsinoky/he-piantor-42/issues/123)
on 2026-11-04 revises D-012 for **Rev.M1 Main only**. Use four copper layers:
**F.Cu signal / In1.Cu GND plane / In2.Cu signal / B.Cu signal**, with
**1.2 mm** finished PCB thickness. Use **0.10 mm trace width / 0.10 mm
clearance** and **0.60 mm via diameter / 0.30 mm drill** as the design-rule
baseline. This replaces the Main layer/rule assumptions retained in
D-015/D-017/D-018 without rewriting their historical records. D-008's 1.2 mm
thickness baseline is unchanged.

Reason: [Issue #117](https://github.com/ihsinoky/he-piantor-42/issues/117)
([results](issue-117-four-layer-main-and-wing-outlook.md)) left 26 unrouted
with fab_router and 28 with KRT at four layers / 0.20 mm.
[Issue #119](https://github.com/ihsinoky/he-piantor-42/issues/119)
([results](issue-119-promising-tools-relaxed-conditions.md)) left one unrouted
with KRT and 19 with fab_router at four layers / 0.127 mm; Freerouting left
27 and also violated the width requirement.
[Issue #121](https://github.com/ihsinoky/he-piantor-42/issues/121)
([results](issue-121-full-auto-conditions.md)) completed automatic routing
with KRT at four layers / 0.10 mm and the unchanged 0.60/0.30 mm vias:
zero unrouted and all four independent metrics zero (required unconnected,
wrong-net contact, physical violations, unexplained transfer changes).
The JLCPCB instant quotation checked on 2026-11-04 for **four layers,
48 x 44 mm, 1.2 mm, five boards** priced the **bare PCBs at USD 8.00**, with
no fine-trace surcharge for 0.10 mm, as recorded in the PO decision above.
This is bare-board quotation evidence, not a total PCBA/order price or a
manufacturing release.

Wing layer construction and design rules have not been evaluated under these
conditions and are outside this decision. Do not extend the Main baseline
to Evaluation Wings or Rev.A Wings.

**Undecided order specifications:** via-in-pad / paste-opening disposition
(the 25 observations in Issue #121 are manufacturing notes, not DRC violations)
and the assembly process for USB J1's PTH retention legs (to be checked in
[Issue #124](https://github.com/ihsinoky/he-piantor-42/issues/124)). This decision
selects neither specification nor process; pre-order manufacturing review
remains required.

## D-020 - Representative 21-key Wing 100 x 100 mm requirement relaxation

Status: accepted PO decision (2026-11-05)

The PO decision in [Issue #127](https://github.com/ihsinoky/he-piantor-42/issues/127)
on **2026-11-05** relaxes the **100 x 100 mm requirement for the representative
21-key Wing only**. Preserve the Piantor layout, the product premise based on
[D-001's geometry foundation](#d-001---one-piece-geometry), and accept these
measured design outlines:

| Pitch | Accepted representative Wing outline (W x H) |
| --- | --- |
| 16.0 mm | 110 x 100 mm |
| 17.0 mm | 116.5 x 104.75 mm |

Reason: both Piantor-based outlines exceed 100 x 100 mm. Preserving the Piantor
layout takes priority over fitting that area. These are measurements of the
generated outline vertices, not physical-board measurements; see the
[Issue #127 design record](issue-127-wing-design.md).
The historical 100 x 100 mm target in the [evaluation plan](../hardware/rev-m1/evaluation-plan.md#cost--geometry)
is **superseded for this representative Wing** by the accepted dimensions above.

This decision does not affect the dimensions of the **3 x 3 pitch-evaluation
Wings**. The independent **load21** configuration (3 x 3 plus 12 Hall-only
sites) provides electrical full-load verification coverage. Production pitch
selection remains a later measured-results/G2 decision.

This records dimensional acceptance only. Design data and generated artifacts,
including the native 100 mm fab constraint, are unchanged; routing, DRC and
manufacturing approval are not established by this decision.


## D-021 - Rev.M1 Wing two-layer and 0.10 mm design-rule baseline

Status: accepted PO decision (2026-11-05); amended 2026-11-05 (see
[Amendment](#d-021-amendment-2026-11-05-trace-width-classes))

The PO decision for [Issue #135](https://github.com/ihsinoky/he-piantor-42/issues/135)
on **2026-11-05** adopts the following design and manufacturing baseline for the
**Rev.M1 Wing (representative21, both 16 mm and 17 mm pitches)**: **two copper
layers**, **1.2 mm** finished PCB thickness, **0.10 mm trace width / 0.10 mm
clearance**, and **0.60 mm via diameter / 0.30 mm drill**. Automatic routing
under these conditions is demonstrated with KiCad Routing Tools (KRT,
escalation off).

This is a **Wing-side decision independent of
[D-019](#d-019---revm1-main-four-layer-and-010-mm-design-rule-baseline)**, which
sets the Main four-layer baseline. D-019 does not extend to Wings and this
decision does not alter Main; the two baselines are cross-referenced but decided
separately.

Reason: [Issue #131](https://github.com/ihsinoky/he-piantor-42/issues/131)
([results](issue-131-wing-condition-search.md)) completed full automatic routing
with KRT at both pitches with all four independent metrics zero (required
unconnected, wrong-net contact, physical violations, unexplained transfer
changes). [Issue #133](https://github.com/ihsinoky/he-piantor-42/issues/133)
([results](issue-133-wing-cost-check.md)) confirmed no additional cost: bare
PCBs for five boards are **USD 9.30 (16 mm)** and **USD 9.90 (17 mm)**, **USD
19.20** for both pitches. This is bare-board quotation evidence, not a total
PCBA/order price or a manufacturing release.

Reservations:

- Whether a Keyboard Design surcharge applies stays **undetermined until the
  manufacturer's file review**.
- Trace-width manufacturing tolerance is **±20%** (JLCPCB official statement).

The 3 x 3 pitch-evaluation Wings and Rev.A Wings are not covered. Production
pitch selection remains a later measured-results/G2 decision, and pre-order
manufacturing review remains required.

### D-021 Amendment (2026-11-05): trace-width classes

Status: accepted PO decision (2026-11-05), amends the original conditions above
([Issue #143](https://github.com/ihsinoky/he-piantor-42/issues/143)). The
original text above (uniform 0.10 mm trace width; PR #132 / #136) is retained
as history and is superseded only for trace width.

Changed: the trace-width condition changes from "uniform 0.10 mm" to a class
split: **signal 0.10 mm / power (HALL_5V and GND) 0.30 mm**.

Unchanged: two copper layers, **1.2 mm** PCB thickness, **0.60 mm via diameter
/ 0.30 mm drill**, **0.10 mm clearance**, and automatic routing demonstrated
with KRT (escalation off).

Reason: the demonstration in
[Issue #141](https://github.com/ihsinoky/he-piantor-42/issues/141) (PR #142)
showed all four independent metrics zero at both pitches, and the voltage drop
at the datasheet-table maximum load had positive margin in every case against
the recommended lower limit of 4.5 V.

Reservations carried over unchanged:

- Whether a Keyboard Design surcharge applies stays **undetermined until the
  manufacturer's file review**.
- Trace-width manufacturing tolerance is **±20%**.

This records the decision only; design data, board data and other documents are
unchanged.

## D-022 - Rev.M1 Main order specifications: POFV vias and J1 Economic PCBA

Status: accepted PO decision (2026-11-05)

> **監査注記（2026-11-08、Issue #205）:** D-029 の POFV 不要判断は Matrix Rev.3 限定で、この旧 Main 仕様を取り消さない。Main Rev.3 の撤回提案 D-030 は未確認（PO 判断待ち）。D-033 は Main Rev.4 の J1 を UDB に分離し、同版の通常 tented／非POFVは業者 DFM 待ちの提案として記録する。旧版や UDB 全体の工程へ一括適用しない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Per the PO decision of 2026-11-05 ([Issue #145](https://github.com/ihsinoky/he-piantor-42/issues/145)),
this decision **finalizes the two order specifications that
[D-019](#d-019---revm1-main-four-layer-and-010-mm-design-rule-baseline) left
undecided**. The basis is the investigation in
[Issue #137](https://github.com/ihsinoky/he-piantor-42/issues/137)
(PR #139, merged; [report](issue-137-main-manufacturing-review-prep.md)).

1. **Via treatment:** explicitly specify **epoxy-filled and copper-capped vias
   (POFV)** at order time for vias in pads (25 locations, centered on the 23
   where the hole falls on a mounted-component pad). The routing demonstrated in
   [Issue #121](https://github.com/ihsinoky/he-piantor-42/issues/121) is kept;
   **no design-side via avoidance is made**.
2. **USB J1 assembly:** mount the SMD terminals and the four PTH retention legs
   **together in the same Economic PCBA order**. The hand-soldering process fee
   (USD 0.0164 per joint + USD 3.58 per order, **USD 3.9080 for five boards**)
   is already included in the [Issue #124](https://github.com/ihsinoky/he-piantor-42/issues/124)
   estimate. **No move to Standard PCBA.**

Items to confirm at order time:

- The POFV surcharge for four layers / five boards.
- How the manufacturer's supported via size is stated (outer diameter or hole
  diameter) and whether our 0.60 mm / 0.30 mm vias qualify.
- The final scope of vias subject to filling.
- J1's PTH legs and NPTH holes are **excluded** from filling.

D-019's other content is unchanged. This records the decision only; it is not
a manufacturing release or an order, and design data, board data and other
documents are unchanged.

## D-023 - Rev.M1 Main mounting revision: plan A, retained 48 x 44 mm outline

Status: accepted PO decision (2026-11-06)

> **監査注記（2026-11-08、Issue #205）:** D-024 の第2ポート、D-025 の外形変更では4穴を維持する。D-033 は Main Rev.4 に限り三角形／3穴へ置換する。旧版の4穴記録を Rev.4 の穴数として使わない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Per [Issue #155](https://github.com/ihsinoky/he-piantor-42/issues/155), adopt
**plan A** from [Issue #153 Stage 1](issue-153-main-mounting-stage1.md#2-第一案a48×44mm4穴部品ビア固定)
for reuse of Main in ver.A: retain the **48 x 44 mm** outline
(KiCad absolute X76–124 / Y78–122) and add four **non-plated Ø2.2 mm**
mounting holes in a non-rectangular pattern:

| Hole | KiCad absolute X, Y (mm; top view, X right, Y down) |
| --- | --- |
| H1 | 79, 92 |
| H2 | 121, 81 |
| H3 | 79, 119 |
| H4 | 102, 111.5 |

Reserve **Ø5.0 mm on every copper layer**, prohibiting tracks, vias and copper
pour. NPTH holes carry no net; use the Wing rule-area treatment from #131 so
the mechanical NPTH itself is not reported as a prohibited copper pad. Check
existing copper pads independently. Preserve all existing components, nets,
J1/J2 positions and the electrical interface. Use the #121 qualified PCB and
its corresponding input project as the revision baseline.

The basis is #153 §2 and §5 and its
[plans.json](../hardware/kicad/qualification/issue-153-main-mounting-stage1/plans.json):
no component, pad or existing via intersects the nominal reservations; three
segments (VBUS, WING_EN, GND) require rerouting and the GND plane requires
refilling. Try local rerouting first, then at most the explicitly scoped full
reroute within Issue #155's timebox. Retain **D-019** routing/stackup conditions
and **D-022** POFV and J1 Economic PCBA specifications; reclassify via treatment
after routing rather than carrying forward the old counts as new measurements.

Candidate fastening uses M2 through screws and insulating spacers, with head,
washer and contacting boss projected diameter **at most Ø4.5 mm**, no countersink.
Actual tolerances, tightening, non-rectangular support under J1/J2 insertion
loads, tool access and underside solder/boss clearance remain mechanical
validation items. This adopts the layout; qualification and manufacturing
review remain required. It does not authorize ordering, billing or merge.

## D-024 - Rev.M1 Main two-Wing interface and plan A / plan C fallback

Status: accepted PO scope decision (2026-11-06); implementation remains subject
to the mechanical gate and independent qualification

> **監査注記（2026-11-08、Issue #205）:** 案A配置は D-025 の案C採択へ、機構の先行ゲートは D-026 の設計先行方針へ、入力境界は D-027 へ部分更新。D-033 は Main Rev.4 の外形／UDB／200mmを更新する。GH14 pin配置・共通バス・独立enableは継承する。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

[Issue #160](https://github.com/ihsinoky/he-piantor-42/issues/160) adopts the
interface proposed in [Issue #157 §2–4](issue-157-main-dual-wing-stage1.md)
as a two-Wing extension of D-017. J2 is L/Bank0; added J3 (`J_WING_R`) is
R/Bank1. Both use BM14B-GHS-TBT(LF)(SN), GHR-14V-S and SSHL-002T-P0.2.
Preserve the existing G0B pin allocation: pin1 HALL_5V; pins2/4/8/10/12/14
common GND; pins3/5/6 MUX_A0/A1/A2; pins9/11/13 MUX_OUT_A/B/C; pin7 is
the respective independent enable. Reinforcement lands remain mechanical NC.
No GND contact becomes an ID or other signal.

Share address and the three raw MUX buses, retaining the existing three
divider/filter/ADC paths. Feed both Wings from common HALL_5V with two branches
near U5 output, not a thin J2 daisy chain or external Y cable. U5 and
HALL_PWR_EN (U1.9/GPIO7, R7 100kΩ) remain the common default-off power control.
Existing J2 WING_EN is logical MUX_EN0 (U1.7/GPIO5, R6 100kΩ).
J3 pin7 uses new MUX_EN1 at U1.8/GPIO6 with a new explicit 100kΩ external
pull-down; remove that pin's source NC declaration when implementing it.
Check leakage/noise and transitions before accepting the pull-down value.

Firmware must disable both banks before address/bank changes, wait for actual
output disable and address settling, then enable only one bank and wait for
ADC settling. Simultaneous enables are prohibited. Reset, unstable power,
suspend and faults require both banks off. Verify 2 banks × 7 addresses ×
3 ADC channels, single-Wing operation and L/R calibration mapping. Enable
selection does not turn off Hall power or halve the supply load.

Use one nominal 100mm, 14-individual-wire, fully 1:1 representative G0B harness
per port, with all six returns. Same-type connectors do not mechanically
exclude L/R interchange: label both ends, constrain the case paths and verify
all 28 circuits and left/right key identity during assembly. Longer/asymmetric
product harnesses need renewed power and settling evaluation. Hot-plug is
not qualified; initial evaluation uses power-off mating/unmating.

The adopted first placement is **plan A: J3=(105,81), 0°, 48×44mm**.
Retain D-023's four NPTHs, coordinates and all-copper-layer Ø5 reservations,
J1/J2 positions and existing components. The exception to D-023's electrical
preservation is limited to this approved second port, enable/pull-down and
necessary power/signal routing. Verify actual housing, cable bends, latch,
finger/tool access and fastening tolerances. If plan A cannot be established
or presents too many disadvantages, **record the evidence, propose plan C
and stop**; do not force the layout or shrink an unverified service envelope
to declare success. Plan C is J3=(105,73), 0°, X76–124/Y70–122 (48×52mm),
retaining the four holes. It is a fallback proposal requiring PO approval
before changing the outline, not an automatically adopted board revision.

Plan for 127mA per Wing / 254mA total and also evaluate the #141
11mA-per-sensor sensitivity envelope. Reduce Main power-path resistance;
simple branching of the current thin path is insufficient. Use actual routed
common and branch supply/return resistance, harnesses and Wing networks to
show the farthest sensor remains at least 4.5V over the declared conditions;
do not substitute TPS22919's current rating for USB or local-voltage evidence.
Identify any unachievable envelope instead of relaxing it. Check startup,
ground sharing, address loading, bus contention, ADC noise and settling.

D-019 remains four layers / 1.2mm, signal width and clearance 0.10mm,
via 0.60/0.30mm, In1.Cu GND plane. Deliberately wider power paths implement
the low-resistance requirement; do not reduce any minimum, change layer
assignment or enable escalation. Freeze routing scope and attempt/time
limits before routing; no unbounded retry. Requalify all nets against the
input project with all four independent metrics zero. Regenerate and
reconcile manufacturing data, reclassify actual revised vias under D-022's
epoxy-fill/copper-cap POFV policy, retain J1's same Economic PCBA process,
and update BOM/CPL and quotation evidence only after the applicable gates.
Neither this decision nor prior-board qualification qualifies a new revision
or authorizes manufacturing release, ordering, billing or merge.

## D-025 - Rev.M1 Main two-Wing plan C outline and J3 placement

Status: accepted PO decision (2026-11-06)

> **監査注記（2026-11-08、Issue #205）:** 機構確認を本作業の先行ゲートとする条件は D-026 で後段へ移された。外形／穴／配置は Main Rev.4 の範囲で D-033 へ置換する。機構確認の合格を意味しない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Per [Issue #163](https://github.com/ihsinoky/he-piantor-42/issues/163), adopt
**plan C** following the [Issue #160 mechanical gate](issue-160-main-dual-wing-stage2.md):
extend Main north by **8 mm** to **48 x 52 mm**, KiCad absolute
**X76–124 / Y70–122**, and place **J3 = (105,73), 0 degrees**.
This supersedes D-024's initial plan A placement and the requirement to obtain
PO approval before adopting that specific plan C outline.

Retain D-023's four mounting holes, their coordinates and all-layer diameter
5 mm copper reservations. Preserve J1/J2 and existing component coordinates.
D-024's electrical interface remains adopted: common Hall power, address and
three ADC paths, independent enables with MUX_EN1 at U1.8/GPIO6 and a new
100 kohm pull-down, and two power branches near U5 output. D-019 routing and
D-022 POFV / J1 Economic PCBA conditions remain in force.

Outline adoption does not establish mechanical or electrical qualification.
Issue #163 must concretize screw/tool handling, latch release, cable height
and the insertion/extraction load on the north overhang, reduce and evaluate
the routed power resistance, and independently requalify every net before
manufacturing outputs or quotation can be accepted for the revised board.
If the conditions cannot be established, record the state and stop without
relaxing conditions or unbounded retries. This decision authorizes no order,
charge, manufacturing release or merge.

## D-026 - Main two-Wing implementation: design-first mechanics and regulated 5.2 V

Status: accepted PO scope decision (2026-11-06); electrical implementation and
qualification are not established by this decision

> **監査注記（2026-11-08、Issue #205）:** D-027 は変換器入力4.75V要求を Main USB コネクタの入力範囲へ置換する。5.2V方式、127mA/Wing、出力・抵抗目標は維持。Main Rev.4 の形状と200mmハーネスは D-033 に従う。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Per [Issue #167](https://github.com/ihsinoky/he-piantor-42/issues/167), retain
D-025 plan C: X76–124 / Y70–122 (48 x 52 mm), J3=(105,73), 0 degrees,
four fixed mounting holes with their all-layer diameter 5 mm reservations,
and all existing component coordinates. Adopt mechanical policy **(b), design
first**. The ver.A enclosure must provide support near J3; measure GH latch
operation and insertion/extraction forces early on M1 hardware. These physical
checks remain downstream verification items and are **not gates for Issue
#167**. This supersedes the physical-mechanics gates in D-024/D-025 for this
work, without declaring those checks passed.

Adopt [Issue #165's recommendation](https://github.com/ihsinoky/he-piantor-42/pull/166):
a regulated **5.2 V rail**, using a TPS63070-class buck-boost in **forced PWM**,
followed by the common default-off U5 and two low-resistance power branches
near its output. D-009's direct switched-VBUS supply is superseded for this
revision. Retain D-024's interface, common address/raw ADC buses and independent
enables: GPIO5/WING_EN is logical MUX_EN0; GPIO6/U1.8 is MUX_EN1 with an
explicit 100 kohm pull-down and its previous NC declaration removed when
implemented. HALL_PWR_EN/GPIO7 and its external pull-down retain common
default-off control. Disabling a MUX bank does not reduce the Hall supply load.
Lower Wing conductor resistance remains a ver.A Wing design requirement;
this Issue implements the Main side only.

The adopted design load is **127 mA per Wing**, continuously supplied on both
ports. The farthest sensor target is **4.60 V**, retaining 100 mV above the
4.5 V lower limit for unmodelled effects. Target extracted Main common and
per-branch loop resistances of **at most 50 milliohm each**. Retain the #165
5.2 V rail tolerance target of +/-2% and downward ripple/transient budget of
50 mV; verify high-side and startup limits as well. Include the inherited
100 mm harness/contact, width-minus-20% and 125 degrees C resistance
sensitivities without presenting them as a whole-product ambient guarantee.
The **11 mA per sensor envelope is recorded as stress only**, outside the
adopted guarantee; it must not replace or reduce the 127 mA design load.

Demonstrate **4.75 V at the converter input**, accounting for upstream USB
losses and other Main loads, and reconcile total current with USB permission
before claiming the supply qualified. The value is a requirement to establish,
not an assumed USB source guarantee. Final component selection, actual routed
resistances, startup, suspend, reverse feeding, noise and ADC settling require
their own evidence. D-019 and D-022 remain unchanged: no width/clearance/layer
or escalation relaxation, bounded routing, independent all-net qualification
with all four metrics zero, regenerated manufacturing data, actual-via POFV
classification and J1's same Economic PCBA process. If electrical conditions
cannot be established, record the state and stop. No order, charge,
manufacturing release or merge is authorized.

## D-027 - Main USB input requirement at the board connector

Status: accepted PO requirement redefinition (2026-11-06)

Per the [Issue #167 resume instruction](../hardware/kicad/qualification/issue-167-main-dual-wing-stage2/resume/instructions-167-resume.md),
replace D-026's requirement to demonstrate 4.75 V **at the converter input**.
The previous run established that a USB source at its permitted 4.75 V lower
limit cannot deliver 4.75 V after any positive cable/contact/board resistance
under load. This was a requirement-location problem, not evidence that a
buck-boost cannot regulate below 4.75 V. Preserve that run and its input-budget
evidence; its stop is superseded only by this explicit PO decision.

Define input at the **Main USB connector**, referenced to local connector GND.
For configured high-power USB 2.0 operation, use **4.50–5.25 V**: USB 2.0
Revision 2.0 sections 7.2.1.4 and 7.2.2 specify the 4.75 V upstream lower
limit and maximum detachable-cable drops of 125 mV on VBUS and 125 mV on GND;
4.75 - 0.125 - 0.125 = 4.50 V at the device. The 4.40 V enumeration condition
and Figure 7-47's low-power path must not be confused with a grant to draw
500 mA from a bus-powered low-power hub. Subtract the implemented Main input
path drop separately when checking converter operating range and current.
A USB-C connector and CC pull-downs do not themselves grant extra current.

Across this input range, retain the **5.2 V rail +/-2%** accuracy requirement
and **50 mV per-side ripple/transient budget**. At **127 mA per Wing**, show
converter input current plus all other Main loads within the **configured
USB allowance of 500 mA**, with explicit maximum-load estimation assumptions
and evidence. Configuration permission is required before enabling the
converter, U5 or either MUX; reset, unconfigured and suspend states must keep
them off. Distinguish guaranteed component limits, engineering allocations,
and unmeasured prototype behaviour. A typical efficiency curve alone is not
a guaranteed worst-case current bound.

The output guarantee is unchanged: farthest sensor **4.60 V design target**
at the design load, inherited harness/contact/copper-temperature sensitivities,
and Main common/branch loop resistance targets of at most 50 milliohm each.
The 11 mA-per-sensor envelope remains stress-only. D-025/D-026 geometry,
mechanics policy (b), forced PWM, common default-off U5 and two low-resistance
branches remain adopted. D-019's routing conditions and bounded attempts,
all-net independent four-zero qualification, regenerated manufacturing data,
D-022 POFV classification and same Economic PCBA process for J1 remain
mandatory. No relaxation of output targets, unbounded retry, order, charge,
manufacturing release or merge is authorized.
## D-028 - Dual-pitch Matrix Rev.2 evaluation board (naming per Issue #179 convention)

Status: accepted PO scope decision (2026-11-06), per
[Issue #178](https://github.com/ihsinoky/he-piantor-42/issues/178)
(corrected body: 16 mm and 17 mm; the old issue title is not the specification)

Board names follow the naming convention of Issue #179 (phases and board
revisions are separate; M1 names the evaluation phase only). The boards in
scope are **Main Rev.2 (two Wing ports), Matrix Rev.2 (this evaluation
board), and Wing Rev.1 (the left/right 21-key boards)**. The matrix board measures
Hall-effect interaction while multiple keys are pressed and compares key pitch;
it does not select a production pitch or qualify magnetic behaviour by geometry
alone. The 16.5 mm variant is outside this scope.

Replace the two separate pitch9 evaluation candidates (Matrix Rev.1) for this evaluation
with **one board carrying a 16 mm 3 x 3 field (9 keys) and a 17 mm 3 x 3 field
(9 keys), 18 keys total**. Keep three TMUX1208 banks. Bank A/B/C serves the
same column A/B/C in both fields: addresses 0/1/2 are the three rows of the
16 mm field, addresses 3/4/5 the three rows of the 17 mm field. S7/S8
(addresses 6/7) and the physical NC pin remain unconnected. Keep the D-017
GH14 interface, including all six GND contacts, common address/enable and
three analog outputs; do not add or repurpose interface pins.

Target at least **34 mm between the nearest key centres of different fields**;
report the achieved distance and native-board basis. Preserve each field's
unmodified 16/17 mm pitch. Mounting fixtures, magnet height and actual magnetic
isolation remain physical evaluation items.

For this matrix board, explicitly apply the D-021 amended routing conditions:
**2 copper layers / 1.2 mm, signal 0.10 mm, HALL_5V and GND 0.30 mm,
clearance 0.10 mm, via 0.60/0.30 mm, KRT escalation off**. This extends those
conditions to this evaluation board despite D-021's historical exclusion of
separate pitch9 boards; it does not alter the representative21 baseline.
Require independent all-net qualification with all four metrics zero and
Gerber plus JLCPCB-format PCBA BOM/CPL from the qualified revision.

The implementation and evidence are in
[Issue #178 report](issue-178-m1-matrix-board.md). Passing routing/DRC does not
establish magnetic interaction, harness/ADC settling, manufacturer PCBA
acceptance or manufacturing release. No order, charge or merge is authorized.

## D-029 - Matrix Rev.3: keep every via clear of component pads; no POFV

Status: accepted PO design policy (2026-11-06), per
[Issue #182](https://github.com/ihsinoky/he-piantor-42/issues/182).

For the matrix board, **do not overlap any component copper pad with a via**,
including bare testpads, NC lands and connector reinforcement pads. Require
**at least 0.10 mm from every via's outer copper annulus to every pad's copper**,
irrespective of net. Independently audit every via and retain its minimum gap.

**Matrix Rev.3 does not require epoxy filling or copper capping (POFV)** because
its qualified routing meets that condition. This supersedes the Matrix Rev.2
fabrication note requiring all 146 vias to be filled/capped, only for the Rev.3
data package. It does not change Main's D-022 via treatment or retroactively
qualify Rev.2 artwork. Ordinary plated through vias and inherited mask tenting
are retained; do not use the Rev.2 artwork with the Rev.3 process note.

Keep Rev.2's component placement, board outline, GH14 interface and electrical
configuration. Retain D-021 unchanged: **2 copper layers / 1.2 mm; signal
0.10 mm; HALL_5V/GND 0.30 mm; clearance 0.10 mm; via 0.60/0.30 mm; KRT
escalation off**. Require all four independent all-net qualification metrics
zero, plus the all-via pad audit, before regenerating manufacturing data.

The [Rev.3 report](issue-182-matrix-rev3.md) records the qualified result and
manufacturing evidence. Manufacturer DFM and assembly orientation review remain
later release tasks. This decision authorizes no order, charge or merge.

## D-030 - Main Rev.3 via relocation to remove the POFV design requirement

Status: Issue #185 implementation proposal; pending PO review / merge (2026-11-06)

> **監査注記（2026-11-08、Issue #205）:** **未確認（PO 判断待ち）**。実装は PR #187（f04ef1b7）でマージ済みだが、POFV 要求撤回の方針採択は PO の明示確認が未了。Issue #205 と PMO 引継ぎに従い Accepted にしない。採択日も未確認。D-033 は別版の判断であり、本提案の遡及採択ではない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Per [Issue #185](https://github.com/ihsinoky/he-piantor-42/issues/185), Main Rev.3
relocates the 35 vias that failed the [Issue #183 audit](https://github.com/ihsinoky/he-piantor-42/pull/184)
from the qualified Main Rev.2 board in PR #176. All 66 footprint positions and
orientations, existing 693 track segments and all 113 via identities are retained.
The 33 straight-connection candidates are implemented first, followed by the two
local connection cases at C5.2/GND and C4.1/V3V3. No whole-board routing is used.

The [Issue #185 report](issue-185-main-rev3.md) records all four independent metrics
at zero across all 44 nets after GND zone refill. All 113 vias have annulus-to-pad
copper clearance at least 0.10 mm, including same-net and bare test pads. Via
copper and drills overlap neither paste layer. The extracted 125°C / track-width
−20% model gives common loop **41.135 mΩ**, J2 branch **24.834 mΩ**, and J3 branch
**26.095 mΩ**, preserving the 50 mΩ common/branch targets. These are model values,
not finished-board resistance or operating-performance guarantees.

For this qualified Rev.3 package, propose removing D-022's **epoxy-filled and
copper-capped POFV** order requirement: there are no remaining via-in-pad sites.
Keep the exported solder-mask settings and request ordinary tented vias, subject
to manufacturer DFM acceptance. This applies only to the new Rev.3 package;
D-022 continues to describe the previous boards. Keep D-022's J1 SMD contacts and
four PTH shell legs in the same Economic PCBA process. D-019 remains four layers,
1.2 mm, minimum track/clearance 0.10 mm and via 0.60/0.30 mm, with In1.Cu GND.

Regenerated Gerber/drill/paste/BOM/CPL and CAM checks accompany the proposal.
This change does not adopt quotation-only substitute parts, guarantee a cost
reduction or constitute manufacturing release. Vendor acceptance, revised
quotation, material minima, procurement and physical validation remain separate.
No order, charge or merge is authorized or performed.

## D-031 - Knowledge recording: ADR, Finding Records, and promotion

Status: accepted PO decision (2026-11-07); piloted in this project

Knowledge in this project is kept in three layers:

- **Judgments** continue as ADR in this file (D-xxx). Only significant
  decisions record options, rejection reasons and verification method in
  full. Finalized records are not edited; a change supersedes the old
  record.
- **Empirical findings** are recorded in
  [findings.md](findings.md) — a single ledger at first, split into
  `docs/findings/NNNN-*.md` when it grows. Every entry requires: a
  conclusion with confidence and trial count; the conditions tried (exact
  tool versions, target commit, parameter ranges); failed attempts (one
  line each); a validity scope (untested ranges, assumptions, invalidation
  conditions, re-verification triggers); evidence links (raw logs live in
  Issues/PRs and are not duplicated); and a `Promoted to` field.
- **Lessons** are not kept as a separate register. When rework occurs, the
  process that would have prevented it is written as a process definition
  (for steps needing judgment) or a skill (for steps an agent executes);
  the Finding keeps only its `Promoted to` reference.

Not maintained: a lessons register, AAR, postmortem documents, design
doc/RFC, runbook, and tech radar (the last is trigger-based only).

## D-032 (draft) - Wing Rev.2 baseline (Issue #194)

Status: **Draft for PMO review; not an order or production release**.

> **監査注記（2026-11-08、Issue #205）:** **2026-11-07、PR #195 の PO マージゲートで採択済み。その後 D-034 で部分置換。** Issue #205 と PMO 引継ぎを a313ca4f／Phase B 報告書に照合した。旧 Draft 表記と見出しは履歴／アンカー維持のため保存する。外形、GH／サービス部品、南側穴、100mm前提は D-034 へ。キー中心、Hall姿勢、locator等の継承条件は有効。製造GOではない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Adopt the approved Phase A Stage 1 key centers and thumb poses, C0=0 degrees,
with separate left/right 21-key boards at both 16 and 17mm pitch. Outlines have bounds
117.2x82.698516mm (16mm) and 123.2x86.698516mm (17mm). Per the PO decision
on 2026-11-07, trim the south edge to the full switch-envelope limit and
chamfer the south inner corner by 3.956/3.928mm from the former corner.
Move the outer south mounting center with the edge and move the inner south
center north by 15.8mm, preserving the fixed coordinate frame and all key
centers. See the exact five-vertex contours and four mounting centers in
the Issue #194 report and generated case CSVs. All 21 DRV5055 DBZ
sensors and their local 100nF capacitors are on the bottom. MUX/GH14 remain on
top. Native bottom transformations preserve the physical pin map. Calibrate
active point to land origin by F=K-R(theta)delta, delta=(0,0)mm nominal,
using TI Rev.C Figure6-5 and the body-centered Wing land; device XY tolerance
+/-0.05mm remains separate.

Adopt nominal locator pairs +/-5.08mm in the key frame and completed NPTH
1.70+/-0.05mm from the Jade Pro manufacturer's drawing grid. This design
adoption does not certify physical fit: no fabricated Jade Pro fit data was
available. Complete a sample fit and supplier tolerance review before ordering.
Keep D-017's GH14 pin map, six GND conductors, 100mm 1:1 harness, 3x7 MUX
assignment, S8 NC and independent Main enable control.

D-021 applies: two copper layers, 1.2mm PCB, signal tracks >=0.10mm,
HALL_5V/GND tracks >=0.30mm, clearance >=0.10mm, ordinary through vias
0.60/0.30mm. Supplementary HALL_5V front and GND rear pours implement the
Wing conductor improvement requested by #165. Verify their actual filled
connectivity; copper area is not a system voltage-drop guarantee.

All four boards require independent zero required opens, wrong-net contacts,
material violations and unexplained placement/pin transfer changes. Also audit
every via against every copper pad, including same-net pads, for edge gap
>=0.10mm, with actual minimum and distribution reported. Avoid the limit by
routing with 0.15mm same-net pad target and explicit native-checked local
margin repairs. The qualified package uses ordinary vias without POFV.

Manufacture each pitch as one left/right panel with electrically independent
halves, copper-free routed separation tabs and Standard PCBA for the two
assembly sides. Review panel rails, tooling, mouse bites, bottom pin1 and CPL
machine rotations with the assembler before ordering. Keep pitch selection,
magnetic polarity/response, stack/locator fit, cap clearance and loaded-system
power acceptance as physical gates. See [the Phase B report](issue-194-wing-rev2-stage2.md).

## D-033 - Main Rev.4 triangular baseline and separated UDB

Status: accepted 2026-11-07 (PO merge gate, PR #197).

> **監査注記（2026-11-08、Issue #205）:** **2026-11-07、PR #197 の PO マージゲートで採択済み。** PMO 引継ぎ、既存 Status、90c8314b／Phase B 報告書を照合した。本文の draft／merge禁止は採択前の記録として保存する。D-017 の100mm、D-025 の外形、D-023 の4穴、D-022 のオンボードJ1工程の変更は Main Rev.4 限定。通常 tented／非POFVの提案、再見積・業者DFM・製造リリースの別ゲートは保持する。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

Use the accepted Phase A-2 triangle (75.785364 × 65.632051 mm bounding box),
59 electrical components and three φ2.2 NPTH mounting holes. J2/J3 remain
BM14B-GHS-TBT(LF)(SN), aligned to the slopes and mating from above (+Z).
Each hole keeps its all-layer copper reservation of diameter 5.0004 mm.
This supersedes D-025's previous Main outline and D-023's four-hole arrangement
for this Rev.4 package only.

Separate USB onto the PO-owned UDB C3. Remove Main J1, CC R1/R2 and data ESD U2;
retain the RP2040-side 27 Ω R3/R4. Add J4 SM04B-SRSS-TB(LF)(SN), LCSC C160404,
with 1:1 pins 1=protected VBUS, 2=D−, 3=D+, 4=GND. This replaces D-022's
onboard USB-C assembly policy for Main Rev.4. The C3/SH case datum and physical
cable assembly remain review items.

**Supersede D-017's 100 mm GH harness length for Main Rev.4 with 200 mm × 2.**
Keep D-024's electrical skeleton and pin assignments, regulated 5.2 V rail,
TPS63070-class converter, RP2040 and common default-off supply control. The
resistance model requires full 200 mm conductor paths, AWG28-equivalent minimum
0.0804 mm² copper area and six return wires. Do not shorten the model to a chord
or inherit the old 100 mm voltage-drop result.

Keep D-019: four layers, 1.2 mm, minimum 0.10 mm track/clearance, 0.60/0.30 mm
vias and In1.Cu dedicated GND. The [Phase B report](issue-196-main-rev4-phaseb.md)
records four independent metrics at zero, all 130 vias clear of pads by at least
0.145 mm, and common/branch loop resistance below 50 mΩ in the extracted model.
At 127 mA/Wing with the explicit 200 mm harness model, the worst far-end voltage
is 4.797985 V. These are design-model results, not measured manufacturing bounds.

Use the Rev.4 manufacturing package and quote handoff from the report. Ordinary
tented vias without POFV are proposed for this package, subject to manufacturer
DFM. Requote through PMO; do not reuse Rev.3 pricing. This draft authorizes no
order, charge, merge or manufacturing release. Prior revision artifacts retain
their own baseline and qualification history.

## D-034 (draft) - Wing Rev.3 baseline (Issue #200)

Status: **Accepted 2026-11-07 (PO merge gate, PR #201)**. Harness length: 200mm retained (PO decision 2026-11-07, confirming D-033) — the Stage 2 power re-verification showed the farthest point at 4.943V with 200mm vs 4.946V at the ~124mm route length, a ~3mV difference, so voltage is not a deciding factor; the slack is absorbed by the case service-loop storage (Issue #198).

> **監査注記（2026-11-08、Issue #205）:** **2026-11-07、PR #201 の PO マージゲートで採択済み。見出し draft は表記不整合。** PMO 引継ぎ、既存 Status、932b880c／Stage 2 報告書を照合した。見出しと本文の draft は履歴／旧アンカー維持のため保存し、この注記で状態を補足する。D-032 の指定範囲を置換し D-033 の200mmを保持する。124mmへの短縮決定や発注／製造GOではない。 詳細・根拠は [監査報告](issue-205-adr-audit.md)。

For Wing Rev.3, supersede D-032's outline, GH/service-component placement,
south mounting-hole placement and inherited 100mm harness assumption. Keep
D-032 as the historical Rev.2 record. Use the Stage 1b broad north shoulder
with R5 reentrant corner and stepped south trim in
`hardware/case/issue-200-stage1/geometry.json`. Preserve Rev.2 key centers,
Hall/local capacitor poses, physical bottom pin transforms, nominal active
point delta=(0,0), locator pairs +/-5.08mm and completed NPTH1.70+/-0.05mm.
Generate both pitches and both sides individually; never mirror copper pads.

Put GH14 at assembly (-27,-41)/(27,-41)mm; relocate all three MUX, their
capacitors and all 15 testpoints into the north service area. Keep the Stage 1
mounting candidates: H1 left (3,-5)/(4,-6)mm at 16/17mm; H3 right uses the
negative X. Other mounting centers remain Rev.2. Retain four phi2.2 NPTHs
and full phi5 all-copper reservations. Case CSVs are in
`hardware/case/issue-200-rev3/`.

Keep D-021: two layers, 1.2mm, signal >=0.10mm, power/GND >=0.30mm,
clearance >=0.10mm and ordinary via0.60/0.30mm. Use filled HALL_5V on the
front and GND on the back; reserve the full southern 2mm strip against signal
tracks and vias. Use the two-layer power copper in this strip as the power
spine and GND band, with mounting exclusions bypassed through interior copper.
Require native DRC zero and independent four metrics zero on every board;
audit every via against all pads, including same-net and NPTH, >=0.10mm,
with a 0.125mm-class practical minimum. No POFV is specified.

D-024's electrical interface, six GND conductors, GH14 1:1 wiring, three
seven-channel MUX groups, unused S8 and independent Wing enable remain.
**The adopted Main Rev.4 harness length is still 200mm per D-033.** Evaluate
both the new route's 124.097mm requirement and 200mm, using newly extracted
Rev.3 copper resistance instead of the old Issue #141 Wing drop. This draft
makes no decision to shorten the procured harness. Keep 127mA/Wing as the
design load and the documented Main/rail/contact/temperature worst corner.

Use the report's Main overhead route and Z reservation. Phi2 is only the old
screening diameter; the 14-wire assembly must fit the proposed <=phi5 envelope,
R5 bends and 8mm GH mated-height reservation. Transfer the required cable/lid
clearance and GH overhead access space to Issue #198. Real harness OD, bend
radius, strain relief, 200mm surplus storage and mating remain fit checks.

Each pitch uses one electrically independent left/right manufacturing panel,
with copper-free mouse-bite tabs and rails. Standard PCBA is required for
bottom Hall/local capacitors and top MUX/GH assembly. Keep DFM, tab separation,
locator fit, pin1/machine CPL rotation, magnetic response, noise and assembled
power acceptance as the existing physical gates. This draft authorizes no
order or quotation. See [the Stage 2 report](issue-200-wing-rev3-stage2.md).

## D-035 - Main Rev.5 Fly Daughterboard connector proposal

Status: **提案（2026-11-10、Issue #221）。未採択。実装・データ上の検証完了、POマージゲート待ち。**

Main Rev.5 の J4 を JST SM04B-SRSS-TB(LF)(SN) / C160404 から
Molex Pico-EZmate **781710004 / C588524** へ変更する。PO在庫はGeon × Wolf Fly DBで、
変換ケーブルを追加せず同梱EZmate↔EZmate 1:1ケーブル170mmを用いる。
[POの追加確認](https://github.com/ihsinoky/he-piantor-42/issues/221#issuecomment-6750942420)により、付属ケーブルで直接接続し、ケーブルの別途調達は不要。
採択時に限り D-033 の **Main側USBドーターボード用コネクタ部分**を supersede する。
外形・3穴・J2/J3・全他部品配置・ネット構成・5.2V電源設計・200mm GH条件を継承する。
Matrix／Wingデータを変更しない。

ピン順は1=VBUS、2=USB_DM_ESD（D−）、3=USB_DP_ESD（D+）、4=GNDを維持する。
直接のFly番号付き回路図を得たという意味ではなく、
[PMOの再開判断](https://github.com/ihsinoky/he-piantor-42/issues/221#issuecomment-6750886847)
が承認した次の文書チェーンを根拠とする。

1. Rev.4のPCB・回路図XML・BOMで現行J4ピン順を照合済み。
2. Fly公式販売店CannonKeysの[ケーブル規約](https://cannonkeys.com/products/molex-and-jst-cables)
   がMolex↔JSTの1:1／UDB互換を明示し、[Fly販売情報](https://cannonkeys.com/products/fly-daughterboard-and-molex-cable)
   はFlyとMolexケーブルの組合せを扱う。
3. [Geon公式情報](https://geon.works/products/fly-daughter-board)と設計者のUDB代替という位置づけ、
   [UDBプロジェクトの説明](https://hackmd.io/w7rV9b1fRHau51bIx631Hw)のGeon Flyも同じケーブルを使うという説明を結び付ける。
4. 共通ケーブルを用いるUDB互換製品としての主張をピン順同一の根拠として採用する、というPMO判断。
   これは資料の互換性主張からの判断であり、線色・写真だけからの割付ではない。

**初回通電前に必ず実測する。** Mainへ未接続のFly単体をUSB電源につなぎ、
同梱ケーブル先端で端子4を基準に端子1が+5V（VBUS=5V／GND=0V）であることを測定・記録する。
電源を切ってからMainへ接続する。極性異常なら接続・通電しない。USB認識も初回組立で確認し、
D+/D−の取り違えが実証された場合のみRev.5.1で是正する。実測は本作業では未実施。

Molex図面781710000-SD Aの推奨信号ランド0.60×0.85mm/pitch1.20mm、補強0.70×0.80mmを照合した。
J4原点(100,90)mm・180°を維持し、局所のF.Cu3線分を削除・11線分を追加。via変更0。
DRC/ERC/未配線0、40ネットの独立銅箔検査0異常、130via×232padの最小間隔0.145mm。
入力往復抵抗モデルは44.910→48.686mΩ（+3.776mΩ）、下流最遠点4.797986Vを維持。
電源の実材質・完成Fly上流抵抗・効率を測定した保証ではない。

Rev.5 Gerber ZIP/BOM/CPL/GerberフレームCPL/quote-handoffを新生成しCAMと全55配置点を独立照合した。
頻繁に抜き差ししない内部接続用途（挿抜10回級）。実在庫、ステンシル、業者DFM・pin1/回転受入れ、
完成配索・機構・初回通電実測は別ゲート。
[報告書と検証証跡](issue-221-main-rev5.md)をPOゲートへ提出する準備まで完了。
採択・発注対象の正式切替・製造GOは行わず、push/PR作成/発注もしない。

## D-036 - Main Rev.6 triangular vertex chamfers

Status: **Adopted (2026-11-12, Issue #226, PR #227). PO approved the 4 mm chamfers at the merge gate.**

The PO identified the three sharp Main tips as a handling hazard. Rev.6 is Rev.5 plus an equal-leg **4 mm chamfer at each of the three approximately
60° vertices**. Each new face is approximately 4 mm long, removing 3.464 mm of
tip depth and replacing the original vertex with two approximately 120° corners.
This is a substantive cut while retaining all three Ø2.2 mm mounting holes and
their full Ø5 mm support disks. The nearest new edge is 2.382050 mm from a hole
boundary; the minimum support-disk margin to the entire outline is 0.946152 mm.
Larger 6 mm legs would leave only about 0.65 mm to a hole boundary, and would
cut into the Ø5 mm support area; 4 mm retains practical mechanical margin.

All 62 footprint placements, angles and complete footprint definitions, including
J2/J3/J4, all 1,143 track segments, 130 vias, nets and project rules remain
identical to Rev.5. The necessary copper change is limited to clipping the In1.Cu
GND plane at all three corners, with a nominal 0.55 mm setback. Actual minimum
copper/hole clearance to the new edges is **0.549999609 mm**. Parsed and geometric
diffs enumerate this edit, including sub-grid oblique-boundary rounding inside
the independently checked 2 nm numerical envelope. There is no routing change.

The new outline is an exact subset of Rev.5 (outside area **0 mm²**): material
removal only. Mounting locations and support areas are preserved, and existing
case interference is unaffected. Matrix, Wing and case data are unchanged.
Native DRC/ERC/unrouted counts are zero; independent 40-net connectivity and the
30,160-pair via/pad audit pass (minimum gap 0.145 mm). Fresh Rev.6 power extraction
using Rev.5 assumptions gives input loop **48.682870 mΩ** and farthest-point
**4.797985723 V** at 127 mA/Wing. The tiny resistance decrease versus 48.686448 mΩ
is within mesh error, not evidence that removing copper improves conductivity.
These remain models with the inherited material/load/harness assumptions.

The [Rev.6 qualification package](../hardware/kicad/qualification/issue-226-main-rev6/README.md)
contains regenerated manufacturing data, independent CAM readback, a rederived
Gerber-frame CPL translation and [outline comparison PNG](../hardware/kicad/qualification/issue-226-main-rev6/outline-comparison.png).
D-035 electrical/assembly and first-power conditions remain. This draft proposes
only the Main outline revision; it authorizes no adoption, order, merge or release.

## D-037 - Case outline smoothing and Fly Daughterboard seat (Issue #228)

Status: **Adopted (2026-11-13, Issue #228, PR #229). PO approved the Phase A outline on 2026-11-12 and accepted the connector qualification limit below at the Phase C merge gate on 2026-11-13.**

The case outline supersedes the #198 stepped south edge: each Wing's south edge
is a single strictly convex quadratic Bézier sweep from the pinky side to the
thumb side (R5 tangent fillets at both ends, curvature sign changes 0), and the
north edge is a single curve with the former USB notch removed. The maximum
south shelf depth is 16.80 mm in the pinky band only; a geometric lower bound of
15.64 mm applies to any convex boundary satisfying pocket containment plus the
2 mm wall, and PO accepted this trade-off at the Phase A gate. All other #198
interior structure (Wing/Main pockets, split at X=3.5 mm, cable rack, Wing
harness and its 200 mm storage) is unchanged; the case volume outside the
daughterboard bay is identical to the #198/Phase B data (0 mm³ added/removed).

The daughterboard seat is adapted from the UDB C3 to the real **Fly
Daughterboard (Geon × Wolf, V4.2)**, dimensioned from the official STEP
(PO-supplied; SHA-256 `5707b0866c41ebe3e1776fb918f55f2ae8503a37a938268fe3ef24b1c29c1ee7`):
board 23.57 × 8.30 × 1.59 mm, mounting holes Ø2.2 mm at 19.00 mm spacing,
USB-C mouth 0.235 mm proud of the board edge with its axis ≈3.3 mm above the
board bottom, EZmate header hanging 1.45 mm below the bottom face. The seat
moves to the north outer wall — at the former centre seat the receptacle face
sat ≈20 mm behind the wall and a USB-C plug could not reach it (PO finding,
2026-11-13). The mouth now sits 0.30 mm inside the outer wall surface behind a
W16 mm open-top opening. Fixings are the Fly's 2× M2 (MH1/MH2, Ø4.5 mm bosses),
so total PCB fixing points change from 15 to 13. A continuous plug-insertion
sweep (USB-IF nominal plug, 30 mm travel) shows zero interference with case,
boards and hardware at both pitches, reaching 6.20 mm penetration. The included
170 mm EZmate cable is modelled end-to-end (73.9 mm route plus a central
service loop), with all clearances > 0.20 mm. The full retained #198
verification suite passes at both 17 mm and 16 mm pitches; production data is
`hardware/case/issue-228-final/`.

**Accepted qualification limit.** The strict mating proof against the official
STEP's connector internals cannot pass, because the supplied model itself is
defective (Finding F-015): its USB shell solid is an invalid BRep, and a
USB-IF nominal plug overlaps the modelled internal solids beyond 4.805 mm
penetration (4.80 mm³ at the 6.20 mm full-mate pose, growing linearly — the
signature of envelope-modelled internals, not of seat misalignment; the
case-side insertion path is completely clear). PO accepts this limit and
adopts the design on the following basis: the case design depends only on the
receptacle's external envelope, mouth plane and axis, which are measured from
the model and cross-validated against PO's own viewer measurements (hole
spacing 19.00 mm); the physical Fly is a commercial product whose receptacle
accepts standard USB-C plugs by design; and physical mating is confirmed with
the real board at assembly. This decision authorizes no order or print; the
print pitch decision (MS4, 16/17 mm) and the case print GO remain separate PO
gates.

## D-038: Wing マウントは E-R（トレイ＋支持ポスト＋アルミプレート）を採用

- 日付: 2026-11-13（Issue #230 の検討結果を PO が採用）。Wing Rev.4 は行わない。
- 採用構成: 現行の4点トレイ固定を維持し、基板裏に着脱式の絶縁支持ポストを6本/Wing追加し、1.5mm 5052-H32 アルミスイッチプレート（Jade Pro データシートの開口14mm・板厚1.50mm仕様に準拠）を装着する。ポストは取り外し可能で、原状のトレイマウントへ完全に戻せる。
- 根拠（Issue #230 のモデル推定）: 支持点までの距離は中央値 31.4→10.0mm、最悪 56.0→19.2mm。最悪キーのたわみ推定 1.19→0.02mm（プレート寄与を割り引いた保守側でも0.05mm）。Jade Pro は電気接続を持たず位置決め脚のみで基板に載るため、プレートのクリップ保持は固定信頼性の改善にもなる。
- 不採用: Tadpole 浮動は、ソケット配置の制約で最悪支持距離47mmが残り、引き上げ止め・沈み止め・ボス切り下げとピン頭部の高さ確保（ケース再設計）を要するため。浮動案の中では最良（Tadpole＋アルミ、70A）として検討記録に残す。アクリルプレートは板厚公差が Jade Pro の要求（1.45–1.51mm）を素の板材では保証できないため、厚み選別と全開口検査を条件とする外観バリエーションに留め、標準採用はしない。
- プレート外形: PO 指示（2026-11-13）により、基板外形への追従ではなく、筐体（D-037）の外形に合わせた全面カバー形状とする。ケース側のレッジ、GHコネクタの切り欠き、手のひらが触れる南側の扱いなどの詳細は実装 Issue で確定する。
- 実装は後続 Issue で行う。プレートの製造発注は PO ゲート。

## D-039: Wing Rev.4（片面実装・全裏面）を採用

- 日付: 2026-11-13（Issue #233 の検討、Issue #235 の第2・第3ラウンドを経て PO が採用）。D-034 の Wing Rev.3 に替わり、発注2の Wing 対象は Rev.4 とする。
- 構成: 全購入部品とテストパッドを裏面（B.Cu）に配置する片面実装。表面はスイッチのみ。キー座標・センサー位置・取付穴・基板外形は Rev.3 から不変。配線条件は D-021 のまま、電気仕様とピン順序は D-024 のまま。
- コネクタ: ハーネスコネクタは JST SM14B-GHS-TB(LF)(SN)（LCSC C265343、サイドエントリー）に変更する。Main 側の BM14B-GHS-TBT と同じプラグ GHR-14V-S・同じコンタクトを共用し、ケーブルは 1:1 で製作できる。嵌合高さ 4.35mm、床までの余裕 3.65mm（公差予算後 3.15mm）。選定時在庫は LCSC 504／JLCPCB 海外 1,859（2026-11-13）。
- 資格: 全4種（16/17mm × 左右）が無緩和の合格条件（DRC 0／未接続 0／独立4指標 0／via-パッド ≥0.10mm／電源 0.30mm）を満たした。via-パッド最小は 16左 0.130・16右 0.133・17左 0.125・17右 0.117mm。最遠端電圧（Rev.3 と同じ物差し、200mm ハーネス）は最悪 4.921V で、目標 4.60V に対して余裕がある。MUX は Rev.3 配置から 2mm 南へ移設し 180° 回転している。
- 開示して残す事項: 17mm右の via-パッド 0.117mm は下限を満たすが Rev.3 級の 0.125mm 目標には届いていない。トレイ壁の通路は study 提案段階で、生産ケースへの反映は Issue #232 で行う。ハーネス長は必要長約 153mm に対し D-033 の 200mm 仕様では 46.6mm 分の収納が未実証で、製作時点で長さ仕様を決める。Wing の組立方法（PCBA／手はんだ）は Matrix 評価後に別途決める。

## D-040: Main Rev.7（J2/J3 サイドエントリー）を採用

- 日付: 2026-11-14（Issue #240 の検討を経て PO が一式採用の一部として決定）。D-036 の Main Rev.6 に替わり、発注1の Main 対象は Rev.7 とする。
- 変更: J2/J3 を BM14B-GHS-TBT（上面）から SM14B-GHS-TB(LF)(SN)（C265343、サイドエントリー）へ。プラグ GHR-14V-S と D-024 のピン順序は不変。嵌合は外向き（J2 −120°／J3 +120°）。
- 資格（#240）：DRC／ERC／接続性 0、via-パッド最小 0.145mm、入力ループ 49.086mΩ、最遠端 4.793V（200mm ハーネス境界）。Rev.6 比で入力 +0.403mΩ・最遠端 −5mV。
- 開示事項：変更は J2/J3 局所に収まらず、銅箔差分は 44.65×36.23mm・16ネットに及ぶ（電源経路の張り替え含む）。部品追加・層数・外形の変更はない。共通ループ 49.491mΩ で 50mΩ 目標までの余裕は 0.509mΩ と薄い。製造パッケージは実装ラウンドで発行する。

## D-041: ケース高さ +6mm とベイ蓋（アルミ）を採用

- 日付: 2026-11-14（Issue #232–#246 の検討を経て PO が一式採用）。上面は Wing デッキとベイ蓋で一平面（ツライチ）を維持し、共通上面は Z22.2（従来 16.2 から +6mm）。
- ケース: 両トレイと支持ポスト12本を作り直し、基板・縁の座面を +6mm 上げる。OD6 下部チャネル、立ち上がり溝、サービスリリーフ（U ターンを Y22.1→Y7 へ滑らせて 30.2mm を取り出す）、接合ネジ移設（X−5/12→X0/15）、ラック撤去を含む。#232 の Δ=0 ケースツリーは本決定で置き換わる。
- ベイ蓋: 6061-T6 アルミ 1.50mm の機械加工品（裏面ポケット：GH 0.25／Fly 0.40／USB 1.00mm の残り肉厚）。固定は北側 M2×6＋埋込ナット2点、南側は Main H2/H3 を共用する M2×10＋POM スペーサ2点。
- 資格（#246）：両ピッチ（16/17mm）とも全数監査で干渉 0、最長導線 198.08／199.44mm（≤200mm、右側の余裕 0.56mm は製作時に実寸管理する）、サービス代 30.2mm、Fly 170mm 収納、USB 挿入合格。物理試験・公差・全体 FEA は未実施（CAD 資格の範囲）。
- ハーネス仕様：最長約 199mm 級。D-033 の 200mm は上限として維持し、製作時の切断・端子基準で ≤200mm を守る。

## D-042: 低デッキ（プレート 10.90）＋カスタム FPC/ZIF 構成を採用
- 日付: 2026-11-17（PO 指示「何としても低デッキで実現する」「凍結は全解除」に基づく Issue #261 の検討を経て PO が採用）。
- 構成: Wing–Main 間はカスタム FPC ＋ FH12 級 ZIF コネクタ（両基板）。配線は印刷パターンとし、丸線ハーネスの扇収束・交差の問題を構造的に解消する。Wing は Rev.5（裏面 GH 位置に ZIF）、Main は Rev.8（J2/J3 を北西向き ZIF に変更）を新しい基板ベースラインとする。D-024 の電気方式（信号・電源の内容）は不変。
- ケース: 低デッキをベースラインとする。プレート上面 10.90mm（M2×10 タイが律速する算術最小）、キートップ 22.00mm（キーキャップ実測前の暫定値）。トレイに FPC 用の成形チャネルを設ける（ケース側の変更はこれが主）。
- 資格（#261）: 17mm ピッチの実形状監査（修復済み）で接触 0、最遠点電圧 4.785V（目標 4.60V 以上）、サービス手順合格（残差として、剥離引き抜き時に FPC が自チャネルの縁に触れる最大 4.49mm³ を明示。実物は柔軟体のため剛体代理の人工物と評価）。Fly 170mm 収納・USB 挿入は継承合格。ゲート6（Junana 実測）は未完のまま引き継ぐ。
- 置き換え: D-040（Main Rev.7 の発注目標）と D-041（ケース Δ+6）はベースラインとして本決定に置き換わる。Rev.7／Rev.4／Δ+6 は監査合格済みのフォールバックとして保持する。
- 条件: (1) 実装ラウンドで Wing Rev.5／Main Rev.8 の配線済み基板と DRC・ERC 証拠を出すこと。(2) ZIF の正確な型番選定と、発注時点での在庫再確認（プロジェクトの在庫基準）。(3) Main 側 ZIF の抜き差し寿命（約20回）を消耗前提として受け入れる（日常の切り離しは Main 側で行う）。
- 長さ基準: D-033 の 200mm は丸線ハーネスに対する上限として維持する。FPC はパターン中心線 約111mm／ブランク約120mm で、これを本構成の仕様とする。

### D-042 追補（2026-11-17）: ケーブルを汎用 FFC＋折り（印刷ジグ）に変更
- PO 判断（2026-11-17）: カスタム FPC は費用面で採用が難しいため、ケーブル部分を Issue #264 の構成に差し替える。基板・コネクタ・ケースの構成は D-042 のまま。
- ケーブル: Molex Premo-Flex 152660149（14 芯・0.5mm ピッチ・152mm）を、3D プリントした成形ジグ（R2.0 の折り、実測長に合わせるスライド式）で 5 回折って使う。監査（プレート 10.90、公称条件）で接触 0、最遠点 4.786V（想定レーン断面）／4.782V（悲観ケース）。
- 導体の並びは反転（k→15−k）で届く。Main 側フットプリントのピン割り当てで吸収することを Issue #263 の拘束事項とする。
- 条件: 紙の電気保証は開いたまま（PO 許容）。購入したケーブルは折る前に抵抗を実測し、1 レーン ≤1.30Ω を合格とする（予想実測値 約0.075〜0.10Ω）。不合格の場合はカスタム FPC に戻す。
- カスタム FPC はフォールバックとして保持する（#261 の資格は有効）。

## D-043: Wing Rev.5／Main Rev.8 を採用（低デッキ基板ベースライン）
- 日付: 2026-11-17（Issue #263 の実装ラウンド3回を経て PO が採用）。D-042 の基板ベースラインとして、D-039（Wing Rev.4）と D-040（Main Rev.7）を置き換える。
- Wing Rev.5: Rev.4 を母体に裏面へ FH12-14S-0.5SH(55) を配置（下接点）。内側の角に Main タブ回避の切り欠き（タブ＋0.50mm、部品・配線に触れないことを確認済み）。全4バリアント（16/17mm × 左右）で未接続0・誤ネット0・DRC 0、最遠点 4.929〜4.934V。16R のビア・パッド最小 0.1063mm（下限0.10 は維持、作り直し前 0.1072 から僅かに後退したことを明記）。
- Main Rev.8: Rev.7 を母体に J2/J3 を ZIF 化し、外形にコネクタ部のタブを追加（PO 判断 (a)）。信号の並びの反転（k→15−k）はフットプリント割り当てで吸収し、座標から検証済み。未接続0・DRC 0・ERC 0、最遠点 4.754V（J3 側が最悪）。
- 開示事項: Main の銅箔抵抗は設計目標に未達（共通 75.6mΩ vs 目標 ≤50、J2/J3 分岐 114.2／240.9mΩ）。保証指標である最遠点電圧（≥4.60V）は 4.754V で合格しており、本決定はこの開示を受け入れた上での採用とする。FH12 の MP ランド形状は再構成のまま（メーカー完全図面との照合、または本状態での受諾が発注解放の条件）。
- ケース: プレート 10.90 の製造ツリー（トレイの局所リリーフを含む）で最終基板の実形状監査が接触0。キートップ 22.00mm は Junana 実測まで暫定。

## D-044: Main Rev.9 を採用（コネクタ沿いタブ）
- 日付: 2026-11-18（Issue #270 の外形検討 Stage 1〜2d を経て PO が Main を採用）。
- Main Rev.9: Rev.8 を母体に外形のみ変更。コネクタ部のタブ前辺を FH12 の軸と平行にした（基板斜辺とのずれは J2 22°／J3 17° あった）。配線・部品配置は Rev.8 と同一（非外形要素 1,919 件が一致）で、最遠点 4.754V をそのまま継承する。ゲート: 未接続0・誤ネット0・ERC 0、ZIF パッド角クリアランス 1.4864mm。
- 発注ベースライン: 初回発注（Order 1）の Main は Rev.9 とする。D-043 の Rev.8 は置き換える。
- Wing Rev.6 は実装済みだが、本決定では採用しない。ノッチ外形について PO から簡略化の追加指示があり（Stage 2e）、採用はその完了後に判断する。Main の発注は Wing の採用を待たない。
- ケース: トレイのリリーフ量は Rev.8 採用時から不変。最終ペアでの実形状監査は従来記録とバイト単位で一致（接触0・サービス合格）。

## D-046: Main Rev.10／Wing Rev.6 を採用（左右対称化＋裏返し対応）
- 日付: 2026-11-18（PO の対称化指示に基づく Issue #275 の検討・実装を経て PO が採用）。発注ベースラインとして D-044（Main Rev.9）を置き換える。
- Main Rev.10: Rev.9 を母体に、左コネクタ J2 を右 J3 の鏡像位置へ移設（J3 はビット単位で不変、J2 の配線は局所的に引き直し）。外形は完全な鏡像対となり、余裕の無かった J2 の角形状は解消。取り付け穴は実測で元々完全対称だったため不変（ケース側ボスの移動もなし）。ゲート: 未接続0・誤ネット0・ERC 0、ビア・パッド最小 0.1596mm、ZIF パッド余裕は両側 1.6361mm。最遠点電圧は J2 4.763V／J3 4.754V（保証 4.60V 以上、律速は従来どおり J3）。
- Wing Rev.6: ノッチは左右鏡像対（右は Stage 2e の形、左はその鏡像）。継ぎ目 0.5593mm（両ピッチ・両側）、重なり0、全バリアントでゲート合格。本決定は D-045 草案（Wing 単独採用）を吸収する。
- ケース: 裏返し設置時の部品逃げとして、電源回路の下に深さ 1.0mm のポケットを追加。トレイのリリーフ量は左右対称（6.305mm³/側）になった。
- 裏返し設置の資格: Wing リンクは接点面が反対の Type D ケーブルで成立（監査合格）。ただし裏返し姿勢での USB 接続（J4／Fly）は経路が成立せず残差とする（裏返しで USB を使う場合は別途検討）。裏返し時は ZIF の開閉レバーがトレイ側を向くため、抜き差しには基板の持ち上げが要る（サービス手順に記録）。
- 次段: Issue #275 Phase 2 として、裏返し構成での GH 配線が幾何的に通るかを確認する。通過すれば GH 化を判断する。

## D-047: GH 化は行わず FPC 構成を維持する
- 日付: 2026-11-18（Issue #275 Phase 2 の幾何チェックと価格・入手性比較を経て PO が判断）。D-046（Main Rev.10＋Wing Rev.6、プレート 10.90mm）を最終構成として確定する。
- 幾何チェックの結果: 裏返し構成の GH 配線は現行デッキ高さ 10.90mm では Wing 端プラグが 1.25mm 不足して成立しない。プレート 12.95mm（+2.05mm）では全監査に合格する（詳細は PR #277 の検討記録）。
- 価格・入手性: リンク部材の金額は両方式ほぼ互角で GH が数百〜1,500 円高い程度。GH 部材の入手性は圧倒的に安定する一方、FPC ケーブル（通常姿勢用）は DigiKey 在庫 8 本と薄い（発注時に予備込みで確保する）。この差は +2.05mm の高さ増と基板2種の再設計・再検証に見合わないと判断した。
- GH 変換は行わない。将来 GH を再検討する場合は、プレート 12.95mm が幾何学的な前提になる。

## D-048: Wireless-variant power source — NiMH AA ×4, externally charged (Issue #280)

- **Status:** Accepted by PO 2026-11-18 (this chat). Study-level decision for the future wireless variant; the wired Order-1 baseline (D-046/D-047) is unaffected. Recorded on the Issue #280 study branch; takes effect in the repo record when PR #281 is merged.
- **Context:** PO constraints stated 2026-11-18: Li-ion batteries are to be avoided; a low-risk, user-replaceable power source is required (AA/AAA form preferred). Load model (Issue #280): 4.65 Wh/day under the stated profile (2h typing continuous scan = ~72% of daily energy, 6h desk-idle burst, 16h away); the adopted low-deck case has no battery cavity (~3.10mm under-board void).
- **Decision:** The wireless variant's power source is **NiMH AA ×4** (eneloop-class; current generation BK-3MCD, 2000 mAh min), in an **under-case pod** (aa-sizing placement (c); plate top 10.90 preserved), **charged externally** (Panasonic BQ-CC-class smart charger), **no in-device charging**. Expected runtime ≈1.96 days per set under the study model; rotation = 2 sets (8 cells). 3-year cost of ownership ≈¥5,640 (~¥5.2/day, observed prices 2026-11-18).
- **Rejected:** Li-ion incl. 1.5V-regulated AA products (PO safety instruction). LiFePO4 32700 ×2 — the only configuration reaching one week (8.5d) — rejected on: no Japanese domestic distributor for bare cells (AliExpress brand stores / marketplace imports only, with documented capacity-fraud exposure), the only JP-retail charger fitting it with a true 3.65V LFP mode (XTAR VX4, ¥5,519) has a borderline fit (cell Ø32.2mm vs stated 32mm limit; test-fit would be a hard gate), spares must be stored at ~50% charge, 3-y TCO ≈¥10,500. LFP 18650/14500 dominated on runtime. NiZn AA ×3 rejected on cycle-life credibility, dedicated charger, thin domestic supply. Alkaline AA rejected on consumable cost (≈¥250/day) and KOH leakage hazard. AAA (all chemistries) rejected: sub-day runtime. Supercapacitors dismissed arithmetically (~1kg/day).
- **Consequences / still open:** (1) The ~2-day swap rhythm is accepted as the product shape unless the typing-time scan power (the dominant load) is reduced — that study remains available as a separate option. (2) The under-case pod (+16.5mm class pedestal for AA) is a case-design task for the wireless variant, not yet issued. (3) Radio option (i) nRF24L01+ co-processor remains the leading candidate from the Issue #280 (c) study; not adopted by this decision. (4) Bench protocol proof (verification environment ~$30–40) remains a separate PO decision.

### D-048 Amendment (2026-11-21): pack count superseded by D-062

The pack count in this decision (NiMH AA **×4**) is superseded by **D-062**: the adopted pack is now NiMH AA **×3**. The cell choice itself — NiMH AA (eneloop-class, BK-3MCD), user-replaceable, charged externally, no in-device charging — stands unchanged, as do the rejections recorded here. The housing-placement clause of this decision was already superseded by D-059/D-060, whose housing is in turn superseded by D-062 (and subsequently relocated to a 3-cell north row by D-071).
## D-049: Wireless-variant Hall sensor — TMAG5253BA3 with per-bank EN (Issue #282)

- **Status:** Accepted by PO 2026-11-18 (this chat) as a DESIGN INPUT for the future wireless variant. Recorded on the Issue #282 branch; effective in the repo record when PR #283 is merged. The wired design is unaffected: DRV5055A3, the 5.2V chain and the D-026/D-027 guarantees stand as qualified.
- **Decision:** The wireless variant's Hall sensor is **TI TMAG5253BA3** (LCSC C22401868), on a **3.3V Hall rail**, with **EN wired per MUX bank** (the existing MUX_EN0/1 nets), and the DRV5055-era input divider removed. Variant BA3 (±80mT, 15mV/mT @3.3V) is the only variant that fits the recorded Jade Pro field swing (12→70mT) without saturating at worst-case tolerance; its ADC span (0.87V) matches the current design's (0.86V).
- **Basis (Issue #282 model, Issue #280 usage profile unchanged):** daily energy 4.65 → **0.89 Wh/day** (burst window 1ms → 0.35ms from the 45us-max power-on; per-bank EN means only the converting bank's sensors are on). With the D-048 power source (NiMH AA x4) runtime is **~9.7 days** (~6.6 days even at datasheet-max currents), clearing the 7-day target that no DRV5055 configuration reached. Ganged EN alone reaches only ~6.5 days — the per-bank wiring is part of this decision, and it costs no additional traces or GPIO. Availability (2026-11-18): LCSC stock 6,314 @ $0.566 (Extended), Mouser ~3,800–4,200 — deeper than DRV5055A3's 1,732.
- **Accepted costs:** output noise ~1.4x the DRV5055 chain (equivalent travel resolution 10.3um pp / 1.6um RMS vs 7.2 / 1.1) — judged non-blocking; sensitivity error ±15% (vs ±5%), absorbed by the setup calibration the firmware design already performs. The 3.3V rail retires the far-point 4.60V problem inside the wireless variant (sensor minimum 1.65V); the successor guarantee metric there is a rail-drop budget (≤50mV class), to be fixed at variant design time.
- **Conditions (before any wireless Wing respin):** (1) measured travel curve and noise on an evaluation Wing with the real magnet/switch stack; (2) X2SON assembly yield confirmed at JLCPCB.
## D-050: Wireless-variant MCU architecture — nRF single-chip (Issue #284)

- **Status:** Accepted by PO 2026-11-19 (this chat) as a DESIGN INPUT for the future wireless variant. Recorded on the Issue #284 branch; effective in the repo record when PR #285 is merged. The wired Main (RP2040) is unaffected.
- **Decision:** The wireless variant uses a **single nRF-series module as its only MCU** (sensing + ESB radio), not an RP2040 + radio co-processor pair. The chip selection — **nRF52840 vs nRF54L15** — remains open and is decided at variant design time by (a) certified-module availability for Japan (the module must carry 技適) and (b) ESB/Unifying stack maturity (the Issue #280 protocol work is nRF52-proven; nRF54L support is newer).
- **Basis (Issue #284, power only — design cost excluded by PO instruction; sensor terms fixed from Issue #282, MCU terms at datasheet grade):** A (RP2040 + nRF52840 co-processor) 0.612 Wh/day = 14.2 days on the D-048 NiMH AA x4 pack; B1 (nRF52840 alone) 0.533 = 16.2 days; B2 (nRF54L15 alone) 0.526 = 16.4 days. The sensor-only ceiling is 17.1 days, so B captures ~95% of what the D-049 sensor design allows; B1 and B2 are power-equivalent for this workload (0.2 day apart). A's deficit is the RP2040's own terms (typing active power 28mW vs 9/7mW; DORMANT wake cost in the away state), not the second chip's overhead (0.26 mWh/day, negligible).
- **Correction carried forward:** the ~9.7-day runtime in D-049's basis used placeholder MCU terms. At datasheet grade, the D-049 configuration on architecture A is 14.2 days; on the adopted architecture B it is 16.2–16.4 days. D-049's sensor decision is unchanged.

## D-051: Flipped installation fully qualified — A2 USB route channel adopted (Issue #278)

- **Status:** Accepted by PO 2026-11-19 (this chat). Recorded on the Issue #278 branch; effective in the repo record when PR #286 is merged. Implementation of the channel into the production case tree follows as PMO-GO work on the same branch.
- **Decision:** The case gains the **A2 route channel**: a 7.5mm-wide channel cut into tray-right, floor at Z1.20, removing 931.3mm3 and joining the D-046 pocket A (the remaining web is thicker than pocket A's adopted 0.60mm; no boss or screw feature is broken; the FFC channel floor is locally notched <=7.5mm at 2–3 crossings, as disclosed in the study). With this channel, **flipped installation is fully qualified**: Wing links via Type D FFC (D-046), USB via the stock on-hand 170mm EZmate cable in the A2 channel.
- **Basis (Issue #278, flipped fitted audit, 343 bodies, repaired Common method):** A2 centreline 168.64mm <= 170mm stock cable; unexpected contacts 0; final-solid extrema to the right FFC sheet 0.314mm; both EZmate plugs pull straight down 2.0mm clear of all fixed bodies (no board lift for the USB plugs; the D-046 FFC board-lift service consequence is unchanged); USB-C insertion unaffected. Families B (east mirror), D (south loop, 191.72mm — length-bound) and E (Fly rotation — USB mouth) fail with binding numbers in the study; F (alternative stock cable) is not needed.
- **Build-time confirmation:** the under-sheet clearance is set 1:1 by the real cable's flat-bundle thickness (modelled 1.2mm; A2-level clearance 0.325mm). At build time, measure the on-hand cable's bundle thickness, plug envelope and comfortable bend radius against the study's modelled values (flip-usb.md lists them) before relying on the flipped USB route.
## D-052: Wireless-variant chip selection resolved — nRF52840 (under D-050)

- **Status:** PO decision 2026-11-19 (this chat). Recorded on the Issue #284 branch alongside D-050; effective when PR #285 is merged.
- **Decision:** The wireless variant's MCU is an **nRF52840 module** (certified-module class, e.g. XIAO nRF52840 / RayTac MDBT50Q class — module selection itself at variant design time). This resolves the chip sub-question D-050 left open.
- **Basis:** PO: the evaluation-board ecosystem exists for nRF52840 — the bench proof (Issue #287) runs on the PCA10059 nRF52840 dongle with LOGITacker, so the protocol is proven on the same silicon the product will use, and the Issue #280 spec study's implementation evidence (LOGITacker) is nRF52-family. The power cost vs nRF54L15 is 0.2 days (Issue #284: 16.2 vs 16.4 days), which does not buy back the stack-maturity risk. nRF54L15 remains a future migration option once its ESB/Unifying evidence matures; nothing in the D-048/D-049 design inputs depends on the chip.
## D-053: Wireless variant gains a trackpad — Cirque TM040040 in the central bay (Issue #290)

- **Status:** Accepted by PO 2026-11-19 (this chat) as a DESIGN INPUT for the wireless variant. Recorded on the Issue #290 branch; effective in the repo record when PR #291 is merged.
- **Decision:** The wireless variant carries a **Cirque TM040040-2024-302** (Pinnacle generation, flat overlay, dia.40 / sensing dia.38) trackpad in the **central bay**, centred at shell (0, 48), surface at Z 12.70 — **no height increase**. The printed shell gains a locally flattened dia.44 island for the pad (the bay surface otherwise varies 3.4mm across the disc). The wireless Main layout keeps a dia.40 component keep-out under the bay. The antenna's home moves to the **south PETG zone** (the bay is consumed). One added FFC disconnect on shell lift; no keys lost.
- **Conditions carried:** (1) pad sleep MUST be enabled in firmware — with sleep, runtime is 15.7 days on the D-048 pack (baseline 16.2, Issue #284 model); without it the cost rises to ~-1.5 days. The newer Gen6s pad generation is rejected (870uA sleep alone ≈ -2.4 days; no QMK/ZMK driver). (2) The Unifying pairing declares keyboard type 0x01 with keyboard+mouse report types (K400/K830 combo precedent); bench-proof open items N1–N3 on Issue #287 must confirm receiver behaviour. (3) Procurement: Pinnacle is a legacy line — at order time, buy the prototype quantity plus spares in one order and re-verify Mouser stock (observed 2026-11-19: InStock, USD 9.63–11.56).
- **Rejected placements (Issue #290):** thumb cluster (deletes 2 of 42 keys, grazes the R2 field, data cannot cross the Wing seam); south centre (shelf depth 2.50mm vs dia.23.20mm minimum module).
## D-054: Wireless Matrix evaluation board adopted (Issue #288)

- **Status:** Accepted by PO 2026-11-19 (this chat). Recorded on the Issue #288 branch; effective in the repo record when PR #289 is merged. (The REPORT.md in the board tree carries a draft line numbered D-053; that number was taken by the trackpad decision, so the adoption is recorded here as D-054.)
- **Decision:** The Issue #288 board — Rev.3 field geometry with TMAG5253BA3 sensors, TMUX1208 x3 with per-group EN, socketed XIAO nRF52840, USB-C + NiMH on one input node, native schematic — is adopted as the wireless variant's sensor evaluation board, and proceeds to quotation (order remains a separate PO gate).
- **Gate record (Stage 2):** DRC severity-all 0 errors / 0 unconnected; ERC 0; field deviation vs Rev.3 = 0.0000mm (18 sensors); channel assignment 0 errors; 3.3V rail droop worst 13.66mV nominal / 16.83mV at -20% trace width vs the 50mV budget.
- **Disclosed at adoption:** the different-net via-pad minimum is 0.1002mm — above the 0.10mm floor but effectively at it (14 sites below the 0.125mm target, listed in the REPORT). PO adopted with this disclosed. TMAG5253BA3 stock: last numeric observation 1,126 pcs (2026-11-19, Stage 1); a numeric re-check on the JLCPCB quote screen is required before any order.
## D-055: Wireless Main module switched to Raytac MDBT50Q-1MV2; north tab outline change accepted (Issue #292)

- **Status:** Accepted by PO 2026-11-19 (this chat). Recorded on the Issue #292 branch; effective in the repo record when PR #293 is merged.
- **Context:** Stage 1 recommended Taiyo Yuden EYSKDNZWB/ED2840AA2, but the Stage 2 entry gate G1 failed: no stock figure was retrievable at any channel (DigiKey / Mouser / LCSC / TME / Chip1Stop) — the availability was UNVERIFIED, and the project rule is that availability is established during configuration exploration, not discovered at order time. PO declined both proceeding on the unverified channel and a sample purchase to prove it.
- **Decision:** The wireless Main's module is the **Raytac MDBT50Q-1MV2** (channels observed in Stage 1: DigiKey Marketplace 35 pcs, TME 88-176 pcs; Japan certification confirmed). The module is 15.5mm long and fits nowhere in the Rev.10 outline, so a **north tab addition (study estimate +~420mm2, exact geometry derived in Stage 2) is accepted as the wireless Main's one outline change**; the symmetric mounting holes stay unchanged. Antenna placement follows the module maker's keep-out rules with the D-053 south-PETG-zone intent preserved as far as the module's placement allows; any deviation is reported with the Stage 2 results. The Taiyo Yuden option is not deleted from the record — it remains the documented first choice should its channel become verifiable.

## D-056: Wireless Main module adopted — Insight SiP ISP1807-LR (supersedes D-055's module choice) (Issue #292)

- **Status:** Accepted by PO 2026-11-19 (this chat). Recorded on the Issue #292 branch; effective in the repo record when PR #293 is merged.
- **Context:** PO directed a proper re-selection (2026-11-19) after the constraints relaxed (tab acceptable, USB allowed off-board, SWD available). Stage 2a re-ran the selection over Telec-certified nRF52840 modules with observed-availability gates (`.issue292-runtime/module-selection.md`).
- **Decision:** The wireless Main's module is the **Insight SiP ISP1807-LR** (8x8x1.0mm, TELEC 020-200037 verified from maker documents; stock observed 2026-11-19: DigiKey 13,850, Mouser in stock). It integrates DCDC, both crystals and RF matching. At 8x8mm it fits the Stage 1 south-west pocket, so **the north tab is NOT added — the outline returns to Rev.10 exactly**, superseding D-055's outline change. D-055's fallback (MDBT50Q-1MV2) remains the named fallback; its channels thinned on re-check (TME 0 / MOQ 1,500; DigiKey Marketplace 35).
- **Assembly note:** the module is an 8x8 LGA (bottom pads only, joints not visually inspectable). LCSC lists it as C5264268 with JLCPCB stock unverified at selection time — PCBA placement if stock verifies at quote, otherwise hand-fit with the SWD/continuity bring-up procedure recorded in the selection study.

## D-057: Module-field design-rule exception for the ISP1807-LR fanout (Issue #292)

- **Status:** Accepted by PO 2026-11-19 (this chat). Recorded on the Issue #292 branch; effective in the repo record when PR #293 is merged.
- **Context:** With the maker-verified footprint (fix round, 2026-11-19), the module's interior pads cannot escape under the D-019 project rules: 0.4mm pads at 0.65mm pitch leave 0.25mm streets against the 0.30mm the 0.10/0.10 rule needs. Exact-geometry proof: 0/12 interior escapes at 0.10/0.10; 12/12 only at 0.05/0.05. Insight SiP's own test board fans the same land pattern out at ~0.05mm-class clearances - the module presumes that class. PO chose the exception over the MDBT50Q fallback and over re-selection.
- **Decision:** A design-rule exception is granted **only inside the ISP1807-LR fanout field** (the footprint plus its immediate escape zone, drawn as an explicit rule area on the board): trace width / clearance may go to the 0.05mm class, using the minimum exception that routes (largest clearance the geometry allows per segment; actual minima reported). The rest of the board remains under D-019 (0.10/0.10) unchanged, and all other gates (via-pad audit, keep-outs, assignment census, rail budget, outline delta = 0) are re-run on the finished board. JLCPCB manufacturability and cost of the fine field are confirmed at quotation, before any order (orders remain a PO gate). The board adoption takes the next decision number (D-058).

## D-058: Wireless Main board adopted (Issue #292)

- **Status:** Accepted by PO 2026-11-19 (this chat). Recorded on the Issue #292 branch; effective in the repo record when PR #293 is merged. **No order placed; ordering is a separate PO gate.**
- **Configuration:** ISP1807-LR module (D-056) on the maker-verified footprint; fanout under the D-057 module-field exception (rule area 114.26 mm²; measured in-field minima: width 0.050 / spacing 0.066 / track-pad 0.046 vs an NC pad, disclosed); TPS63070 at 3.3V; HALL_3V3 via TPS22919; USB via the stocked Fly daughterboard (EZmate, diode-OR'd VBUS); SWD pads (TC2030-class) for DK-based flashing; trackpad switched feed with PAD_EN; battery sense fitted. Outline identical to wired Main Rev.10 (the PO outline-expansion allowance was not needed). Board SHA-256 509e52a7...; gates: ERC 0, unconnected 0, Wing census 14/14 x2, far-Wing budget <=39mV.
- **Quote (JLCPCB, 2026-11-19, quote only):** USD 76.81 for the 34 selectable items + module USD 61.14/5 (C5264268 at $12.2283, via the Pre-order flow) + JBATT and small generics => full-equivalent approx **USD 139 for 5 boards** excl. shipping/tax.
- **Disclosed risk carried into adoption:** the 0.05mm-class field's manufacturability at JLCPCB is NOT confirmed - the quote flow accepted the gerbers silently at standard price, while JLCPCB's JLCDFM tool flags the field (and the board's standard 0.10mm design) under its conservative default thresholds. Final confirmation occurs at JLCPCB's post-order engineering review. PO adopted with this risk stated.
- **Order-stage preparation (PMO, before any order):** assign LCSC codes in the BOM for the generic parts (LED, 6.8k, 4.7k, 1M, TACT) and for RFB1/RFB2 (quote-verified C23184 / C4210); disposition JBATT (site matched a through-hole XH part that does not fit the GH land pattern); choose the module sourcing path (JLCPCB Pre-order into the private library vs DigiKey purchase + consignment).

### D-058 Amendment (2026-11-19): adopted board file superseded by the edge-fix

The board file adopted above (SHA-256 509e52a7…) was found the same day to carry copper crossing the board outline at the west dent and was superseded by the edge-fix round's fixed board (SHA-256 26072619…). The adopted **configuration is unchanged**; only the board file was corrected. Full record: REPORT.md deviation 13 in the Issue #292 tree.

## D-059: Wireless battery housing — north bay (N1) with thin power board; supersedes D-048's under-case pod placement

- **Status:** Accepted by PO 2026-11-20 (this chat). Recorded on the Issue #292 branch; effective in the repo record when PR #293 is merged.
- **Supersession scope:** This decision supersedes **only the housing placement** of D-048 — the "in an under-case pod (aa-sizing placement (c))" clause of its Decision and its Consequences item (2) (the +16.5mm-class under-case pedestal as a case-design task). **D-048's cell choice stands unchanged:** NiMH AA ×4 (eneloop-class, BK-3MCD, 2000 mAh min), user-replaceable, charged externally, no in-device charging.
- **Decision:** The battery is housed in a **north bay (option N1)**: the case extends **+54mm north**, outline ≈291 × ≈200mm, and the product height stays at the **22.00mm keytop datum** (flat underside, no pedestal). The battery cable runs **~150mm inside the case** from the bay to JBATT at the wireless Main's south edge (D-058 board unchanged).
- **Thin power board (adopted as part of this decision), construction (a):** a **0.8mm PCB forms the bay floor**; cells are held by **Keystone 209-class leaf-spring end contacts** (the positive contact's recessed "location facility" mechanically keys against reverse insertion, closing audit item C8 at pack level); a **series PTC (Littelfuse 1206L050/24WR class**, 500 mA hold / ~1 A trip) provides short-circuit protection (audit item C9). **Pack size 58 × ~62 × 15.8mm.** Bay lid budget **3.5mm** (pack top 18.5mm vs the 22.00 datum) — a 2mm lid + latch is feasible.
- **Basis (studies 2026-11-19/20):** with the pod, total desk-to-keytop height is 38.5mm as recorded (37.8mm with the thin pack) versus N1's flat 22.00mm; the cell diameter Ø14.5mm is the thickness floor, so a thinner holder buys only ~0.7mm and the pod can never be thin in total height. PO's stated priority for this item is thinness. North in-cover storage is arithmetically impossible (height budget 11.10mm < bare cell Ø14.5mm). D-053 (antenna in the south PETG band — maximal separation from the north bay) and D-058 (wireless Main board) are unchanged.
- **Consequences / still open:** the north bay, its lid and latch, the cell-exchange method, the bay-wall slide switch (power-study recommendation S1) and the in-case cable routing are design work for the wireless case design issue (opened with this decision). The D-048 pod geometry is retired as a housing candidate; the aa-sizing study remains the record of the pack dimensions.

### D-059 Amendment (2026-11-21, synced 2026-12-09): pack count and north-bay housing superseded by D-062 (and later D-071)

The carried 4-cell pack count (`NiMH AA ×4`) and north-bay location (`N1`, `58 × ~62 mm` block) in this entry are superseded by **D-062** (pack count reduced to **NiMH AA ×3**; centre 3-cell bay). The thin floor power-board construction (a) (`0.8 mm` PCB, leaf-spring end contacts, series PTC) carries forward; **D-071** later returned the 3-cell pack to a north single-row arrangement (`≈176 × 15.4 mm` row power board) while keeping D-062's 3-cell count and thresholds.

## D-060: Battery housing final form — AA x4 single row in an open-top north tray (+17mm); supersedes D-059's pack geometry and lid

- **Status:** Accepted by PO 2026-11-20 (this chat). Recorded on the Issue #292 branch; effective in the repo record when PR #293 is merged.
- **Supersession scope:** This decision supersedes D-059's **pack geometry** (58 x ~62mm block), its **+54mm growth** figure, and its **lid budget / lid-and-latch** provisions. D-059's housing location (north, N1), the thin power-board construction (a), the cell choice (D-048: NiMH AA x4, user-replaceable, external charging), D-053 and D-058 stand unchanged.
- **Context:** The cell-configuration re-examination (2026-11-20) closed the alternatives: AAA x4 runs 6.8d (breaks the 7-day floor) and still cannot fit the north cover (11.8 > 11.10mm); AA x2 runs 7.9d but the TPS63070 cold-start (3.0V) exceeds a fresh pair (2.9V), forcing a converter change; AAA x6/x8 buy runtime with cells while the product height is datum-fixed. PO confirmed AA x4. The arrangement study (2026-11-20) sized A 4-abreast (+54), B 2x2 (+31) and D 1x4 row (+17) under one allowance set. PO then ruled the cells may be **exposed on the top surface** (no lid), which removes D's only structural objection (a 212mm lid) and the 3.5mm lid budget.
- **Decision:** The four cells sit in **one row, axes E-W** (field 202 x 14.5mm), in an **open-top tray** in the north extension band: bay 212 x 16.5mm, case growth **+17mm north**, outline approx **291 x 162.6mm**. The thin power board runs the row's length as the tray floor; the series path is a serpentine on the board (3 middle back-to-back bridges); pack terminals land at opposite ends of the row, so the board carries a return pour to a single cable exit (power-board design item, Issue #296). Retention is by the leaf-spring end contacts plus the tray recess; cells exchange from above. No lid is fitted.
- **Also evaluated and not adopted (same day):** power-bank-only architecture (USB 5V as the sole source). It is simpler on paper (board delta zero - D-058 already accepts USB power - and the bay/tray programme would vanish), but generic power banks cut output far above this keyboard's idle load (desk-idle ~1.9mA at 5V vs published 30-90mA-class thresholds; Anker's trickle mode self-terminates after 2h), so only always-on niche banks (import-only in JP) would work. The adopted board already accepts any USB 5V source, so a power bank remains usable as an auxiliary/travel source with no design decision. Study: `powerbank-architecture-2026-11-20.md` (goal hidden_files).
- **Consequences / still open:** Issue #296 proceeds on this geometry (tray walls and north-band stiffness over a 212mm opening, switch placement at the tray end, cable exit side). The B arrangement (2x2, +31) remains the recorded fallback if the long tray opening proves structurally unacceptable in case design.

### D-060 Amendment (2026-11-21, synced 2026-12-09): 4-cell pack count and housing superseded by D-062

The 4-cell pack count (`AA x4`) and housing adopted here (AA x4 single row in an open-top north tray, +17mm, outline approx 291 x 162.6mm) are superseded by **D-062** (**NiMH AA ×3**; centre 3-cell bay; outline 319 x 146.1mm, amended to 310 x 146.1mm). The C1 tray-width question left open by the Issue #296 Stage 1 package (inner width 15.6 / growth +18 / outline 291 x 164.1) is **closed as moot** by D-062 — the 4-cell tray it concerned no longer exists in the configuration. The thin power-board construction (a) lineage carries into D-062's floor power board (and subsequently D-071's 3-cell north row power board); the B arrangement (2x2, +31) fallback recorded here lapses with the tray.

## D-061: Wireless Main SWD respin adopted — official TC2050 footprint; TC2050 adopted as the standing SWD pad standard (Mill-Max 855 DIY jig)

- **Status:** Accepted by PO 2026-11-20 (this chat). Recorded on the Issue #292 rev2 branch; effective in the repo record when PR #297 is merged.
- **Supersession scope:** This decision supersedes **only the board file** of D-058 (the edge-fixed board, SHA-256 `26072619…`). The D-058 configuration — module, power tree, Wing link, trackpad keep-out, outline — stands unchanged.
- **Decision (board):** The SWD respin of PR #297 is adopted. JSWD is the official Tag-Connect **TC2050** footprint (maker drawing **DWG TC2050-IDC-NL-FP REV A**): **10 pads Ø0.79mm on a 1.27 × 1.27mm grid**, no solder paste, **3 alignment holes Ø0.99mm**; **pad n = Cortex pin n** (cable straight-through: 1 VTref→SYS_3V3, 2 SWDIO, 3 GND, 4 SWDCLK, 5 GND, 6 SWO→NC, 7 KEY→NC, 8 TDI→NC, 9 GNDDetect→GND, 10 nRESET→RESET_N). Field centre **board (110.5, 135.99), rotation +1.35°** (case frame (+10.5, 148.39)). New board SHA-256 `6dfbcb954e57b1a19fdbbf526f956c00c3c59a756c1a60b7a5e2e4ebf095ecd7`. The debug chain is PCA10056 debug-out → TC2050-IDC-NL-050-ALL → board (the plain TC2050-IDC-NL ends in a 0.1″ IDC and does not mate with the DK).
- **Disclosed residuals (stand as recorded in the tree REPORT):** the three maker alignment holes sit at **+0.04…+0.10mm** from pre-existing In2.Cu tracks against the 0.25mm hole-clearance floor, with no drill contact — inherent to the maker hole pattern; the respin's invariants forbade moving those tracks. DRC totals on this KiCad build are run-unstable on marginal pairs (**709–711 vs the 704 baseline**); **shorting 0** and **unconnected = the identical baseline GND pair** (CVCC2.2; module GND U1.14+U1.16) in every run. Copper containment PASS; ERC 0; Edge.Cuts item-identical to the D-058 board (outline delta 0).
- **Standing guideline (adopted the same day):** the **TC2050 footprint is the standing SWD pad standard** for the user's future ARM boards. The standard DIY jig head is an integrated **Mill-Max 855-22-010-10-001101** spring-pin block (2×5 on the same 1.27 × 1.27mm grid) in a printed holder with **3 guide pins registering in the footprint's alignment holes**. The Tag-Connect cable (TC2050-IDC-NL-050-ALL) and the Adafruit 5434 pogo clip — the same 1.27 × 1.27mm grid — are compatible fallbacks on the same field.
- **Corrected fact:** the TC2050 pad grid is **1.27 × 1.27mm** (verified from this board's data, 2026-11-20: pad rows at ±0.635mm about the field centre). An earlier guideline-study premise of 2.54mm row spacing was wrong; the "Adafruit 5434 cannot land on the TC2050 field" conclusion drawn from it is retracted.
- **Consequences / still open:** PR #297 merges as the adopted wireless Main board file. The JLCPCB quote re-run, module sourcing and the order itself remain separate PO gates; the ≈$139 quote of 2026-11-19 predates both the edge fix and this respin. The DIY jig itself (holder print + 855 block + guide pins) is a build item under the standing guideline, not part of this board adoption.

## D-062: Battery arrangement — centre 3-cell bay (NiMH AA x3, axes N-S); Wing separation delta=14mm/side; supersedes D-060's housing and D-048's pack count (Issue #296)

- **Status:** Accepted by PO 2026-11-21 (this chat, options widget: 「中央3本（319×146.1・12.2日）で進める」). Originally recorded on branch `issue-296-centre3` (commits `c6c0cd532` and `e4cfe79d6`); synced into canonical `docs/decisions.md` on 2026-12-09 (resolving Carbon F-12 / G-009). The wireless Main board (D-058/D-061) was unchanged at the time of this decision — no respin then.
- **Supersession scope:** This decision supersedes **D-060's housing in full** (the open-top north tray, its +17mm growth and the 291 x 162.6mm outline) and with it **D-059's north location**. It also supersedes **D-048's pack count (x4 -> x3)** (and the carried x4 references in D-059/D-060); D-048's cell choice stands (NiMH AA, eneloop-class BK-3MCD, user-replaceable, charged externally, no in-device charging). D-050/D-052 (nRF single-chip architecture, nRF52840) and D-053 (trackpad) stand unchanged. The C1 tray-width question from the Issue #296 Stage 1 package (inner width 15.6 / growth +18 / outline 291 x 164.1) is **closed as moot** — the tray no longer exists.
- **Decision:** The battery is **3x NiMH AA cells, axes N-S, side by side E-W in the central bay**, resting on a **floor power board** (thin-board construction (a) lineage: 0.8mm PCB as the bay floor, leaf-spring end contacts, series PTC) over a **levelled case floor**. Block envelope 48.5 x 56.0mm, north-anchored. The series path on the floor board is **2 bridges + 1 return pour** bringing both pack terminals to the board's south edge; the **JBATT cable is ~100mm**. The configuration includes: **Wing separation delta = 14.0mm per side** (geometric minimum; +0.5-1.0 assembly margin to be carried in case design), giving outline **319 x 146.1mm**; the **Fly daughterboard relocated to the RIGHT** (|dx| >= 38 from its current centre position; recommended band +38..+44), its USB opening moving onto the north gable wall and the EZmate route re-run at **~111mm** (stock 170mm cable still serves). The roof over the block is **re-formed as the battery cover, top at 16.65mm** — inside the 22.00mm keytop datum with 5.35mm to spare.
- **Basis (centre fit-check, 2026-11-20, geometry17 assembly, frame verified by exact reproduction of the gyaku2 P1 measurement — 23 bodies / 2,466.2 mm3):** Main conflict **zero** — plan overlap 0 (block south face clears the Main north tab by 8.64mm; the J4 tab / JPAD fan / TPS63070 input cluster / J3 never meet the block), so no board change. Delta driver is the block's south corners against the Wing inner diagonals (diagonal at X approx -/+10.3 at the block's south edge): delta = 14.0/side for 3 cells (the 4-cell centre variant needs 21.5/side -> outline 334 x 146.1, footprint area exceeding D-060's, and was rejected on that basis). Stack on the levelled floor (case Z -0.65): cell top 14.65, cover top 16.65. Trackpad island (D-053) clears by **32.37mm**; the antenna keep-out / south PETG band is **65mm+** away — unaffected. Fly at its current position collides with the block (588 mm3); both sides are feasible after relocation (residual hits are local-relief class: pocket moulding, a 0.2mm plate north-rim graze needing a local notch, a Wing corner sliver), and the right side is preferred (smaller plate graze; the D-051 A2 channel precedent is on the right). Electrical verification against the Issue #292 power tree: pack 3.6V nominal (fresh ~4.35V, end ~2.85-3.0V) sits inside the TPS63070 lineage's recorded 2.0-16V input range — **no converter change**; the gated 1M/1M VBAT divider is unchanged. Runtime on the Issue #284 model scales to **~12.2 days (~11.8 days with the trackpad)**, above the 7-day floor.
- **Conditions / consequences carried forward:** (1) **Case floor levelling in the bay is MANDATORY, not optional:** the footprint contains existing moulding at top 4.70 (the old Fly pocket floor and the old cable-route channel walls); on the unlevelled floor the stack puts the cover at exactly 22.00 — zero margin, the C1 failure mode repeated. Levelling is legitimate package work because both mouldings belong to features this configuration removes. (2) The roof over the block (strip inner rims and spine north end, underside 10.90) is re-formed as the battery cover (top 16.65); the spine's existing insert pair moves to the block corners in that re-form; the central dome (underside 20.00) already clears the cells. (3) **FFC channel grows 2.00 -> 16.0mm:** the stock folded-FFC qualification (152mm ribbon, 5-fold, lane acceptance) was premised on the 2.00mm hop and is **expected to lapse**; FFC/FPC re-selection is a named follow-up design item for Issue #296. (4) The tray centre joint (tray halves meet at X +3.5) opens full-length under the separation — a centre floor infill is required; **Main's outer mounting bosses belong to the tray halves and move away with them, so Main fixing is reworked**; the spine edge joints are redesigned with it. (5) Firmware battery thresholds become **pack 3.15V (low) / 2.85V (critical)** — the recorded thresholds are per-cell (1.05 / 0.95 V/cell), so this is a firmware-constants change only; no hardware change. (6) **Cold-start caveat:** a pack inserted at <=3.0V total (<=1.0V/cell, deeply discharged) sits exactly on the TPS63070 cold-start boundary (>=3.0V); in-operation discharge is safe (the 2.85V critical warning precedes brown-out, and the running VIN floor is 2.0V) — the caveat applies only to inserting an already-exhausted pack. (7) The runtime figures of record for the product configuration are now **12.2 days / 11.8 days with pad**, superseding the 4-cell 16.2 / 15.7 figures wherever they described this configuration (the Issue #284 model itself and D-050/D-052 stand). (8) Assembly order stands as: boards -> plate -> cells -> cover; during plate settle only the floor-level power board exists in the block (9.25mm below the plate underside), so the settle path stays clear. The D-060 tray, its B-arrangement fallback, and the hanoji on-plate reading (closed by PO ruling 2026-11-20) are retired as housing candidates; the arrangement studies remain their record.
- **Amendment (2026-11-21, PO decision): Wing separation delta 14.0 → 9.5mm/side.** The Issue #299 redesign round executed the full deep-path surgery on 17R (outline notch to the delta=0 line, J_WING recessed +8.5mm, U_MUX_C relocated) and proved delta=0 is geometrically clear but NOT routable: 3 pairs (MUX_A0, H_B4_RAW, GND) cannot leave the relocated pocket at true-shape geometry (~40 hand routes, 8 finisher rounds and A* all failed with named blockers; record in the Issue #299 tree REPORT, redesign-round section). The binding constraint is inner-region routability, not clearance. PO adopted **option A: delta = 9.5mm/side**, reached by a **plate tip notch only** — the wireless Wing boards are unchanged (the Stage-2 set, all 8 gates passed). Consequences: outline **319 → 310 x 146.1mm**; FFC channel **16.0 → 11.5mm**; inner key-column spacing allowance +28 → +19mm; the plate tip notch enters the Issue #296 case scope. The delta=14.0 figures elsewhere in this decision are superseded by this amendment; all other D-062 provisions stand.

> **Subsequent supersession pointer (2026-12-06, D-071):** The **housing location and geometry** adopted here (centre 3-cell bay, N-S block) were superseded by **D-071** (3-cell north row with row power board). **D-062's 3-cell pack count (`NiMH AA ×3`), firmware voltage thresholds (`3.15 V` low warning / `2.85 V` critical cutoff), 7-day runtime floor, and `12.2 days / 11.8 days with pad` runtime baseline stand unchanged.** *(Note: `D-064` remains reserved for a separate decision.)*

## D-063: Wireless Main fix round adopted — D-061 board file superseded by the zone-refilled file; configuration unchanged

- **Status:** Accepted by PO 2026-11-21 (this chat). Recorded on the Issue #292 fix branch; effective in the repo record when PR #302 is merged.
- **Supersession scope:** This decision supersedes **only the board file** of D-061 (SHA-256 `6dfbcb954e57b1a19fdbbf526f956c00c3c59a756c1a60b7a5e2e4ebf095ecd7`). The D-061/D-058 configuration — module, power tree, Wing link, trackpad keep-out, outline, the TC2050 SWD field and the standing SWD guideline — stands unchanged.
- **Decision (board):** The fix-round board file, SHA-256 `75db72bc993a2e98a08b10df9c01e6d7a91fc4f9251ef173187ec200396b0d21`, is adopted as the wireless Main board file of record. Changes vs the D-061 file: (1) the In1.Cu GND zone fill was refilled — the D-061 file's stored fill was stale and, as saved, covered the annuli of two RESET_N vias and one SYS_3V3 via and overlapped the three JSWD guide holes (fabricated as saved, the plane would have shorted RESET_N and SYS_3V3 to GND); the refill's substantive change is six clearance rings (−7.015151 mm² net; full-precision differencing additionally shows 24 re-tessellation slivers totalling under 1e-6 mm² and a serialization-order swap of two segment records, neither with any geometry effect); (2) JBATT value text corrected to the placed connector BM02B-GHS-TBT; (3) the board thickness field corrected to the stackup's 1.2 mm. No outline, footprint, netlist, or routing change.
- **Verification (on the adopted file, as saved, no refill):** annulus coverage of the three vias 0/0/0 and guide-hole overlap 0; DRC shorting 0; unconnected = the identical known GND pair (CVCC2.2; module GND U1.14+U1.16); ERC 0; copper containment PASS; Gerber bundle regenerated from this file and geometrically verified (In1.Cu 2212.579804 mm², all overlaps 0, job file BoardThickness 1.2). A cross-model re-review (Codex, 2026-11-21) independently reproduced these values and returned FIXED verdicts for all four fix items.
- **Recorded deviations accepted with this file:** (a) the TC2050 fanout does not literally meet maker drawing notes 1–2 (10 F.Cu escape segments inside the shaded keep-out rectangle; 14 pairs within 0.508 mm of a contact pad, tightest 0.091340) — all entering tracks carry the field's own nets under solder mask; radial-outward escapes are directed at the next respin; (b) the JSWD field intrudes into the trackpad keep-out rim (pads 9/10 centres inside; max pad-edge intrusion 1.252 mm) — planar, zero-height field, same class as the accepted J2/J3 courtyard exception (whose pad-edge clearance is ≈0.96 mm, correcting the "≥1.35 mm" figure in REPORT deviation 4); (c) the sub-0.100 mm pair census outside the module field (166 pairs, exact-geometry list in the fix report), including two pairs not previously itemised (GND via (129.543, 127.330) ↔ RPD1.1 at 0.075000; CHOUT.1 ↔ RPD1.1 at 0.020) and the J2/J3 fanout graze class (tightest 0.005); (d) 23 vias below the 0.60/0.30 design size by diameter-or-drill (KiCad via_diameter DRC count 5 under its netclass definition), the smallest being one 0.35/0.20 SYS_3V3 via at (123.7, 127.6).
- **Consequences / still open:** the JLCPCB quote re-run (the ≈$139–146 quotes predate this file), module sourcing, and the order itself remain separate PO gates. The fix round's manufacturing-procedure SHA references must be updated to `75db72bc…` when the order package is prepared.

> **Supersession pointer (2026-12-02, Issue #308):** the board file adopted by this entry is superseded as design basis by **D-065** (outline and J2/J3 positions). The D-063 configuration stands unchanged, as recorded in D-065.

## D-065: Wing angle ±11° adopted; Main and Wing board outlines redesigned; connector placement A and 25 mm FFC adopted (Issue #308)

- **Status:** Accepted by PO 2026-12-02 (this chat): angle decision (symmetric ±11° from the PO's measured Piantor placement, ~13°/9° measured, total ~22°), outline-redesign instruction ("rebuild the outlines optimised for ±11°" — outline maintenance was never instructed), and placement approval of layout Candidate A ("proceed to board redesign on this placement", 2026-12-02 18:16 JST). Recorded on branch `issue-308-board-redesign-11deg`; effective in the repo record when the PMO's Draft PR is merged.
- **Basis:** layout study `wing-angle-22-report.md` §R3 (wingangle worktree, `.issue296-runtime`), Rounds 1–3. Round 1 showed the recorded outlines cannot hold the 7.43 mm clearance class at ±11° (max 1.58 mm in-outline); Round 3 (boards unfrozen, connector placement first) produced the adopted layout.
- **Supersession scope:** This decision supersedes (a) the **geometry of D-001** (one-piece angle: internal angle 120° → **158°**, i.e. symmetric ±11° per side, total 22°); (b) the **D-063 Main board file** (SHA-256 `75db72bc…396b0d21`) as design basis — outline and J2/J3 positions; the D-063 configuration (module, power tree, trackpad keep-out, TC2050 SWD standard) stands; (c) the **Wing final board files** on branch `issue-299-wwing-gndfix` (17R `5e62589c…`, 17L `a6aa72a1…`, 16L `5a700316…`, 16R `d7ec349e…`) as design basis — outlines superseded; **key matrix, Hall-sensor placement and per-bank EN structure (D-049/D-054) are retained unchanged**. The 17-series boards are redesigned by this decision's work; the 16-series boards are NOT redesigned in this pass and keep the recorded outline until a separate pass (their outline basis is nonetheless superseded by this decision).
- **Decision (geometry):** Wing outline per §R3.2 (north edge straight at board y = 48.4; west edge straight at x = 36.8; east/south follow the key-field envelope; exterior area 8,028 mm² — the study's quoted 7,827 mm² is the same envelope net of three interior scallop voids totalling 201 mm² between key claims, which carry no copper and are not cut). Main outline per §R3.3 (component-claim envelope exterior; NE/NW edges straight, parallel to the Wing west edges at ±11°, offsets o_e 13.544 / o_w 15.900; exterior area 3,058 mm² — the quoted 2,538 mm² is net of the 520 mm² central-bay envelope void, which on the real board carries 752 track segments and 25 vias and is not cut). Assembly clearances Main↔Wing R 8.14 / L 7.43 mm; channel R 13.80 / L 11.45 mm; Wing↔Wing 45.22 mm; case bounding outline 317.62 × 146.07 mm.
- **Decision (connectors / FFC):** Candidate A placement (§R3.4): J_WING to the Wing west edge, board (40.80, 88.00), KiCad rot −90° (R; L mirrored), back-side mounting as recorded; J3 board (113.98, 86.64) rot +101°, J2 board (83.71, 86.19) rot −101° (J3 slid +1.60 mm along the edge to clear the unmoved JPAD claim). FFC spans R 20.87 / L 18.52 mm → **standard 25 mm straight FFC, same part both sides** (≈0.04 Ω/lane vs ≤ 0.30 required); this closes the FFC-1 reselection on this basis (supersedes the 85.01 mm span premise and the Round-2 104.45 mm custom-FPC premise).
- **Decision (Main respin items absorbed):** SW1 populated (value "TACT"; the bring-up DNP disposition is dropped — physical-button behaviour as settled 2026-11-25: short press status, long press pairing, power-on hold reset); three centre LEDs fitted — the recorded single chain (U1 P1.09 → RLED → DLED) becomes the centre of three independently driven chains, adding LED_DRV_L (U1 pad 55, P1.08) and LED_DRV_R (U1 pad 63, P1.04) with RLED_L/DLED_L and RLED_R/DLED_R on the same R_0603 lands at pair centres x = 92/100/108, y = 83 (board frame). These schematic additions are the only schematic deltas besides SW1.
- **Verification (2026-12-02/03, recovery session; full detail in the Issue #308 redesign report):** Outlines re-measured from the produced boards against §R3: Wing R and Wing L polygons identical to the study (area 8,028.1 mm², max vertex deviation 0.000 mm); Main within 0.050 mm (symmetric difference 2.41 mm², Douglas–Peucker simplification of the recut). Assembly frame at ±11°: clearances Main↔Wing R 8.14 / L 7.44 mm (study 8.14 / 7.43); Wing↔Wing 45.22 mm; FFC spans R 20.86 / L 18.52 mm (study 20.87 / 18.52) — the 25 mm FFC basis stands. FFC mating projection check (all 14 pad pairs): geometrically consistent (spread 0.00 mm); pair 7 carries an inherited cross-board net-name difference (Wing WING_EN vs Main MUX_EN1/MUX_EN0 — the same enable function, already present in the base design, not a redesign delta). Pad-census equivalence vs each base: **0 unsanctioned differences** on Main, 17R and 17L; Main schematic delta is exactly the sanctioned set (SW1 populated; U1.55→LED_DRV_L, U1.63→LED_DRV_R; DLED_L/RLED_L/DLED_R/RLED_R added); ERC 0 before and after. `.kicad_pro` integrity verified after every scripted save (hash-checked; no silent rewrite survived into a committed file). **Routing completion did NOT reach the redesign's pass conditions in this pass and is recorded here so the geometry adoption is not read as a fabrication release:** the recovered in-progress routing proved to be built on a 0.1 mm clearance model against the boards' 0.2 mm design rule and was discarded and redone (see report); as committed, 17R carries 598 DRC violations / 56 unconnected items, 17L 307 / 69, Main 696 / 66 — dominated by (i) a systematic clearance shortfall of the raster router in the reworked regions (Wing clearance items actual 0.10–0.20 mm, median 0.163) and (ii) enumerated unrouted links (Wing: H_A4/H_A5/H_A6/H_C0-class MUX-pad escapes and the MUX_A1/MUX_A2/WING_EN fan links, GND/HALL_3V3 plane fragments; Main: the eight MUX nets and LED_DRV chains between U1, J2 and J3, whose 0.5 mm-pitch pads the raster router cannot start or finish on). Per-net residual lists with pad-level evidence are in the redesign report. The 16-series boards were not touched in this pass.
- **Consequences / still open:** case rebuild and δ-notch re-derivation proceed on this geometry (separate phase); the AI-DLC run's frozen D-063-based references (R3.8 item 8) are re-based when the run resumes — the Q10 verification hold is unaffected; board orders remain a separate PO gate. Recorded values invalidated: §R3.8 items 1–8 of the study report.

## D-066: Wing strip-region clearance exception — 0.15 mm class permitted inside the Wing connector/MUX strip only (Issue #308)

- **Status:** Decision by PO 2026-12-03 (option A, this chat). Recorded as a draft on branch `issue-308-board-redesign-11deg` for the Wing completion pass; effective in the repo record when the PMO's Draft PR is merged.
- **Context:** The D-065 redesign moved J_WING and the three MUX devices into a narrow strip along each Wing board's connector edge. At the standing 0.20 mm copper-clearance rule the strip cannot be fully routed: the cross-model review of the redesign (2026-12-03) measured strip pad groups with no compliant exit at 0.20 mm (e.g. 17R MUX_A1/MUX_A2 pin groups, the GND plane fragments), while the rest of each board closes at 0.20 mm. The PO was offered the exception scoped to the strip, a strip respin, or leaving the strip nets open; the PO chose the scoped exception.
- **Decision:** Inside the Wing strip region only, copper clearance of the **0.15 mm class** is permitted. The strip region is delimited from the strip components' extent, not from routing convenience: on **17R, board x ≤ 58.87 mm**; on **17L, board x ≥ 141.135 mm** — in each case the midline of the component-free channel between the strip assembly (J_WING, the TP column, U_MUX_A/B/C, C_MUX_A/B/C) and the first body column (the MH_6/MH_12/MH_18 sensor-capacitor pads). A copper pair is governed by the floor at its closest-approach point: pairs whose closest approach falls inside the strip may go to 0.15 mm; all other pairs remain at **0.20 mm**. Hole clearance (0.25 mm) and edge clearance (0.50 mm) are unchanged everywhere, including inside the strip. The exception covers the 17-series Wing boards only.
- **Basis:** (i) The base boards' own strip copper already lives at these spacings — the inherited exact-geometry census shows the base design's strip field routed in the 0.10–0.15 mm era, so the exception aligns the strip's rule with the design's own demonstrated geometry rather than inventing a new density; (ii) the fabricator's standard capability covers 0.15 mm-class clearances without a special process or price class change; (iii) the scope is minimal — outside the strip the 0.20 mm rule was verified attainable, and no board-wide relaxation is granted.
- **Cross-reference / non-extension:** This exception is recorded under D-065 (the redesign it completes). It does **not** extend to the Main board — in particular not to the module-field LED_DRV_L/R corridor, whose disposition is a separate pending design-rule decision — nor to the 16-series Wing boards, which were not redesigned in this pass.
- **Consequences:** The Wing completion pass routes the strip under this rule; nets the review found feasible at 0.20 mm are still routed at 0.20 mm. Per-board results, the strip boundary coordinates and the fabrication-readiness statements are recorded in the completion addendum to `hardware/kicad/qualification/issue-299-wwing/REPORT-308.md`.

## D-067: Staged-relaxation policy for board completion; Main J3 fan region adopts the 0.15 mm class (Issue #308)

- **Status:** Policy and Main fan disposition decided by PO 2026-12-04 (this chat). Recorded on branch `issue-308-board-redesign-11deg`; effective in the repo record when the PMO's Draft PR is merged.
- **PO policy (2026-12-04, verbatim):** 「制限を段階的に解除して、実現する方法を見つけ出す」 — progressively relax constraints in stages to find a way to make a design work. An open net is not accepted while a staged relaxation remains untried. **Placement change is the last escalation stage:** if rule relaxation demonstrably cannot close a net, work stops on that net, no footprint is moved, and the measured minimum placement change that would close it is reported instead. A companion PO instruction of the same date directs that judgment calls in such a pass (which constraint to relax, staging order, how far, region boundaries, route soundness) be consulted with Codex as a second opinion before deciding, with each consultation recorded.
- **Method adopted under the policy:** Relaxation applies only inside named, geometrically delimited regions (the D-066 convention: a copper pair is governed by the floor of the region containing its closest-approach midpoint; for a pair crossing a region boundary, its closest distance on the stricter side is also checked). Per region, floors are tried in descending stages (0.20 → 0.17 → 0.15 → 0.12 → 0.10 → finer only if needed) and the coarsest floor that closes is adopted; a region is not widened beyond what the closure needs. Hole clearance (0.25 mm) and edge clearance (0.50 mm) never relax. Targeted reweaving of existing copper inside a region is in scope; footprint, pad, schematic and placement changes are not.
- **Regions established for the Main board (this pass):**
  - **FAN** (J3 connector fan): the rotated band around the J3 pad row — polygon (113.719, 82.158), (115.419, 90.894), (108.351, 92.268), (106.652, 83.532) in board coordinates, delimited from the pad row and its physical escape channel (the stub corridor plus the via pockets ≈4.5 mm west of the stubs), defined before routing. **Adopted floor: 0.15 mm.** At this floor the four open GND pins J3.3/J3.5/J3.7/J3.11 close (F.Cu feeders to new plane vias); the two legs that sealed the fan (MUX_OUT_C, MUX_OUT_A) were ripped and rerouted completely on In2/F at 0.20. Exact census: 20 introduced sub-0.20 pairs, all inside FAN, minimum 0.1524 mm; zero introduced pairs outside the region; zero new hole pairs; zero worsened pairs.
  - **FIELD** (U1 module field): the MODULE_FIELD_FINE rectangle of D-057, x 69.3–80.9, y 119.05–128.9 at this revision (113.55–123.4 after D-071). **No floor adopted — no closure achieved.** LED_DRV_L (U1.55) and LED_DRV_R (U1.63) remain open: their F.Cu free space is sealed at every floor down to 0.05 mm (D-057's own finest class), and no legal via site exists inside their reachable area at via sizes 0.6/0.3, 0.5/0.25 or 0.45/0.2. The obstruction is inside the module's fixed land pattern (see the REPORT-308 addendum for the measured evidence and the minimum-change statement). This closes the pending LED_DRV corridor disposition left open by D-066: the corridor is not granted a board-rule exception, because no floor at or above the field's own 0.05 mm class closes it.
  - **SROW** (U1.14/16 area): x 73.3–76.6, y 123.7–126.2, nested inside FIELD (smallest region governs). **No floor adopted — no closure achieved.** The GND island at U1.14/U1.16 remains open: every rejoin topology is blocked by a continuous barrier on its layer (measured in the addendum); the single configuration that closes the island (VBAT_SENSE staircase rip + straight B.Cu link, exact census clean) breaks MUX_A2, whose own rejoin is likewise blocked. Recorded as a stop-and-report under the policy.
  - **MUX_EN1 (J3.8)** remains open inside FAN: its stub is ringed by continuous foreign F.Cu copper with no legal via site inside the ring at any floor ≥ 0.05, and its haul is blocked on In2 and B.Cu. The measured minimum placement change is recorded in the addendum (J3 east shift of one pad pitch, 0.5 mm).
- **Escalation rule (standing, from the policy):** in any future completion pass under this policy, a net that cannot be closed by staged relaxation plus in-region reweaving is left open, no placement is changed by the worker, and the pass reports the measured minimum placement change that would close it. Acting on such a report is a PO decision.
- **Consequences:** The Main board's unconnected count goes 8 → 4 (GND U1.14/16 island, MUX_EN1, LED_DRV_L, LED_DRV_R remain). **The Main board is still NOT fabrication-ready.** Per-net outcomes, region geometry, census before/after and the Codex consultation record are in the 2026-12-04 addendum to `hardware/kicad/qualification/issue-299-wwing/REPORT-308.md`.
## D-068: Main 現行リビジョンの確定と次回リスピンの設計前提 (Issue #308)

- **Status:** Decided by PO 2026-12-04 (this chat), under the staged-relaxation policy of D-067. Recorded on branch `issue-308-board-redesign-11deg`; effective in the repo record when the PMO's Draft PR is merged.
- **Basis:** The Main completion pass under D-067 stopped and reported measured minimum placement changes for the nets that staged relaxation could not close. Before this decision those proposals were put to measurement (Codex cross-model review of the completion pass, 2026-12-04, and the correction pass that followed it; full record in `hardware/kicad/qualification/issue-299-wwing/REPORT-308.md`, including the 2026-12-04 errata E-1–E-5 and proposals P-1/P-2). Two of the three initial proposals did not survive: the MUX_EN1 proposal (J3 east shift of one pad pitch, 0.5 mm) was disproven even with a full fan rework (P-1), and the GND-island proposal (MUX_A2 B.Cu via ≥0.45 mm south) was refuted as written — its landing overlaps ADC_C. Only the LED_DRV_L/R finding (no U1 translation closes it) was confirmed as stated. The one defect the review found in the completion pass itself — an introduced drill-to-drill pair at 0.1301 mm against the never-relaxed 0.25 mm hole floor — was fixed (the introduced via removed; the run rejoins at the pre-existing via) and re-verified by the reviewer before this closure, so the state closed below carries no introduced hole-rule violation.
- **Decision (current Main revision closed):** The current Main board revision, as it stands on this branch (Draft PR #308), is **closed** with four named unconnected items: **MUX_EN1 (J3.8)**, **LED_DRV_L**, **LED_DRV_R**, and the **GND island at U1.14/U1.16**. These four are accepted as this revision's final state; no further in-place attempts are made on this revision.
- **Decision (design premises for the next Main respin):** The following three are adopted as design premises of the next Main respin:
  - (a) **MUX_EN1:** redesign the J3 fan at the driver (western) end. Basis (P-1): shifting J3 east is disproven even with full fan rework — the escape geometry is shift-invariant (the pad row and its inter-pad gaps move rigidly with the connector) and the bottleneck is at the stub's western end, hemmed by the J3.7 GND drop vias.
  - (b) **LED_DRV_L/R:** a land-pattern-relative change — a via pocket freed adjacent to the module pads, or the fanout shifted ≥0.35 mm. Basis: no translation of U1 closes it, because the module and its fanout move together (review-confirmed).
  - (c) **GND U1.14/16 island:** shift U1 itself one pad pitch (0.65 mm) east, with full re-fanout. Basis (P-2): six machine-checked copper-only attempts all failed; the east direction is the one with room, but the landing has **not** been verified — verifying it is part of the respin work, not a premise of this decision.
- **Carried state:** The nine pre-existing sub-0.25 mm drill-to-drill pairs in the base design, disclosed in errata E-4, are part of the baseline the next respin starts from; they pre-date the Issue #308 passes and were left untouched by them.
- **Consequences:** Closure of this revision is a design-state decision, not a fabrication release: the Main board remains **not fabrication-ready**, and board orders remain a separate PO gate. The next Main respin is scoped by the three premises above; the Wing boards' state is unaffected by this decision.

## D-069: Main↔Wing インターフェースを重ねハンダ接合に変更 (Issue #292 / overlap-solder redesign)

- **Status:** DRAFT — PO adoption recorded 2026-12-05 (「重ねハンダを採用し、次期再設計に織り込む」); this draft is written by the PMO on branch `interface-overlap-solder` and takes effect in the repo record when merged.
- **Decision:** The Main↔Wing interface is a **hand-soldered overlap joint**, replacing the FFC/FH12 connection entirely. Pad fields of 14 lanes per side (0.8 × 4.6 mm pads, 1.27 mm pitch, edge-reaching, contact length 3.94 mm/pad) are placed on Main B.Cu and Wing F.Cu (Main-over), in the existing J2/J3 lane order, geometrically mirror-symmetric by construction. Assembly pose: FFC-axis shift (gap + 4.0 mm lap) plus an 8.5 mm slide along the edge direction. Feasibility and design basis: `~/workspace/goals/he-piantor-42-keyboard-pmo/files/overlap-solder-study-2026-12-05.md`; implementation record: `hardware/kicad/qualification/issue-292-wmain/REPORT-interface-overlap.md`.
- **Supersedes:** The connector placement of D-065 / §R3 Candidate A (FH12 connectors + 25 mm FFC) is superseded. **FFC and FH12 are removed from the design.** The B+C Main-outline symmetrisation studied on branch `main-outline-symmetric` is **closed as unnecessary for the interface** (the overlap design needs no outline change on Main; Wing outlines are the natural grid-derived outlines of `wing-outline-natural`).
- **Implementation state (2026-12-05):** Stage 1 (Main) is implemented on this branch — J2/J3 removed, pad fields placed and fully terminated, gate PASS vs the re-derived baseline — with five nets still open under a stop-and-report (SWDIO, SWDCLK, SYS_3V3, LED_DRV_L, LED_DRV_R; measured blockers and the joint-re-lay unblocking path in the report). U1 was **not** relocated and the Main outline is unchanged: the 8.5 mm slide supersedes the study's L1/R1 recipes on measured grounds recorded in the report. Stage 2 (Wing pad fields) follows Stage 1 closure. Schematics still show the connectors; board/schematic reconciliation is a recorded follow-up.
- **Consequences:** Post-joint, Main+Wing are one assembly for rework (value at risk per the study). Board orders remain a separate PO gate; this decision is a design-state adoption, not a fabrication release.

## D-070: Main outline restored to a symmetric decagon (symmetry + minimum segment length); east JINT row translated; Wing R pose shift V1 (Issue #292)

- **Status:** DRAFT — decided by PO 2026-12-06 (this chat): the requirement set was restated (left-right symmetry is an original requirement, D-046; the straight-line composition carries a minimum segment length — the 2026-12-05/06 corrective instructions), option B was chosen (both JINT pad rows stay edge-reaching, changing the interface side), and the v2 study was approved for installation in full, including variant V1. Recorded on branch `interface-overlap-solder`; effective in the repo record when merged.
- **Context:** The D-046 Main outline was a fully mirror-symmetric 14-straight-segment trapezoid. The D-065 generation replaced it with an asymmetric envelope (offsets o_e 13.544 / o_w 15.900, symdiff 293.85 mm²) although the PO instruction of that round was the angle only (158°) — the outline replacement exceeded the instruction and is recorded as drift, not as a requirement change (requirements archaeology §6.2, `files/outline-case-requirements-at-buildguide-v2.md`). The 46-segment polygon of 2026-12-06 still read as a curve: 44 of its 46 segments fell below the minimum length. Basis: `hardware/kicad/qualification/issue-292-wmain/STUDY-main-outline-symmetric-straight.md` (v1 + Part II v2).
- **Rules adopted (standing, Main outline):** (R1) the outline is identical to its mirror about x = 100 (symdiff = 0); (R2) every segment meets a minimum length so the outline reads as straight lines — horizontal-dominant ≥ W/3, vertical-dominant ≥ H/3 (on the pre-change span 71.864 × 66.379 mm: ≥ 23.955 / ≥ 22.126 mm; diagonals judged by dominant direction).
- **Decision (outline):** The Main outline is a **symmetric decagon** (10 segments; exact vertex list in the study §2): span 75.000 × 66.379 mm, area 3,740.12 mm², shortest segment 22.646 mm (worst R2 margin +0.520 mm), symdiff 0.00 mm². The north bump is replaced by one flat edge at the former crown height; the two band-bottom notches are filled (see the containment consequence below).
- **Decision (interface):** Main's **east JINT pad row is translated by t = (+2.313, −0.450)** (2.356 mm along the band outward normal) so it meets the decagon's mirrored east band line — both pad rows are edge-reaching again (pad-to-band-line distance 0.000 east / 0.001 west). The fanout rework follows the study §9 model exactly: GND stubs lengthen collinearly (via ends untouched); one extension segment per chain pad (MUX_OUT_C/B/A, MUX_A2, MUX_A1, HALL_3V3); the via-in-pad vias (MUX_EN1, MUX_OUT_B) do not move; MUX_A0 keeps its via and is tapped on B.Cu (the via-move model was measured to short an F.Cu GND route at 0.000 and was discarded in the study, not used). **Wing R's assembly pose translates by the same t (variant V1)** — the Wing R board file is unchanged; Wing L and Main poses are unchanged. The case pass consumes the shifted pose: the case east wall moves 143.55 → 145.86, assembly span 289.41 → 291.72 mm, USB pocket / Wing R seats and bosses / plate cutouts re-derived at the shifted pose.
- **Gate change (standing):** **Copper containment is added to the Main board gate** — every copper item must lie inside the outline (edge-census negatives = 0). The previous gate (copper pairs + drill pairs + connectivity) never checked containment and had let **89 items** (PAD_SCL staircase worst −1.440 mm, VBAT_GATE stub −3.813 mm) sit outside the outline in the two band-bottom notches; as drawn they would have been cut away at fabrication. The decagon fills the notches and cures all 89 (worst now +2.920 mm).
- **Verification (install commit `f9a284c56`, on the as-saved board from the installed path, fresh sessions):** connectivity 45/45 nets single-group, pad groups byte-identical to the pre-install baseline (all nine reworked nets unchanged); edge census negatives **89 → 0**, sub-0.50 set = the 28 JINT pads at their as-built flush values only, no sub-0.50 item decreased, largest decrease anywhere 0.052 mm (all decreases on items ≥ +3.68 mm); containment (checks/copper_containment.py) **CROSSING 0 / TOUCHING 0** over 6,214 copper shapes (CLOSE warnings: the 28 flush JINT pads by design, plus the GND In1 zone island at 0.439 mm — contained, previously crossing at 0.646 mm² in the baseline); DRC shorting 0 / crossing 0 / unconnected 0, copper_edge_clearance 121 → 28, clearance count unchanged 502 → 502 (instance-level deltas are reporting shuffles over byte-identical geometry outside the field; inside the field the study pair check shows zero new and zero worsened pairs), hole_clearance 102 → 103 records is the same inherited PAD_SCL↔RESET_N pair (0.2250 mm, a carried sub-0.25 baseline pair) reported against both of its collinear segments — geometry and value identical; `.kicad_pro` hash unchanged (`39523b6f…`); JINT coincidence vs both Wings max 0.000002 mm, contact R 3.942 / L 3.940 mm per pad, and the Wing R fit translation itself shifted by exactly t (the V1 pose); symmetry symdiff measured **0.000000 mm²**; render `render-main-outline-decagon.png`.
- **Consequences / still open:** the follow-up case pass (Main seat re-cut + the V1 east-wall move above) is still to run; P3 (Wing tips vs battery cells) is reduced by V1 (≈96 → ≈90 mm³) but **not resolved** — its fix remains a separate PO decision; the Wing outline artifact cleanup (spike / H3 hook simplification) remains open; the U1-gate-corner FIELD pairs at ≈0.0505–0.0516 mm still need explicit fabricator qualification before any fabrication release (release-stage note, unchanged by this decision); board orders remain a separate PO gate — this decision is a design-state adoption, not a fabrication release.

## D-071: Package adoption — v6 outline applied to Main, battery north row, power board as a row board, Wing tips unchanged, H2/H3 to the north strip (Issue #292)

- **Status:** DRAFT — package approved by the PO on 2026-12-06 (「この計画一式で実装へ進める」, this chat) after the v6 outline adoption (「この外形で進めます」, 2026-12-06), the power-board decision (「電源基板は再設計する。そもそも電池配置的にこのいちにあるひつようはない」, 2026-12-06) and the Wing-tip review. Recorded on branch `interface-overlap-solder`; effective in the repo record when merged. The Main board implementation is complete on this branch (below); the power-board redesign and the case follow-up are separate work items.
- **Decision (package):** (1) The case v6 outline is adopted and applied to the Main board: the board's south boundary is the case v6 south boundary inset by the 5.20 mm housing offset — central arc about the trackpad centre with Hermite blends to the cap-corner points and straight segments to the Wing-matched termini; this is a PO-directed exception to the straight-line rules R1/R2 of D-070, scoped to this outline (symmetry about x = 100 is retained exactly). (2) The battery cells move to a **north row** in the case (a case-modification package: bay-wall notches, shelf cutbacks, north fin removal, support rail); the centre bay is vacated by the cells. (3) The power board (Issue #303) is **redesigned as a ≈170 × 16 mm row board under the north battery row**; its previous position in the centre bay is not a constraint. (4) The **Wing tips are left unchanged** — they are functionally full and trimming buys the Main outline nothing. (5) Main's fixing holes **H2/H3 move to the north strip** (86.5, 78.5) / (113.5, 78.5); the board's south is held by the tray and the JINT laps.
- **Basis:** case figures v1–v6 and the feasibility study (parent chat, 2026-12-06); `STUDY-main-impact-v6-outline.md` (cut inventory + relocation plan); `STUDY-main-impact-v6-revision.md` (power board as a free variable — Main's north was never blocked by the power board; the real blockers are the Wing tips and hinge webs; JBATT keep-together in the east band is the default); `STUDY-wing-tip-review.md` (tips functionally full; best-case trim −92.16 mm² total, Main north +0.01 mm², envelope Δ0).
- **Implementation (Main, this branch):** outline replaced as above (as-saved area 3,126.663 mm²; construction verified against the study's numbers on a scratch copy first: offset area 3,126.63 vs study 3,126.65, cut 632.04 vs 632.02, gain 18.55 exact). U1 slid (0, −5.5) to (75.75, 119.35) with CVCC1/CVCC2, its fine-field zones and a redrawn, outline-clipped antenna keep-out; the east power cluster (U3, U4, JBATT, CHIN, CHOUT, RPD1, RPD2, RPD3, RVG, RVPD, TP3, CFC) was laid out in the east band x 112–134, y 104–122 with JBATT kept together; H2/H3 moved to the north strip; SW1 rotated 90° at (95.0, 140.0) (BTN pad west); JSWD nudged 2.0 mm north; D2 unchanged. All copper broken by the cut and the moves was re-routed; full record in `REPORT-main-redesign-v6.md`.
- **Verification (as-saved board, installed path):** connectivity 45/45 named nets single-group at pad level; KiCad DRC shorting 0 / crossing 0 / unconnected 0, clearance count 502 = baseline; containment PASS (zero crossings/touchings; CLOSE items only the by-design JINT pads and the GND island at 0.4981 mm); outline + holes parametric symdiff 0.000000 about x = 100 (KiCad's sampled polygon reads 0.1000 mm², a chord-sampling artefact of the blends); no non-JINT pad within 0.50 mm of the edge; JINT_L/JINT_R byte-identical to the pre-redesign board; clearance census vs baseline: truly-new pairs below the fine floors = 0 (1,073 new copper pairs all in [0.05, 0.20) inside the documented fine regions; 105 new hole pairs in [0.20, 0.25)); `.kicad_pro` hash unchanged (`39523b6f…`); new board sha256 `3df8b830…`; render `render-main-redesign-v6.png`. Named dispositions in the report: a 93-item fanout-translation collision purge, 92 + 59 padless debris items deleted, one GND via repositioned to a verifier-scanned site, keepout-violation counts 29 → 53 itemised by family (same families the baseline already breached), dangling stubs 57 → 120 / 5 → 13.
- **Consequences / still open:** P3 is structurally resolved once the case package is implemented (the battery row vacates the Wing tips' pass band). The power-board redesign (row board) is its own work item, upstream of the case follow-up, which must also move the H2/H3 case bosses to the north strip, add the SW1 counterpart at the island's south rim, retire the PB-dependent case features, and re-check the Wing bosses omitted for the PB envelope. The trackpad 12-pin FFC connector site remains open (no fit on the current Main; 12↔6 conversion undecided). The FIELD pairs at ≈0.0505–0.0516 mm still need fabricator qualification before any fabrication release. Board orders remain a separate PO gate — this decision is a design-state adoption, not a fabrication release.

## D-072: Main schematic and circuit correction pass — TPS63070 PFM, always-on VBAT sense, P-MOSFET battery OR-ing, real BM02B-GHS-TBT footprint, and symmetric polarity-marked centre LEDs (Issue #292 / bake-off round 1)

- **Status:** **ADOPTED by the PO on 2026-12-09** (bake-off round 1: Neon implementation selected over the Sonnet and Codex variants; Option A below approved, including the `D2 → Q_OR` OR-ing topology change and acknowledgement of the residual 2.85 V cold-start boundary). Installed on branch `interface-overlap-solder` by fast-forward to commit `0302ac6b1`. Numbered D-072 (D-064 remains reserved; D-062 backfilled in-place above).
- **Basis:** Carbon overall-design review (`REVIEW-overall-carbon.md`, findings **F-01, F-02, F-03, F-06, F-11**), TI `TPS63070` (`SLVSC58`), Nordic `nRF52840` PS v1.11, Alpha & Omega `AO3401A`, Nexperia `PMEG4020ER`, JSCJ `2N7002`, JST `eGH` (`BM02B-GHS-TBT`), and full implementation/verification record in `hardware/kicad/qualification/issue-292-wmain/REPORT-bakeoff1-main-schematic-neon.md`.
- **Changes implemented (all on `wmain.kicad_sch`, `wmain.kicad_sym`, `wmain.kicad_pcb`, `wmain.pretty/`, and `manufacturing/BOM-jlcpcb.csv`):**
  1. **F-01 (`U2` TPS63070 `PS/SYNC`):** Corrected custom `TPS63070` symbol pin names (`1=PS/SYNC`, `6=FB2`, `10=PGND`, `15=VSEL`) and reconnected `U2.1` from `GND` (forced 2.4 MHz PWM) to `VIN_IN` (PFM power-save enabled, `I_Q ≈ 50 µA` typ). Datasheet optional `1 kΩ–1 MΩ` series transient-protection resistor is omitted on this bounded `≤ 5.25 V` rail (same as existing `U2.14 EN`, disclosed as an optional respin item).
  2. **F-02 (`VBAT_SENSE`):** Replaced the non-functional `Q1`/`RVG`/`RVPD` low-side gate switch (whose `100 kΩ / 100 kΩ` divider yielded `1.65 V` vs `2N7002 V_GS(th) max 2.5 V` and exposed `U1.40` to `> 3.60 V` when OFF) with an **always-on `1 MΩ + 1 MΩ` (`±1%`) divider** (`RV2.2 → GND`; `Q1`, `RVG`, `RVPD` deleted; `U1.27 P0.17` set NC). Output spans `1.425–2.400 V` across `2.85–4.80 V` (`≤ 3.60 V` under all four power combinations), quiescent cost `1.80 µA` at `3.60 V` (`0.0432 mAh/day`, `−0.0034 days` on the `12.2-day` model), firmware enable wait `0 ms`.
  3. **F-03 + F-02 (`D2 → Q_OR + R_OR`, **explicit PO decision point**):** Quantitative drop-budget analysis proved that retaining `D2` (`PMEG4020ER`, `V_F ≈ 0.20–0.36 V`) cannot achieve TPS63070 cold start (`VIN_IN ≥ 3.00 V`) at the D-062 `3.15 V` warning threshold even at `10 mA` (`3.20 V > 3.15 V`), and `D2` reverse leakage (`1–5 µA` @ 25 °C, `15–50+ µA` @ 50–85 °C) lifts `VBAT+` to `3.5–4.8 V` on USB-only power. Replaced `D2` (`PMEG4020ER`) with a back-to-back P-channel MOSFET battery switch **`Q_OR` (`AO3401A`, `SOT-23`, JLCPCB Basic `C15127`, `1=G→VBUS`, `2=S→VIN_IN`, `3=D→VBAT+`, `R_DS(on) = 60 mΩ` typ / `85 mΩ` max @ `−2.5 V`)** + **`R_OR` (`10 kΩ`, `R_0603`, `C25804`, `VBUS → GND`)**, and widened Main's `VBAT+` / `VIN_IN` power runs from `0.100 mm` (`~297 mΩ`) to `0.300 mm` (`89.4 mΩ` @ 20 °C / `99.2 mΩ` @ 50 °C). Minimum cold-start `V_OCV` drops from `3.39–3.50 V` (`D2`, `100 mA`) to **`3.084 V` nominal** (`3.057 V` best / `3.160 V` worst-case post-trip PTC), restoring cold-start consistency with the `3.15 V` D-062 warning threshold while cutting USB-only `VBAT+` leakage to `< 0.1 V` typ and adding native hardware reverse-polarity protection on `JBATT`. Residual D-062 caveat disclosed: `2.85 V` critical cutoff lies `150 mV` below TPS63070's intrinsic `3.00 V` start-up floor (normal running works down to `2.0 V`, so a live pack runs cleanly to `2.85 V`, but once switched OFF below `~3.08 V` nominal it will not cold-restart without fresh cells or USB).
  4. **F-06 (`JBATT` real `BM02B-GHS-TBT` footprint):** Replaced placeholder `GH2` with verified JST `eGH` datasheet footprint `wmain:JST_GH_BM02B-GHS-TBT` (`5.75 × 4.25 mm` asymmetric body `Y [-4.45, -0.20]`, signal pads `0.6 × 1.7 mm` at `±0.625 mm`, mechanical reinforcement tabs `1.0 × 2.8 mm` at `(±2.475, -3.35)`). Verified that all 4 cardinal rotations at `(124.0, 117.0)` collide with adjacent footprints or `TRACKPAD_KEEP_OUT` (`REPORT-main-correction-v6.md` had checked a centered box without asymmetry/tabs); relocated `JBATT` into the vacated `RVG/RVPD` north east-band pocket at **`(123.200, 105.500) rot=90°`** (`d_edge(cu) ≈ 1.07 mm`, `d_disc ≈ 0.85 mm`, `d_fp = 1.20 mm`, zero other east-band parts moved; harness straight-line to north-row power board `J1` shortened `114.0 → 104.74 mm`). Pin mapping `Pin 1 = VBAT+`, `Pin 2 = GND` preserved.
  5. **F-11 (centre LEDs) + schematic/PCB reconciliation:** Authored polarity-marked `wmain:LED_0603` (pad 1 = Anode, pad 2 = Cathode, `F.SilkS` cathode U-bracket + bar, `F.Paste` on both pads) and moved `DLED_L / DLED / DLED_R` symmetrically to **`(92.0, 83.0) / (100.0, 83.0) / (108.0, 83.0) rot=180°`** (`RLED_L / RLED / RLED_R` adjusted locally to stay adjacent). Reconciled stale schematic `J2/J3` (`FH12`) to `JINT_L` (`OVERLAP14M`) / `JINT_R` (`OVERLAP14`) for 100% schematic↔PCB parity (PCB `JINT_L/JINT_R` untouched).
- **Verification (as-saved installed files, `bakeoff1-main-neon`):**
  - `wmain.kicad_pcb` SHA-256: `3a053f8c37af5c7c74939b4ab754207c978cf149be474af1bc9aa6c606bbafe7`
  - `wmain.kicad_pro` SHA-256: `39523b6f02ef0b83d93d9661fa86e729052b3c87a1ae1e4ec49d577483348f83` (**unchanged from base `c8bde0a6c`**)
  - ERC: **0 violations** (`erc.json`); Schematic↔PCB parity: **57/57 components, 42/42 named nets (0 diffs)**; Connectivity: **42/42 named nets single-group, 0 unconnected**; KiCad DRC: `shorting_items=0`, `tracks_crossing=0`, `unconnected_items=0`, `lib_footprint_issues=0`, total `526` (down from `569` at base); Containment: **PASS** (`0` crossing, `0` touching); Reviewer clearance census: **0 genuinely new sub-0.20 copper pairs** (`182` total vs `213` base; single label-unmatched pair proven identical to baseline `RV2.2 ↔ PAD_SCL` at `0.1750 mm` after `VBAT_DRAIN → GND` net rename), **0 new sub-0.25 hole pairs** (`11/11` inherited); Trackpad / Antenna / MH21 / HOLE_RESERVATION keep-outs: **0 new hits**; `JINT_L`/`JINT_R` pad fields byte-identical; `Edge.Cuts` outline & symmetry unchanged (`3126.663 mm²`, `symdiff = 0.1000 mm²`); all 6 new `GND` vias non-POFV (`0.90–3.16 mm` from pads).
- **PO decision points / still open:** (1) Approve `D2 → Q_OR (AO3401A) + R_OR` OR-ing change (Option A, implemented) vs retaining `D2` and raising low-battery warning to `≥ 3.50 V` (Option B) vs accepting cold-start gap above `3.15 V` (Option C). (2) Acknowledge residual `2.85 V < 3.00 V` cold-start boundary below warning. (3) Update case harness channel for `JBATT` at `(123.2, 105.5)` in the downstream case pass, and enforce Pin-1-to-Pin-1 verified 2-pin GH cable wiring at harness build (standard straight `GHR-02V-S` cables invert Pin 1↔Pin 2 between two top-entry headers). (4) Confirm JLCPCB CPL rotation for `LED_0603` (`C12624`) and `Q_OR` (`C15127`) at quote time. No order, charge, or fabrication release is authorized by this draft.

## D-073: Wireless power-board cell-contact method — Candidate 1 (3× Keystone 209 + 1× Keystone 228 monolithic fin-clip bridges + outer-end jumpers); retires Keystone 5231
> Renumbered 2026-12-13 (PO decision): originally recorded as D-065 on the power-board branch; D-065 is the ±11° Wing-angle decision. References to the power-contact decision as D-065 mean D-073.

- **Status:** Accepted by PO 2026-12-07. Implemented on branch `power-board-row-redesign` (`pwr-row.kicad_pcb`, SHA-256 `2f3b40581575b1c5f859a138f10c7df35bd7648256c4be1390623b16563a5785`); full record in `hardware/kicad/qualification/issue-303-pwr/REPORT-power-board-contact-fix.md`.
- **Supersession scope:** Supersedes the power-board contact embodiment of Issue #303 (Keystone 209 soldered to under-cell ear lands + Keystone 5231 positive buttons on PCB pads + F.Cu inter-cell `BRIDGE_N`/`BRIDGE_S` pours). Board outline (`176.0 × 15.4 × 0.8 mm`), cell pitch (`54.50 mm`), cell centres (`asm −54.5 / 0 / +54.5`, all `+` east / `−` west), Fin Slots 1–3 (`Edge.Cuts`), and Z ceiling (`15.35 mm` shelf / `22.00 mm` keytop) stand unchanged.
- **Decision (adopted parts & arrangement):** Adopt round-2 study `STUDY-bakeoff2-contact-neon.md` **Candidate 1 (Retained Fin-Clip Monolithic Bridge)**:
  - **3× Keystone `209`** snap-on negative leaf springs (`0.30 mm` Ni-plated spring steel, `11.77–12.09 mm` tall, `7.92 mm` wide, clips on `1.52–1.78 mm` wall) on existing case Fins 1–3 rising through unchanged PCB Fin Slots 1–3. At inter-cell **Joints 1 and 2** (`BT1+ ↔ BT2−`, `BT2+ ↔ BT3−`), each `Keystone 209` acts as a **single monolithic steel bridge**: east leaf spring contacts the next cell's `−` terminal; west `5.90 mm`-deep back leg contacts the previous cell's `+` pip directly through a **`0.80 mm` PETG `Ø6.5 mm` reverse-insertion keying aperture** centered on `(local Y = 7.70, Z = +7.35 mm)` (closing audit item C8 with `0.00 mm` added axial length).
  - **1× Keystone `228`** companion snap-on positive button with built-in recessed location facility (`0.25 mm` Ni-plated spring steel, `11.43 mm` tall, `7.92 mm` wide, clips on `1.52–1.78 mm` wall) mounted on a new side-wall-supported case **East Fin 4** (`local X [168.10, 169.75]` nom / `169.88` max, `Y [3.20, 12.20]`, `Z [+0.25, +10.50]` — zero 4th PCB slot).
  - **Two `~12 mm` `22 AWG` silicone-insulated outer-end jumper wires** from Fin 1 (`Keystone 209` #1 ear) and East Fin 4 (`Keystone 228` ear) to relocated cell-free SMT wire pads (`pwr:CELL_AA_END_WIRE_PAD`, `2.00 × 3.40 mm`, no paste) at `BT1_NEG_PAD` `local (3.20, 9.60)` (`PACK_NEG`) and `BT3_POS_PAD` `local (171.80, 5.20)` (`PACK_POS_RAW`). All under-cell pads and `F.Cu` `BRIDGE_N`/`BRIDGE_S` pours are deleted (`0.00 mm` cell lift; `0.00 mm` bottom protrusion; total contact BOM `$1.14` @ Qty 1 DigiKey; `~82 mΩ` typical contact resistance).
  - **Board-side co-fixes implemented in the same pass:** (1) `F1` (`1206L050/24WR`) moved to `local (171.60, 1.65)` clearing `BT3`'s cylinder by `+2.25 mm` body / `+2.35 mm` pad; (2) `PACK_NEG` `B.Cu` return widened to a full-length `13.45 mm` copper pour (`4.05 mm` combined N+S necks around slots) with 4W + 2E stitched vias, cutting `PACK_NEG` copper resistance from `87.8 mΩ` → `9.72 mΩ` and total PCB copper from `99.7 mΩ` → `18.09 mΩ` at 20 °C (`81.6 mΩ` recovered); (3) `J1` `GH_2P` placeholder replaced with real `JST_GH_BM02B-GHS-TBT` footprint (Carbon F-06: `1.0 × 2.8 mm` reinforcement tabs at `(±2.475, −3.35)`, asymmetric `5.75 × 4.25 mm` body), placed at `local (171.03, 11.725)` rot `−90°` with harness pin mapping preserved (`J1.1 = VBAT_OUT`, `J1.2 = PACK_NEG`; `J2.1 = PACK_POS_FUSED`, `J2.2 = VBAT_OUT`).
- **Also evaluated and rejected (round 2b, PO rejection 2026-12-07):** the **fin-less (butt-contact) configuration** was rejected because of **momentary-open risk under desk-level shock vs the board's ~1 ms holdup, and loss of reverse-insertion keying**.
- **Keystone 5231 datasheet correction (record-wide):** official Keystone engineering drawing `5231` / `5231TR` shows it is an **SMT leaf-spring contact** (`13.84 mm` tall, `7.62 × 5.08 mm` minimum pad / `6.99 mm` tail depth, `60.45 mm` AA span), **NOT** a positive button with a keying recess / location facility. Earlier Issue #303 records stating otherwise have been corrected.
- **Consequences / still open:** (1) Case follow-up inherits the exact East Fin 4, `Ø6.5 mm` keying aperture, and outer-end jumper clearance spec recorded in `.issue303-runtime/design-note.md`. (2) **Open bench gate:** `Keystone 209` back-leg positive contact through the `0.80 mm` PETG `Ø6.5 mm` keying aperture (and minimum-length `49.20 mm` AA preload / optional `0.50 mm` shim check) is **not bench-verified** and remains an outstanding bench gate prior to manufacturing release. (3) Parts ordering remains a separate PO gate.

## D-074: Case adoption — Neon round-3 case with follow-up passes 1–4 (Issue #292)

- **Status:** Accepted by PO 2026-12-10 (「Neon案を採用する」); follow-up
  items decided 2026-12-13 (JBATT pocket, H2/H3 crescent seats, shell
  1A standoffs, HC6 frame-0 exception, shell relief slots + hinge-pin
  grooves). Recorded 2026-12-13 per PO decision pack.
- **Decision:** Nine-part case, Z ≤ 22.000, on branch history
  case-redesign-overlap → case-followup-3 (pass 4 tip 6940ca462,
  verify 101 PASS / 0 FAIL / 6 DISP). Physical checks pending print:
  HC6 retention, keycap skirt vs JBATT, Main uplift.
- **J1 note (power board, PO 2026-12-13):** tab copper-to-edge
  0.22 mm accepted; specify precision routing (±0.1) at order;
  JLCPCB CLOSE explicitly noted in FABRICATION.md.

## D-075 · Main respin and matching case, 2026-12-14

**Status** — PO authorized the respin. This entry identifies the integration
candidate for review. Fabrication, purchasing and final PO adoption remain open.

D-074 used Main SHA-256
`7d7a8c20ca749d2a7b3dca4bd631015358a360f8e62b38e481f72ab6f1205779`
after 8cb7e3a43 and 2041d3dd6 relocated vias on the D-072 circuit.
The PMO permits changes to escapes while retaining mating pads and outline.
The new [Main PCB](../hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb)
at 508b55d8a has SHA-256
`b9e54f1cdc87796189c30b723e81fd45712493d2a19c6f7fbebc00ef4944ea78`.
Use its matching case inputs, centre infill, central shell and south
plunger. Retain D-065 Wing angles, D-069 mating lands, D-071 outline,
D-072 circuit and D-073 power row. The earlier SW1 cover access and
mushroom plunger instructions are retired. The trackpad cover stays intact.

SW1 at PCB (95,139.65) faces south. JPAD at (115.30,94.25) accepts
the F-10 J1 footprint. The 315° cover boss starts at Z 9.45.
D-057 now applies at X 69.3–80.9, Y 113.55–123.4, following U1.
See [the verification record](../hardware/kicad/qualification/issue-292-wmain/REPORT-respin.md)
for residuals and sample checks.

### Round 2 board inputs

Use revision `17800248c` for Main, Wing 17L, Wing 17R and the power row.
[Case inputs](../hardware/case/issue-overlap-redesign/inputs.json) give
the four PCB hashes. The interface JSON remains at `0f3d69f45`.
Removing open branches preserved the mating lands and board profiles.
The D-073 end pads formerly called BT1_NEG_PAD and BT3_POS_PAD now use
BT1 and BT3 respectively. The contact bench gate remains open.

## D-076 · Direct Cirque connection on Main, 2026-12-19 · placement hold

The PO removed the separate F-10 board from the order set. This supersedes
the JPAD adapter plan in D-075. Retain f10-trackpad-adapter at c2386a392
as a reference. The existing six-way Main cannot accept a direct 12-way cable.

For TM040040-2023-302 I²C with a pin-preserving cable, use module pin
4 PAD_DR, 9 PAD_SCL, 10 PAD_SDA, 11 GND and 12 gated PAD_3V3. Leave
1–3 and 5–8 open. Verify contact faces and continuity before applying power.
See the [Cirque specification](https://www.mouser.com/pdfdocs/TM040040_SPI-I2C-PINNTrackpad_SPEC1-21.pdf)
and the F-10 reference README and J2 land.

Hirose FH12-12S-0.5SH(55) is the candidate. Its 12.10 × 7.90 mm courtyard
at the D-075 origin extends 2.686 mm² beyond the board and intersects
RPU2. The rotated northwest locations screened at 0.05 mm pitch all
require rerouting. Rework placement and copper before releasing Main.
Preserve the JINT lands, outline and trackpad exclusion. No direct-connect
manufacturing release exists.

## D-078 · Populated Cirque seat, 2026-12-19 · Case prototype

Keep the D-053 centre (0,48) and Z12.70 surface. Use the D-076 I²C
TM040040-2023-302 envelope, Ø40 × 5.35 including the upper thickness
tolerance. Open the shell through Ø40.50. Fixture the surface flush and
bond the module edge to the 1.60 mm high peripheral lands. Keep adhesive
away from the separate FFC and JBATT. The cover locates around the module with
0.20 radial clearance and supplies no axial clamp. Qualify edge adhesion,
creep and touch deflection on hardware before release.

Replace the two Main support posts with three R3 supports ending at Z6
at (±15,48) and (−5,67). Retain the perimeter ledge and four shell
fasteners. Reserve a 9 mm rounded passage toward the northwest FH12
candidate. Verify the cable drawing, bend and service loop before routing.

At maximum thickness the underside is Z7.35, only 0.15 above nominal
bare Main. Gauge the finished stack including local board bow, exposed
pads and adhesive. Require at least 0.05 free gap and reject any build
with more than 0.10 combined loss. Z12.40 cannot serve as a lower
assembly target. D-076 and the fabrication hold remain in force.

## D-079 — F-10 Option A · approved 2026-12-19 20:28 JST

The PO selected an internal routed Main opening under Cirque J1 and
Hirose FH12-12S-0.5SH(55) on Main B.Cu. TM040040-2023-302 has a vertical
Molex 78127-1128 non-ZIF receptacle and takes a separate 12-way 0.50 mm
jumper. There is no captive tail or JST SH. This amends D-076 and retires
the D-078 northwest shell passage. Keep Z12.70, the external profile,
JINT and the four-board set. Hand-solder JPAD on prototypes. Maintain the
fabrication hold through sample metrology, cable qualification, independent
PMO review and subsequent requote. See docs/f10-optionA.md.
