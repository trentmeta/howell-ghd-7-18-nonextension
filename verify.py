#!/usr/bin/env python3
"""Independent verifier: brute force over ALL C(42,6)=5,245,786
six-block subsets, bit-mask predicate, no shared search code with
solver.py. Also validates certificate.json and runs 13 mutation
tests that must all be rejected.
"""
import json, hashlib, itertools, pathlib, copy, sys

HERE = pathlib.Path(__file__).parent
EXPECTED_MD5 = "293b9c7bf51ad6bcdcfdb301fd986461"
EXPECTED_SHA256 = "3f6c83c0480f8d03c38d0079566c04a86c536c2aa98d28c52b97d0c305768a31"

def decode():
    raw = (HERE / "7-18.txt").read_bytes()
    assert hashlib.md5(raw).hexdigest() == EXPECTED_MD5
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_SHA256
    lines = raw.decode().strip().splitlines()
    cw = [list(map(int, l.split())) for l in lines[2:-1]]
    assert len(cw) == 18
    blocks = []
    for v in range(7):
        for j in range(7):
            syms = [s for s in range(18) if cw[s][j] == v]
            if syms:
                blocks.append((v, j, tuple(syms)))
    assert len(blocks) == 42 and all(len(b[2]) == 3 for b in blocks)
    return blocks

def mask(b):
    v, j, syms = b
    m = (1 << v) | (1 << (7 + j))
    for s in syms: m |= 1 << (14 + s)
    return m  # 1 row + 1 col + 3 symbol bits = 5 bits

def brute(blocks):
    masks = [mask(b) for b in blocks]
    found, total = [], 0
    for combo in itertools.combinations(range(42), 6):
        total += 1
        u = 0
        for i in combo: u |= masks[i]
        if bin(u).count("1") == 30:  # all rows/cols/symbols disjoint
            found.append(combo)
    assert total == 5245786, total
    return found, total

def check_cert(cert, blocks, found):
    assert cert["input_md5"] == EXPECTED_MD5
    assert cert["input_sha256"] == EXPECTED_SHA256
    cb = [(b["row"], b["col"], tuple(b["symbols"])) for b in cert["blocks"]]
    assert sorted(cb) == sorted(blocks)
    assert cert["class_count"] == len(found) == 1
    cls = cert["compatible_parallel_classes"]
    assert len(cls) == 1 and len(cls[0]) == 6
    got = sorted((b["row"], b["col"], tuple(b["symbols"])) for b in cls[0])
    want = sorted(blocks[i] for i in found[0])
    assert got == want, (got, want)
    assert cert["third_resolution_exists"] is False
    assert cert["classes_needed_for_third_resolution"] == 7
    # 36 of 42 blocks in no compatible class
    used = set(found[0]); assert len(used) == 6
    return True

def mutations(cert, blocks, found):
    tests = []
    def add(name, fn):
        c = copy.deepcopy(cert); fn(c); tests.append((name, c))
    add("md5 altered", lambda c: c.update(input_md5="0" * 32))
    add("sha256 altered", lambda c: c.update(input_sha256="0" * 64))
    add("class_count 2", lambda c: c.update(class_count=2))
    add("class_count 0", lambda c: c.update(class_count=0))
    add("third resolution true", lambda c: c.update(third_resolution_exists=True))
    add("needed 1", lambda c: c.update(classes_needed_for_third_resolution=1))
    add("block symbol changed", lambda c: c["blocks"][0].update(symbols=[0, 1, 2]))
    add("block row changed", lambda c: c["blocks"][0].update(row=6))
    add("block col changed", lambda c: c["blocks"][0].update(col=6))
    add("block dropped", lambda c: c.update(blocks=c["blocks"][:-1]))
    add("class block swapped", lambda c: c["compatible_parallel_classes"][0].__setitem__(
        0, {"row": 0, "col": 0, "symbols": [0, 6, 9]}))
    add("class truncated", lambda c: c["compatible_parallel_classes"].__setitem__(
        0, c["compatible_parallel_classes"][0][:-1]))
    add("extra class added", lambda c: c["compatible_parallel_classes"].append(
        c["compatible_parallel_classes"][0]))
    rejected = 0
    for name, c in tests:
        try:
            check_cert(c, blocks, found)
            print(f"MUTATION NOT REJECTED: {name}")
        except Exception:
            rejected += 1
    return rejected, len(tests)

if __name__ == "__main__":
    blocks = decode()
    found, total = brute(blocks)
    print(f"subsets_examined={total} compatible_classes={len(found)}")
    for i in found[0]: print(blocks[i])
    cert = json.loads((HERE / "certificate.json").read_text())
    check_cert(cert, blocks, found)
    print("certificate: OK")
    rej, n = mutations(cert, blocks, found)
    print(f"mutations_rejected={rej}/{n}")
    assert rej == n == 13
    print("VERIFIED: exactly one compatible parallel class; "
          "no third resolution for the fixed design.")
