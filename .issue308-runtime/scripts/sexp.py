"""Minimal S-expression parser/serializer for KiCad files.
Atoms keep their original token text (quoted strings stay quoted) so a
parse->serialize round trip is byte-stable for untouched subtrees."""

def tokenize(text):
    toks, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c in ' \t\r\n':
            i += 1
        elif c in '()':
            toks.append(c); i += 1
        elif c == '"':
            j = i + 1
            while j < n and text[j] != '"':
                if text[j] == '\\': j += 1
                j += 1
            toks.append(text[i:j + 1]); i = j + 1
        else:
            j = i
            while j < n and text[j] not in ' \t\r\n()':
                j += 1
            toks.append(text[i:j]); i = j
    return toks

def parse(text):
    toks = tokenize(text)
    pos = 0
    def rec():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t == '(':
            out = []
            while toks[pos] != ')':
                out.append(rec())
            pos += 1
            return out
        return t
    tree = rec()
    assert pos == len(toks)
    return tree

def serialize(node, indent=0):
    if isinstance(node, str):
        return node
    if not node:
        return '()'
    # keep short leaf lists on one line; this is only for edited regions —
    # untouched regions are re-serialized too, so use KiCad-like spacing:
    # single space between elements, no newlines (file is one line anyway).
    return '(' + ' '.join(serialize(c, indent + 1) for c in node) + ')'

def find_all(node, head, out=None):
    if out is None: out = []
    if isinstance(node, list):
        if node and node[0] == head:
            out.append(node)
        for c in node:
            find_all(c, head, out)
    return out

def child(node, head):
    for c in node:
        if isinstance(c, list) and c and c[0] == head:
            return c
    return None

def unq(tok):
    return tok[1:-1] if isinstance(tok, str) and tok.startswith('"') else tok
