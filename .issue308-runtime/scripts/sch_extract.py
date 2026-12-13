#!/usr/bin/env python3
"""Extract from a .kicad_sch: lib symbol pin maps, placed instances (ref, lib, dnp/bom flags)."""
import re, sys, json

def sexp_blocks(s, start_token):
    """Yield top-level blocks starting with start_token (naive paren matching)."""
    i = 0
    while True:
        j = s.find(start_token, i)
        if j < 0: return
        depth = 0; k = j
        while k < len(s):
            c = s[k]
            if c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: break
            k += 1
        yield s[j:k+1]
        i = k + 1

def main(path, out):
    s = open(path).read()
    pins = {}
    # lib symbols: find pin entries with name+number anywhere (lib defs only appear in lib_symbols)
    lib_end = s.find('(lib_symbols')
    # pins inside lib_symbols section: take text between (lib_symbols and the first top-level (symbol placed instance marker '(symbol (lib_id'
    placed_at = s.find('(symbol\n\t\t(lib_id', lib_end)
    if placed_at < 0: placed_at = s.find('(symbol (lib_id', lib_end)
    libtxt = s[lib_end:placed_at] if placed_at > lib_end else s[lib_end:]
    for m in re.finditer(r'\(name "([^"]*)"\)\s*\(number "([^"]*)"', libtxt):
        pins[m.group(2)] = m.group(1)
    insts = []
    for blk in sexp_blocks(s, '(symbol'):
        if '(lib_id' not in blk: continue
        ref = re.search(r'\(property "Reference" "([^"]*)"', blk)
        lib = re.search(r'\(lib_id "([^"]*)"', blk)
        val = re.search(r'\(property "Value" "([^"]*)"', blk)
        dnp = '(dnp yes)' in blk
        bom = '(exclude_from_bom yes)' in blk
        onb = '(on_board no)' in blk
        insts.append({"ref": ref.group(1) if ref else "?", "lib": lib.group(1) if lib else "?",
                      "value": val.group(1) if val else "", "dnp": dnp,
                      "exclude_from_bom": bom, "on_board_no": onb})
    json.dump({"pins": pins, "instances": insts}, open(out, "w"), indent=1)
    print(f"{path}: {len(pins)} lib pins, {len(insts)} instances")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
