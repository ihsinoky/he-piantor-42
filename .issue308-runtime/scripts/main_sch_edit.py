#!/usr/bin/env python3
"""Main schematic surgery (text-level, minimal diff):
 1. SW1 value "TACT (bring-up)" -> "TACT" (population; BOM disposition is
    regenerated separately).
 2. Remove no_connect markers at U1 pin 55 (P1.08) and pin 63 (P1.04).
 3. Clone RLED/DLED chains into a new column x=349.25 as RLED_L/DLED_L
    (driver U1.55/P1.08) and RLED_R/DLED_R (driver U1.63/P1.04), with the
    same wire-stub + label pattern as the existing centre chain.
Usage: main_sch_edit.py <wmain.kicad_sch>"""
import sys, re, uuid

path = sys.argv[1]
txt = open(path).read()
orig_len = len(txt)

def block_at(s, start):
    depth = 0; i = start
    while True:
        c = s[i]
        if c == '(': depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0: return s[start:i + 1]
        i += 1

def U():
    return str(uuid.uuid4())

# ---- 1. SW1 value ----
assert txt.count('"TACT (bring-up)"') == 1
txt = txt.replace('"TACT (bring-up)"', '"TACT"')
print('SW1 value -> TACT')

# ---- 2. remove no_connects at U1.55 / U1.63 ----
for at, uu in (('73.66 85.09', '6b30e499-347a-408f-acaa-5ec7af98c7a8'),
               ('73.66 105.41', '81d2ff86-5744-48ca-b648-7ee98dfbdaac')):
    pat = f' (no_connect (at {at}) (uuid "{uu}"))'
    assert pat in txt, pat
    txt = txt.replace(pat, '')
    print('removed no_connect at', at)

# ---- 3. clone symbol blocks ----
def get_block(ref):
    for m in re.finditer(r'\(symbol \(lib_id ', txt):
        blk = block_at(txt, m.start())
        if f'(property "Reference" "{ref}"' in blk:
            return blk
    raise AssertionError(ref)

def fmt(v):
    s = f'{v:.2f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s

def clone(block, old_ref, new_ref, new_x, new_y, y0):
    b = block
    # shift the three (at ...) rows: y0-8 (Reference), y0 (symbol/footprint/datasheet), y0+8 (Value)
    for old_y, new_yv in ((y0 - 8, new_y - 8), (y0 + 8, new_y + 8), (y0, new_y)):
        old = f'(at 254.0 {old_y} 0)'
        assert old in b, (old_ref, old)
        b = b.replace(old, f'(at {fmt(new_x)} {fmt(new_yv)} 0)')
    b = b.replace(f'(property "Reference" "{old_ref}"', f'(property "Reference" "{new_ref}"')
    b = b.replace(f'(reference "{old_ref}")', f'(reference "{new_ref}")')
    b = re.sub(r'\(uuid "[^"]+"\)', f'(uuid "{U()}")', b, count=1)
    return b

rled = get_block('RLED')
dled = get_block('DLED')
new_blocks = []
new_blocks.append(clone(rled, 'RLED', 'RLED_L', 349.25, 151.13, 151.13000000000002))
new_blocks.append(clone(dled, 'DLED', 'DLED_L', 349.25, 173.99, 173.99000000000004))
new_blocks.append(clone(rled, 'RLED', 'RLED_R', 349.25, 196.85, 151.13000000000002))
new_blocks.append(clone(dled, 'DLED', 'DLED_R', 349.25, 219.71, 173.99000000000004))
print('cloned 4 symbol blocks')

# ---- wires + labels ----
def wire(x1, y1, x2, y2):
    return (f'(wire (pts (xy {fmt(x1)} {fmt(y1)}) (xy {fmt(x2)} {fmt(y2)})) '
            f'(stroke (width 0) (type solid)) (uuid "{U()}"))')

def label(name, x, y, justify):
    return (f'(label "{name}" (at {fmt(x)} {fmt(y)} 0) '
            f'(effects (font (size 1 1)) (justify {justify} bottom)) (uuid "{U()}"))')

CX = 349.25
for y, drv, anode in ((151.13, 'LED_DRV_L', 'LED_A_L'), (196.85, 'LED_DRV_R', 'LED_A_R')):
    # RLED_x: pin1 (left) <- drv, pin2 (right) -> anode net
    new_blocks.append(wire(CX - 3.81, y, CX - 8.89, y))
    new_blocks.append(label(drv, CX - 8.89, y, 'right'))
    new_blocks.append(wire(CX + 3.81, y, CX + 8.89, y))
    new_blocks.append(label(anode, CX + 8.89, y, 'left'))
for y, anode in ((173.99, 'LED_A_L'), (219.71, 'LED_A_R')):
    # DLED_x: pin1 A (left) <- anode net, pin2 K (right) -> GND
    new_blocks.append(wire(CX - 3.81, y, CX - 8.89, y))
    new_blocks.append(label(anode, CX - 8.89, y, 'right'))
    new_blocks.append(wire(CX + 3.81, y, CX + 8.89, y))
    new_blocks.append(label('GND', CX + 8.89, y, 'left'))
# U1 stubs: pin55 (73.66,85.09) LED_DRV_L, pin63 (73.66,105.41) LED_DRV_R
new_blocks.append(wire(73.66, 85.09, 78.74, 85.09))
new_blocks.append(label('LED_DRV_L', 78.74, 85.09, 'left'))
new_blocks.append(wire(73.66, 105.41, 78.74, 105.41))
new_blocks.append(label('LED_DRV_R', 78.74, 105.41, 'left'))
print('built', len(new_blocks), 'new blocks')

anchor = ' (sheet_instances'
assert anchor in txt
txt = txt.replace(anchor, ' ' + ' '.join(new_blocks) + anchor, 1)
open(path, 'w').write(txt)
print(f'written {path}: {orig_len} -> {len(txt)} chars')
