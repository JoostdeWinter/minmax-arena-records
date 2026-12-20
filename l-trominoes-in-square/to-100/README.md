# L-trominoes in a square: exact packings up to 100 pieces

This folder holds exact coordinates for 24 packings, two checkers, a generator for packings of every size, and a
four-page PDF with the constructions and proofs. The [README of the parent folder](../README.md) lists the results.

Download `L-trominoes-100.html` and open it in a browser to look through the 24 packings. Each diagram can be saved
as SVG. `L029.svg`, `L035.svg`, `L051.svg` and `L100.svg` are four of these diagrams.

## Check the data

Run the following from this folder with Python 3.9 or newer.

    python3 verify.py
    python3 family.py --test
    python3 second_check.py

`verify.py` checks all 24 sets of coordinates: every piece count, all walls, and every pair of unit cells from different
pieces. It compares the sides for 28, 29, 35 and 43 with the values on
[Erich Friedman's page](https://erich-friedman.github.io/packing/linsqu/), and the sides for 51 to 100 with the limit
for upright pieces. For 28, the lower end 9.79450 of the published decimal is used. `checks.txt` holds the output,
including five tests on deliberately damaged copies of the 51-piece data.

`family.py --test` checks the staircases, the counting formulas, and all coordinates generated for k from 9 to 23.
`family-checks.txt` holds the output.

`second_check.py` is a second check, written separately from `verify.py`. It uses fractions and takes the separating
directions from the edges of the cells themselves. `second-check.txt` holds the output. Given file names, it checks
generated packings of any size with NumPy and SciPy. The three commands need no packages otherwise.

## Coordinates

In each `data/Lnnn.json` file, a pair [a, b] stands for (a + b√2)/d, where d is the file's denominator. The side field
gives the side of the square in units of one cell. Each placement gives the x and y coordinates of the inside corner of
the L and then its angle in degrees, counterclockwise. The origin is at the lower left. At angle zero, the L is the
2 × 2 block centred at that corner without its upper-right cell. Pieces are numbered in file order, starting at 1.

`verify.py` builds the four corners of every cell, projects them onto x, y, x + y and x − y, and looks for a direction
in which two cells are apart. These four directions contain every edge normal, because all angles are multiples of 45°.
Two cells may touch. All comparisons are exact, with integer coefficients of 1 and √2.

## Generate a packing

The parameter k is the integer part of the side, which differs from the number of pieces. For example, the following
generates 121 Ls and checks them.

    python3 family.py 19 > example.json
    python3 verify.py example.json

| Mode | Allowed k | Side |
|---|---|---|
| two | at least 9 | k − 1/2 + √2 |
| three | 13, 14, 16, 17 and every integer from 19 onward | k − 3/2 + 3√2/2 |
| auto | at least 9 | three where it is allowed, otherwise two |
| pell | at least 1000 | k + 1/2 + (w√2 − p)/2 for the numbers w and p on page 3 of the PDF |

The generator follows the constructions in the PDF. Its tilings can differ from those in the saved files, and searches
for single counts can give other sides. For large k, `--count` prints the number of pieces without the coordinates.

    python3 family.py 1000 --mode pell --count
    python3 family.py 1000 --mode pell > pell1000.json
    python3 second_check.py pell1000.json

The first command reports 333344 Ls in a square of side (1994 + 5√2)/2. The last one checks these 333344 pieces for
overlap in a few seconds. `verify.py` compares every pair of cells, so it suits packings of up to a few thousand pieces.

## The PDF

`L-trominoes-100.pdf` gives the 51-piece construction, the comparison with Friedman's table, the proofs for the three
families and the table of the 20 packings beyond 50 pieces. Its first table also lists a 17-piece packing with the same
side as Maurizio Morandi's value on Friedman's page. That packing is left out of this folder. The PDF's totals of 25
configurations and 574,587 pairs therefore count one packing more than the 24 files and 573,363 pairs here.

These packings are upper bounds. Optimality is open.
