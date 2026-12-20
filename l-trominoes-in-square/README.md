# L-trominoes in a square: 28 and 43 pieces

An L-tromino consists of three unit squares in an L shape. The task is to pack n of them into the smallest possible square.
Each piece may be rotated freely, and pieces may touch. The two packings in this folder are smaller than the best values
on Erich Friedman's Packing Center.

| Count | Side here | Best value before | Gain |
|---:|---|---|---:|
| 28 | 8 + 5√2/4 ≈ 9.767766953 | 9.79450+ (Joshua Wolk, September 2026), on Friedman's page | 0.27% |
| 43 | 21/2 + √2 ≈ 11.914213562 | (35 + 9√2)/4 ≈ 11.931980515 (Maurizio Morandi, October 2026), on Friedman's page | 0.149% |

For 28 pieces the packing is also the record on [MinMax Arena, P91, n = 28](https://minmaxarena.com/en/problems/ells-in-square/p91-n28-v1),
set on 20 December 2026 at 10:14 UTC with the value 9.767767041. The Arena takes nine decimals, so its value lies slightly
above the exact side. It replaced my earlier Arena record of 9.792633543. The Arena covers 1 to 40 pieces, so the packing
of 43 pieces is recorded here only.

These are upper bounds. Optimality is open.

<p>
<img src="L28-numbered.svg" width="380" alt="28 L-trominoes in a square of side 8 + 5√2/4">
<img src="L43-numbered.svg" width="380" alt="43 L-trominoes in a square of side 21/2 + √2">
</p>

## The two constructions

For 28 pieces, two staircases of Ls on the unit grid fill opposite corners (pieces 1–14 and 15–22). The six other Ls fit
between them. Three of these are tilted by 45°, each in a separate gap.

For 43 pieces, two staircases fill opposite corners (pieces 1–18 and 19–33). Eight Ls pair up into four 2 × 3 rectangles,
which together form one 2 × 12 rectangle tilted by 45°. This rectangle lies in the strip between the lines x + y = 11 and
x + y = 2s − 10. The strip has width 2 exactly when s = 21/2 + √2.

The [PDF](L-trominoes-28-43.pdf) gives the numbered assembly and the exact positions.

## Check

`python3 controls.py` runs both checkers and eight tests on deliberately broken copies, which must be rejected.
It needs Python 3 and no packages. Its output is stored in [checks.txt](checks.txt).

- `verify_exact.py` checks the exact files `L28-exact.json` and `L43-exact.json`. A pair [a, b] there stands for
  (a + b√2)/4. Each placement gives the inside corner of the L and its counterclockwise angle in degrees. At 0° the
  upper-right cell is missing. The checker tests that every cell lies in the square and that every two cells of different
  pieces are separated along x, y, x + y or x − y. All arithmetic is exact, with no tolerance.
- `verify_arena.py` checks the Arena answer `p91-n28-v1.json` with exact fractions, in the Arena's format: the cell side
  inside the unit square, and for each piece the centre of its 2 × 2 box, a quarter turn and a rotation given by tan(θ/2).

## Files

- `L28-exact.json`, `L43-exact.json`: the exact constructions.
- `p91-n28-v1.json`: the answer as submitted to MinMax Arena.
- `L28.svg`, `L43.svg`, and the copies with piece numbers: drawings of the exact constructions.
- `L-trominoes-28-43.pdf`: assembly, exact positions and comparison.
- `verify_exact.py`, `verify_arena.py`, `controls.py`, `checks.txt`: the checks and their output.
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
  [28 pieces](https://github.com/erich-friedman/erich-friedman.github.io/blob/27ecdf54151cd1d169db99807db4c548def42c20/packing/linsqu/index.html#L8)
  and Maurizio Morandi for
  [43 pieces](https://github.com/erich-friedman/erich-friedman.github.io/blob/27ecdf54151cd1d169db99807db4c548def42c20/packing/linsqu/index.html#L18).
- [MinMax Arena data for P91](https://minmaxarena.com/data/ells-in-square.json), CC BY 4.0.

The search, the constructions and the checkers were produced with GPT-6.3 Astra (OpenAI) under the direction of
Joost de Winter.
