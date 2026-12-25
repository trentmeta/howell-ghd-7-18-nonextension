# No third resolution for the fixed published 2-GHD₃(7,18;1)

**COMPUTATIONALLY VERIFIED (fixed instance):** the published
2-GHD₃(7,18;1) generalized Howell design below admits exactly **one**
parallel class orthogonal to its two given resolutions. A third
resolution would require seven disjoint such classes partitioning
all 42 blocks. Therefore no third resolution exists for this fixed
design. 36 of its 42 blocks belong to no compatible class at all.

No prior claim for this nonextension statement was found as of
December 25, 2026, in the sources examined (see `REGATE.md`); that
search has limitations and does not establish universal absence of
prior work. Priority is uncertain. This is a narrow finite result,
not a solution of a general conjecture.

Disclosure: prepared with AI assistance.

## The design

Source: P. R. J. Östergård, *Classifying generalized Howell
designs*, Designs, Codes and Cryptography 93 (2025), 4659–4670,
https://doi.org/10.1007/s10623-025-01694-w. Dataset:
https://zenodo.org/records/13884559, file `7-18.txt`
(277 bytes, MD5 `293b9c7bf51ad6bcdcfdb301fd986461`,
SHA256 `3f6c83c0480f8d03c38d0079566c04a86c536c2aa98d28c52b97d0c305768a31`),
included here unchanged.

The file lists the design in permutation-code form: 18 codewords
(symbols 0–17), each a permutation of 0–6. The block at row `v`,
column `j` is the set of symbols whose codeword has value `v` at
coordinate `j`. Nonempty blocks are triples; there are 42 of them
in a 7×7 array, each row and each column partitioning the 18
symbols, with all 126 symbol pairs distinct.

A *compatible parallel class* is six blocks pairwise disjoint in
symbols with pairwise distinct rows and pairwise distinct columns.

## Result

Exactly one compatible parallel class exists (zero-based labels):

| Row | Column | Triple |
|---:|---:|:---|
| 0 | 6 | 1, 7, 14 |
| 1 | 2 | 5, 12, 16 |
| 2 | 3 | 0, 8, 17 |
| 3 | 1 | 3, 13, 15 |
| 4 | 0 | 9, 10, 11 |
| 6 | 4 | 2, 4, 6 |

Consequently the fixed design has no third resolution orthogonal
to both given resolutions.

**Conditional corollary.** Given the published classification of
the 2-GHD₃(7,18;1) up to row/column/symbol permutation and
transpose, no equivalent realization admits a third compatible
resolution, since those symmetries preserve the class count. This
corollary is conditional on that published classification, which
is not re-proved here. No claim is made about other parameters or
other definitions of higher-dimensional designs.

## Verification

Two independent exact implementations agree:

- `solver.py` — row-by-row recursion over the omitted row
  (252 recursive calls), writes `certificate.json`.
- `verify.py` — separate brute force over all
  C(42,6) = 5,245,786 six-block subsets with a bit-mask predicate
  (six blocks are compatible iff their row/column/symbol bits
  union to 30 distinct bits). It re-authenticates the input by
  MD5/SHA256, validates the certificate, and rejects 13/13
  deliberately corrupted certificate variants.

Reproduce (Python 3.10+, standard library only):

```sh
sha256sum -c SHA256SUMS.txt
python3 solver.py
python3 verify.py
```

## Files

- `7-18.txt` — authenticated published input, unchanged.
- `solver.py`, `certificate.json` — exact enumeration and certificate.
- `verify.py` — independent verifier and mutation tests.
- `REGATE.md` — prior-art search record and its limitations.
- `SHA256SUMS.txt` — bundle manifest.
