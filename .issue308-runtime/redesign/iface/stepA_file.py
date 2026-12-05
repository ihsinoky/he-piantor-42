#!/usr/bin/env python3
"""Step A (file level): remove J2/J3 footprints from wmain.kicad_pcb, insert
JINT_R (OVERLAP14) / JINT_L (OVERLAP14M) pad-field footprints per design.json,
and insert the B.Cu keepout zone MH21_L_CLEARANCE (r1.60 disc at the covered
Wing-L MH_21_2 hole). Pad world positions are verified separately in pcbnew."""
import json, math, os, re, sys, uuid

BOARD = os.path.expanduser("~/workspace/projects/he-piantor-interfacedesign/hardware/kicad/qualification/issue-292-wmain/wmain.kicad_pcb")
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "design.json")))

txt = open(BOARD).read()
netid = {m.group(2): int(m.group(1)) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', txt)}

def blocks(text, kind):
    out = []
    for m in re.finditer(r'\n\t\(' + kind + r'[ \n]', text):
        start = m.start() + 1
        depth = 0; j = start
        while True:
            c = text[j]
            if c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: break
            j += 1
        out.append((start, j + 1, text[start:j + 1]))
    return out

# --- remove J2 / J3 footprint blocks
removed = 0
for start, end, blk in reversed(blocks(txt, "footprint")):
    if '"Reference" "J2"' in blk or '"Reference" "J3"' in blk:
        assert "FH12" in blk, blk[:200]
        txt = txt[:start] + txt[end + 1:] if txt[end:end + 1] == "\n" else txt[:start] + txt[end:]
        removed += 1
print("removed footprints:", removed)
assert removed == 2

def u4(): return str(uuid.uuid4())

def pad_block(n, net, lx, ly, prot):
    nid = netid[net]
    return (f'\t\t(pad "{n}" smd rect\n'
            f'\t\t\t(at {lx:.4f} {ly:.4f} {prot})\n'
            f'\t\t\t(size 0.8 4.6)\n'
            f'\t\t\t(layers "B.Cu" "B.Mask")\n'
            f'\t\t\t(net {nid} "{net}")\n'
            f'\t\t\t(uuid "{u4()}")\n'
            f'\t\t)\n')

def fp_block(name, ref, pos, angle, ly, en_net, prot):
    pads = ""
    for pd_ in D["sides"]["R" if ref == "JINT_R" else "L"]["pads"]:
        n = pd_["k"] + 1
        net = en_net if pd_["net"] == "EN" else pd_["net"]
        lx = (7.5 - n) * 1.27
        pads += pad_block(n, net, lx, ly, prot)
    return (f'\t(footprint "{name}"\n'
            f'\t\t(layer "B.Cu")\n'
            f'\t\t(uuid "{u4()}")\n'
            f'\t\t(at {pos[0]:.4f} {pos[1]:.4f} {angle})\n'
            f'\t\t(descr "Overlap-solder joint pad field, 14 lanes 1.27mm pitch, edge-reaching (D-069)")\n'
            f'\t\t(tags "overlap joint D-069")\n'
            f'\t\t(property "Reference" "{ref}"\n'
            f'\t\t\t(at 0 4.2 0)\n'
            f'\t\t\t(layer "B.SilkS")\n'
            f'\t\t\t(hide yes)\n'
            f'\t\t\t(uuid "{u4()}")\n'
            f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n'
            f'\t\t)\n'
            f'\t\t(property "Value" "{name}"\n'
            f'\t\t\t(at 0 -4.2 0)\n'
            f'\t\t\t(layer "B.Fab")\n'
            f'\t\t\t(hide yes)\n'
            f'\t\t\t(uuid "{u4()}")\n'
            f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n'
            f'\t\t)\n'
            f'\t\t(attr smd)\n'
            f'{pads}'
            f'\t\t(embedded_fonts no)\n'
            f'\t)\n')

# row centres on the edge (board coords) from design edges + u_centre
def centre_edge(side):
    s = D["sides"][side]
    p0 = s["edge_p0"]; d = s["dir_south"]
    return (p0[0] + d[0] * D["u_centre"], p0[1] + d[1] * D["u_centre"])

blk_r = fp_block("OVERLAP14", "JINT_R", centre_edge("R"), -79, +2.30, "MUX_EN1", 281)
blk_l = fp_block("OVERLAP14M", "JINT_L", centre_edge("L"), -101, -2.30, "MUX_EN0", 259)

# --- keepout zone (B.Cu) disc r1.60 at the covered Wing-L MH_21_2 hole
cx, cy = D["l_mh21_keepout"]["centre_main_board"]
r = D["l_mh21_keepout"]["rule_area_r"]
pts = " ".join(f"(xy {cx + r * math.cos(2 * math.pi * i / 32):.6f} {cy + r * math.sin(2 * math.pi * i / 32):.6f})" for i in range(32))
zone = (f'\t(zone\n'
        f'\t\t(net 0)\n'
        f'\t\t(net_name "")\n'
        f'\t\t(layer "B.Cu")\n'
        f'\t\t(uuid "{u4()}")\n'
        f'\t\t(name "MH21_L_CLEARANCE")\n'
        f'\t\t(hatch edge 0.5)\n'
        f'\t\t(connect_pads (clearance 0))\n'
        f'\t\t(min_thickness 0.25)\n'
        f'\t\t(filled_areas_thickness no)\n'
        f'\t\t(keepout\n'
        f'\t\t\t(tracks not_allowed)\n'
        f'\t\t\t(vias not_allowed)\n'
        f'\t\t\t(pads allowed)\n'
        f'\t\t\t(copperpour not_allowed)\n'
        f'\t\t\t(footprints allowed)\n'
        f'\t\t)\n'
        f'\t\t(placement (enabled no) (sheetname ""))\n'
        f'\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n'
        f'\t\t(polygon (pts {pts}))\n'
        f'\t)\n')

# insert footprints + zone before the final closing paren of the root
tail = txt.rstrip()
assert tail.endswith(")")
insert_at = len(txt.rstrip()) - 1
txt = txt[:insert_at] + blk_r + blk_l + zone + txt[insert_at:]
open(BOARD, "w").write(txt)
print("inserted JINT_R at", centre_edge("R"), " JINT_L at", centre_edge("L"), " keepout at", (cx, cy), "r", r)
