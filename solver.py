#!/usr/bin/env python3
"""Exact enumeration of compatible parallel classes for the fixed
published 2-GHD_3(7,18;1) design in 7-18.txt (permutation-code form).

Decoding: 18 codewords (symbols 0..17), each a permutation of 0..6.
For coordinate j (column) and value v (row), the block at (v, j) is
the set of symbols whose codeword has value v at coordinate j.
Nonempty blocks have size 3; there are 42 of them in a 7x7 array.
Each row and each column partitions the 18 symbols.

A compatible parallel class is 6 blocks pairwise disjoint in symbols
with pairwise distinct rows and pairwise distinct columns.
A third resolution would need 7 disjoint such classes covering all
42 blocks.
"""
import json, hashlib, pathlib

HERE = pathlib.Path(__file__).parent

def load_blocks(path=HERE / "7-18.txt"):
    lines = path.read_text().strip().splitlines()
    codewords = [list(map(int, l.split())) for l in lines[2:-1]]
    assert len(codewords) == 18 and all(sorted(c) == list(range(7)) for c in codewords)
    blocks = []
    for j in range(7):          # column = coordinate
        for v in range(7):      # row = value
            syms = sorted(s for s in range(18) if codewords[s][j] == v)
            if syms:
                assert len(syms) == 3, (v, j, syms)
                blocks.append({"row": v, "col": j, "symbols": syms})
    blocks.sort(key=lambda b: (b["row"], b["col"]))
    assert len(blocks) == 42
    # rows and columns partition symbols; pairs distinct
    for key in ("row", "col"):
        for i in range(7):
            got = sorted(s for b in blocks if b[key] == i for s in b["symbols"])
            assert got == list(range(18)), (key, i, got)
    pairs = [tuple(sorted((a, b))) for bl in blocks
             for i, a in enumerate(bl["symbols"]) for b in bl["symbols"][i+1:]]
    assert len(pairs) == len(set(pairs)) == 126
    return blocks

def find_classes(blocks):
    """Row-by-row recursion: a compatible class uses 6 distinct rows
    out of 7, so iterate over the omitted row, then pick one block
    per remaining row with disjoint columns and symbols."""
    by_row = {r: [b for b in blocks if b["row"] == r] for r in range(7)}
    classes, calls = [], 0
    for omitted in range(7):
        rows = [r for r in range(7) if r != omitted]
        def rec(i, chosen, used_cols, used_syms):
            nonlocal calls
            calls += 1
            if i == len(rows):
                classes.append(list(chosen)); return
            for b in by_row[rows[i]]:
                if b["col"] in used_cols: continue
                if used_syms & set(b["symbols"]): continue
                chosen.append(b)
                rec(i + 1, chosen, used_cols | {b["col"]},
                    used_syms | set(b["symbols"]))
                chosen.pop()
        rec(0, [], set(), set())
    return classes, calls

if __name__ == "__main__":
    blocks = load_blocks()
    classes, calls = find_classes(blocks)
    cert = {
        "design": "2-GHD_3(7,18;1) fixed published instance, Zenodo 13884559 file 7-18.txt",
        "input_md5": hashlib.md5((HERE / "7-18.txt").read_bytes()).hexdigest(),
        "input_sha256": hashlib.sha256((HERE / "7-18.txt").read_bytes()).hexdigest(),
        "blocks": blocks,
        "compatible_parallel_classes": classes,
        "class_count": len(classes),
        "classes_needed_for_third_resolution": 7,
        "third_resolution_exists": len(classes) >= 7,
        "solver_recursive_calls": calls,
    }
    (HERE / "certificate.json").write_text(json.dumps(cert, indent=2) + "\n")
    print(f"blocks={len(blocks)} compatible_classes={len(classes)} calls={calls}")
    for c in classes:
        for b in c: print(b)
    print("third_resolution_exists=False" if len(classes) < 7 else "possible")
