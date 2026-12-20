# L-trominoes in a square

An L-tromino consists of three unit squares in an L shape. The task is to pack n of them into the smallest possible square.
Each piece may be rotated freely, and pieces may touch. Four packings in this folder are smaller than the best values
on Erich Friedman's Packing Center. Twenty more cover counts from 51 to 100, beyond the end of his table.

| Count | Side here | Best value before | Gain |
|---:|---|---|---:|
| 28 | 8 + 5√2/4 ≈ 9.767766953 | 9.79450+ (Joshua Wolk, September 2026), on Friedman's page | 0.27% |
| 29 | 17/2 + √2 ≈ 9.914213562 | (27 + 9√2)/4 ≈ 9.931980515 (Yanis Gomes, October 2026), on Friedman's page | 0.179% |
| 35 | 8 + 2√2 ≈ 10.828427125 | 9(1 + √2)/2 ≈ 10.863961031 (Maurizio Morandi, October 2026), on Friedman's page | 0.327% |
| 43 | 21/2 + √2 ≈ 11.914213562 | (35 + 9√2)/4 ≈ 11.931980515 (Maurizio Morandi, October 2026), on Friedman's page | 0.149% |

For 28 pieces the packing is also the record on [MinMax Arena, P91, n = 28](https://minmaxarena.com/en/problems/ells-in-square/p91-n28-v1),
set on 20 December 2026 at 10:14 UTC with the value 9.767767041. The Arena takes nine decimals, so its value lies slightly
above the exact side. It replaced my earlier Arena record of 9.792633543.

For 29 and 35 pieces the sides equal my Arena records of 14 December 2026, with the values 9.914213599 for
[n = 29](https://minmaxarena.com/en/problems/ells-in-square/p91-n29-v1) and 10.828427199 for
[n = 35](https://minmaxarena.com/en/problems/ells-in-square/p91-n35-v1). The files in `to-100/data/` give exact
coordinates for these sides. The Arena covers 1 to 40 pieces, so the packings of 43 and more pieces are recorded here only.

These are upper bounds. Optimality is open.

<p>
<img src="L28-numbered.svg" width="380" alt="28 L-trominoes in a square of side 8 + 5√2/4">
<img src="L43-numbered.svg" width="380" alt="43 L-trominoes in a square of side 21/2 + √2">
</p>
<p>
<img src="to-100/L029.svg" width="380" alt="29 L-trominoes in a square of side 17/2 + √2">
<img src="to-100/L035.svg" width="380" alt="35 L-trominoes in a square of side 8 + 2√2">
</p>

28 and 43 pieces above, 29 and 35 pieces below. Tilted pieces are orange.

## The four constructions

For 28 pieces, two staircases of Ls on the unit grid fill opposite corners (pieces 1–14 and 15–22). The six other Ls fit
between them. Three of these are tilted by 45°, each in a separate gap.

For 43 pieces, two staircases fill opposite corners (pieces 1–18 and 19–33). Eight Ls pair up into four 2 × 3 rectangles,
which together form one 2 × 12 rectangle tilted by 45°. This rectangle lies in the strip between the lines x + y = 11 and
x + y = 2s − 10. The strip has width 2 exactly when s = 21/2 + √2.

The [PDF](L-trominoes-28-43.pdf) gives the numbered assembly and the exact positions for 28 and 43 pieces.

For 29 pieces, 21 upright Ls fill two opposite corners, and eight Ls tilted by 45° lie along the diagonal between them.
For 35 pieces, 14 tilted Ls fill a diagonal strip of width 4 between 21 upright ones.

## 51 to 100 pieces

Friedman's table ends at 50 pieces. The folder [`to-100/`](to-100/) holds 20 packings for larger counts, all with
exact coordinates.

Let k be the integer part of the side. If every L is upright, a square of side below k + 1 holds at most k² unit cells:
each cell then has its lower-left corner in a square of side below k, and two such corners in the same unit grid square
would make their cells overlap. Each packing below holds 3n cells, which is more than k². The Ls tilted by 45° make this
possible.

| Count n | Exact side | Side to 8 decimals | Tilted Ls | k | 3n − k² |
|---:|---|---:|---:|---:|---:|
| 51 | 23/2 + √2 | 12.91421356 | 10 | 12 | 9 |
| 57 | 23/2 + 3√2/2 | 13.62132034 | 16 | 13 | 2 |
| 58 | 11 + 2√2 | 13.82842712 | 21 | 13 | 5 |
| 59 | 25/2 + √2 | 13.91421356 | 11 | 13 | 8 |
| 66 | 25/2 + 3√2/2 | 14.62132034 | 16 | 14 | 2 |
| 67 | 12 + 2√2 | 14.82842712 | 22 | 14 | 5 |
| 68 | 21√2/2 | 14.84924240 | 24 | 14 | 8 |
| 69 | 15/2 + 21√2/4 | 14.92462120 | 12 | 14 | 11 |
| 76 | 23/2 + 3√2 | 15.74264069 | 35 | 15 | 3 |
| 77 | 8 + 11√2/2 | 15.77817459 | 30 | 15 | 6 |
| 78 | 29/2 + √2 | 15.91421356 | 13 | 15 | 9 |
| 79 | 47/4 + 3√2 | 15.99264069 | 13 | 15 | 12 |
| 86 | 29/2 + 3√2/2 | 16.62132034 | 20 | 16 | 2 |
| 87 | 14 + 2√2 | 16.82842712 | 26 | 16 | 5 |
| 88 | 14 + 2√2 | 16.82842712 | 22 | 16 | 8 |
| 89 | 31/2 + √2 | 16.91421356 | 14 | 16 | 11 |
| 97 | 31/2 + 3√2/2 | 17.62132034 | 20 | 17 | 2 |
| 98 | 27/2 + 3√2 | 17.74264069 | 38 | 17 | 5 |
| 99 | 15 + 2√2 | 17.82842712 | 29 | 17 | 8 |
| 100 | 33/2 + √2 | 17.91421356 | 15 | 17 | 11 |

<p>
<img src="to-100/L051.svg" width="380" alt="51 L-trominoes in a square of side 23/2 + √2">
<img src="to-100/L100.svg" width="380" alt="100 L-trominoes in a square of side 33/2 + √2">
</p>

51 pieces on the left and 100 pieces on the right.

## A construction for every size

The 51-piece packing follows a pattern that works for every size. Two staircases of upright Ls fill opposite corners,
and rows of Ls tilted by 45° fill the diagonal strip between them.

- For every integer k ≥ 9, two tilted rows pack more than k²/3 Ls into a square of side k − 1/2 + √2 ≈ k + 0.914.
- For k = 13, 14, 16, 17 and every k ≥ 19, three tilted rows give the side k − 3/2 + 3√2/2 ≈ k + 0.621.
- For k ≥ 1000, a wider strip gives a side of k + 1/2 plus a term that tends to zero as k grows.

In each case the square has side below k + 1 and holds more than k² cells, which upright pieces cannot do.
[`to-100/L-trominoes-100.pdf`](to-100/L-trominoes-100.pdf) gives the proofs, and `to-100/family.py` generates the
packings. Generated packings passed the exact checker for every k from 9 to 40, and a second overlap check for larger
sizes up to k = 1200 with 480,024 Ls. The proofs for all k are written arguments in the PDF.

## Check

`python3 controls.py` runs both checkers and eight tests on deliberately broken copies, which must be rejected.
It needs Python 3 and no packages. Its output is stored in [checks.txt](checks.txt).

- `verify_exact.py` checks the exact files `L28-exact.json` and `L43-exact.json`. A pair [a, b] there stands for
  (a + b√2)/4. Each placement gives the inside corner of the L and its counterclockwise angle in degrees. At 0° the
  upper-right cell is missing. The checker tests that every cell lies in the square and that every two cells of different
  pieces are separated along x, y, x + y or x − y. All arithmetic is exact, with no tolerance.
- `verify_arena.py` checks the Arena answer `p91-n28-v1.json` with exact fractions, in the Arena's format: the cell side
  inside the unit square, and for each piece the centre of its 2 × 2 box, a quarter turn and a rotation given by tan(θ/2).

The folder `to-100/` has its own checks, run from inside that folder. They cover 28, 29, 35, 43 and the 20 packings
from 51 to 100 pieces.

- `python3 verify.py` checks the 24 files in `to-100/data/` exactly and compares each side with Friedman's value or with
  the limit for upright pieces.
- `python3 family.py --test` checks the general construction for k from 9 to 23.
- `python3 second_check.py` repeats the check of the 24 files with separately written code.

See [`to-100/README.md`](to-100/README.md) for the coordinate format and the generator.

## Files

- `L28-exact.json`, `L43-exact.json`: the exact constructions.
- `p91-n28-v1.json`: the answer as submitted to MinMax Arena.
- `L28.svg`, `L43.svg`, and the copies with piece numbers: drawings of the exact constructions.
- `L-trominoes-28-43.pdf`: assembly, exact positions and comparison.
- `verify_exact.py`, `verify_arena.py`, `controls.py`, `checks.txt`: the checks and their output.
- `to-100/data/`: exact coordinates for 28, 29, 35, 43 and 20 counts from 51 to 100. The files for 28 and 43 hold the same
  placements as `L28-exact.json` and `L43-exact.json`.
- `to-100/L-trominoes-100.html`: a page to look through these packings. Download it and open it in a browser.
- `to-100/L-trominoes-100.pdf`: the 51-piece construction, the proofs for every size and the table of the 20 packings.
- `to-100/verify.py`, `to-100/family.py`, `to-100/second_check.py` and their outputs: the checks and the generator.
- `to-100/L029.svg`, `L035.svg`, `L051.svg`, `L100.svg`: drawings.
- `search/`: the search code (see below).

## Search

The search starts from two unit grids in opposite corners and places single Ls and small tiled rectangles between them.
It sweeps along x − y and tests with a recursive tiling check whether the remaining corners can hold their Ls.
`search/compact.py` then fixes the angles and shrinks the square with a linear program. The search is a heuristic.
Only the exact checkers certify the files.

    g++ -O3 -std=c++17 search/search.cpp -o search_l
    ./search_l 9.78 28 40 5 seeds28.txt 3000000
    ./search_l 11.915 43 32 5 seeds43.txt 3000000
    python3 search/compact.py seeds28.txt
    python3 search/compact.py seeds43.txt

The inputs are the trial side, the number of pieces, the subdivisions per √2 along the sweep, the angle step in degrees,
the output file and the node limit. `compact.py` needs NumPy and SciPy.

## Sources and credit

- [Erich Friedman's Packing Center, L's in squares](https://erich-friedman.github.io/packing/linsqu/), checked on
  20 December 2026. The archived page source credits Joshua Wolk for
  [28 pieces](https://github.com/erich-friedman/erich-friedman.github.io/blob/27ecdf54151cd1d169db99807db4c548def42c20/packing/linsqu/index.html#L8),
  Yanis Gomes for
  [29 pieces](https://github.com/erich-friedman/erich-friedman.github.io/blob/27ecdf54151cd1d169db99807db4c548def42c20/packing/linsqu/index.html#L9),
  and Maurizio Morandi for
  [35 pieces](https://github.com/erich-friedman/erich-friedman.github.io/blob/27ecdf54151cd1d169db99807db4c548def42c20/packing/linsqu/index.html#L13)
  and
  [43 pieces](https://github.com/erich-friedman/erich-friedman.github.io/blob/27ecdf54151cd1d169db99807db4c548def42c20/packing/linsqu/index.html#L18).
  The table there ends at 50 pieces.
- [MinMax Arena data for P91](https://minmaxarena.com/data/ells-in-square.json), CC BY 4.0.

The search, the constructions and the checkers were produced with GPT-6.3 Astra (OpenAI) under the direction of
Joost de Winter.
