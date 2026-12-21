# No four on a circle: improved lower bounds for seven grid sizes from 20 to 30

Let f(n) be the largest number of points of the n × n integer grid with at most three points on any circle or straight line.
The seven point sets in this folder raise the published lower bounds for n = 20, 22, 25, 27, 28, 29 and 30.

| Grid | Published | Here | Sets of four points checked | Arena record | Grid |
|---|---:|---:|---:|---|---|
| 20 × 20 | 38 | **39** | 82,251 | [p104-n20-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n20-v1) | [p104-n20-v1.json](p104-n20-v1.json) |
| 22 × 22 | 42 | **43** | 123,410 | [p104-n22-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n22-v1) | [p104-n22-v1.json](p104-n22-v1.json) |
| 25 × 25 | 48 | **49** | 211,876 | [p104-n25-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n25-v1) | [p104-n25-v1.json](p104-n25-v1.json) |
| 27 × 27 | 51 | **53** | 292,825 | [p104-n27-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n27-v1) | [p104-n27-v1.json](p104-n27-v1.json) |
| 28 × 28 | 52 | **54** | 316,251 | [p104-n28-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n28-v1) | [p104-n28-v1.json](p104-n28-v1.json) |
| 29 × 29 | 54 | **56** | 367,290 | [p104-n29-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n29-v1) | [p104-n29-v1.json](p104-n29-v1.json) |
| 30 × 30 | 56 | **57** | 395,010 | [p104-n30-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n30-v1) | [p104-n30-v1.json](p104-n30-v1.json) |

The published values for n = 20, 22, 28 and 29 are the row for circles and lines in Appendix B of A. Ghosal, R. Goenka,
A. Grebennikov, P. Keevash, M. Kwan and H. T. Pham, [No-(k+1)-in-line problem for k ≥ 3](https://arxiv.org/abs/2607.05255)
(July 2026), where they were found with AlphaEvolve. The values for n = 25, 27 and 30 come from the
[records page of the Institute for Recursive Self Improvement](https://irsi.ai/records.html#circle), which improves the paper
for n = 19, 23–27 and 30. MinMax Arena uses both sources as its reference and marks the seven records as ahead of the best
known value.

These are lower bounds. The paper recalls Thiele's upper bound f(n) ≤ ⌊(5n − 3)/2⌋, which is 48 for n = 20, so the exact
values are open.

## Grids of size 31 and 39

No lower bound has been published for these two sizes. The two grids below are my MinMax Arena records, set on 21 December 2026.

| Grid | Here | Sets of four points checked | Arena record | Grid |
|---|---:|---:|---|---|
| 31 × 31 | **60** | 487,635 | [p104-n31-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n31-v1) | [p104-n31-v1.json](p104-n31-v1.json) |
| 39 × 39 | **74** | 1,150,626 | [p104-n39-v1](https://minmaxarena.com/en/problems/no-four-on-a-circle/p104-n39-v1) | [p104-n39-v1.json](p104-n39-v1.json) |

## Pictures

<p>
<img src="p104-n20-v1.png" width="380" alt="39 points on the 20 × 20 grid">
<img src="p104-n22-v1.png" width="380" alt="43 points on the 22 × 22 grid">
</p>
<p>
<img src="p104-n25-v1.png" width="380" alt="49 points on the 25 × 25 grid">
<img src="p104-n27-v1.png" width="380" alt="53 points on the 27 × 27 grid">
</p>
<p>
<img src="p104-n28-v1.png" width="380" alt="54 points on the 28 × 28 grid">
<img src="p104-n29-v1.png" width="380" alt="56 points on the 29 × 29 grid">
</p>
<p>
<img src="p104-n30-v1.png" width="380" alt="57 points on the 30 × 30 grid">
</p>
<p>
<img src="p104-n31-v1.png" width="380" alt="60 points on the 31 × 31 grid">
<img src="p104-n39-v1.png" width="380" alt="74 points on the 39 × 39 grid">
</p>

In each set, a half-turn maps the blue points onto the orange points. For n = 20, 22 and 30 one further point has no partner.
For n = 25 and n = 27 the further point is the centre of the half-turn. The x-axis runs to the right and the y-axis runs
downward, starting from (0, 0) at the top left.

A second set of 39 points for n = 20 is in [p104-n20-second-layout.json](p104-n20-second-layout.json)
([picture](p104-n20-second-layout.png)).

## Consequences for small grids

- f(n) ≥ 2n − 1 for every n from 1 to 23, and for n = 27.
- f(n) ≥ 2n − 2 for every n from 1 to 29.
- f(n) ≥ 2n − 3 for every n from 1 to 30.

For n up to 23, n = 20 and 22 come from this folder, n = 19 and 23 from the IRSI page, and the other sizes from Appendix B
of the paper. The values for n = 24 and 26 come from the IRSI page. All other sizes up to 30 come from this folder.
The [MinMax Arena data export](https://minmaxarena.com/data/no-four-on-a-circle.json) holds a grid for every n from 11 to 50.

## Check

`python3 verify.py` tests every set of four points in each grid. It needs Python 3.8 or later and no packages.
Each point (x, y) is lifted to (x, y, x² + y²). Four points lie on one circle or one line exactly when their lifted points
lie in one plane, and an integer determinant decides that. The smallest absolute determinant is 4 for n = 25 and 2 for the
other grids. The output is stored in [verification.txt](verification.txt).

## Files

- `p104-n20-v1.json` to `p104-n39-v1.json`: the nine grids as submitted to MinMax Arena. Each file has n rows of n digits,
  and a 1 marks a selected point.
- `p104-n20-second-layout.json`: the second set of 39 points for n = 20.
- `p104-*.png`: a picture of each grid.
- [P104-Constructions-v5.pdf](P104-Constructions-v5.pdf): the coordinates for n = 27, 29 and 30, with a checking function
  in Python.
- `index.csv`: the table above in machine-readable form, with the time each record was set.
- `verify.py` and `verification.txt`: the checker and its output.

## Method and credit

The search moved pairs of points related by a half-turn, and sometimes left one point unpaired or at the centre. It kept
running counts of conflicts, used a short tabu list and restarted from different grids. The grids for n = 25, 27, 29 and 30
were found from scratch, without a published grid as a start. The search and the checker were produced with GPT-6.3 Astra
(OpenAI) under the direction of Joost de Winter. The records for n = 20 to 30 were set on MinMax Arena on 20 December 2026,
and those for n = 31 and 39 on 21 December 2026.
