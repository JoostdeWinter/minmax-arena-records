# Optimality proofs for packings of points and equal circles

Computer-assisted proofs that the current records on MinMax Arena cannot be improved for the cases below. "Points" means: the largest smallest distance between n points. "Circles" means: the largest common radius of n circles.

## Method

1. **One point per tile.** For circles we look at the centres, so every case is about points. Cut the region into tiles whose diagonal is shorter than the required distance d. A tile then holds at most one point, and it is enough to go through all sets of n tiles.
2. **Trimming and splitting.** Each point starts in a box, its tile. The part of a box that is too close to every position in another box, or outside the region, is removed. If a box becomes empty, that set of positions is impossible. If nothing more can be removed, one box is split in two and both halves are treated in the same way. This step uses integers only, in units of 2^-40, and rounds so that no valid position is ever removed.
3. **Near the record layout.** The contacts of the record layout are the pairs at distance exactly d and the points on the boundary. For every locked point and each of the directions +x, -x, +y and -y, the program finds nonnegative weights with which the contact conditions add up to a bound on the movement in that direction. Let h be the largest movement of a locked point. The bounds give h <= K h^2, apart from rounding, with a constant K that is computed with exact fractions. So if h < 1/K, then h = 0. Within that distance the record layout cannot be changed or improved, and a box that lies completely inside this neighbourhood is finished. Loose points can move freely and play no role here. In the L and the plus, a point at an inner corner can respect the corner in two ways, and each way is treated separately.
4. **End of the search.** Every set of tiles ends in empty boxes or inside a neighbourhood of a listed layout. No layout has a larger value.

The decimals are cut off at 42 digits. The search excludes every layout with a value above the listed one by more than 10^-28, and the maximum itself is the solution of the contact equations of the listed layout.

## Cases

"Optimal layouts" counts the different optimal layouts, apart from symmetry and loose points. "Locked" is the number of points that cannot move. If there are several optimal layouts, it gives one number for each of them. In the column "short program", "> 60 s" means that the program did not finish within 60 seconds, and "none" means that there is no short program for this shape.

### P08. Equal circles in an L

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 13 | 0.226950611631385 | 1 | 12 | > 60 s | 4691 |
| 14 | 0.220121448689572 | 1 | 14 | 5615 boxes, 9 s | 1331 |
| 15 | 0.212480025016901 | 1 | 14 | > 60 s | 6438 |
| 16 | 0.207560473895530 | 1 | 15 | 7705 boxes, 19 s | 7131 |
| 17 | 0.199914964442571 | 1 | 15 | > 60 s | 797584 |

### P09. Equal circles in a half disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 11 | 0.180813296439582 | 1 | 11 | > 60 s | 88402 |
| 12 | 0.174492346043946 | 1 | 10 | > 60 s | 176521 |
| 13 | 0.166736205797815 | 1 | 12 | > 60 s | 336204 |

### P10. Equal circles in a plus

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 11 | 0.298412502451810 | 1 | 11 | 21009 boxes, 19 s | 19674 |
| 12 | 0.295146444887219 | 1 | 12 | 157 boxes, 3 s | 36 |
| 14 | 0.274003143025572 | 2 | 14, 10 | > 60 s | 7848 |
| 15 | 0.270535040995670 | 1 | 15 | > 60 s | 1954 |
| 16 | 0.268046126346562 | 1 | 16 | 61 boxes, 42 s | 50 |
| 17 | 0.263932022500210 | 1 | 17 | 12 boxes, 19 s | 8 |
| 18 | 0.254333095030249 | 1 | 8 | > 60 s | 23884 |

### P11. Equal circles in a 3-4-5 triangle

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 0.107342235797719 | 1 | 7 | 3035 boxes, 1 s | 55 |
| 8 | 0.101157877848145 | 1 | 5 | > 60 s | 71 |
| 9 | 0.096153846153846 | 1 | 9 | 1339 boxes, < 1 s | 379 |
| 10 | 0.090978851299894 | 1 | 9 | > 60 s | 204 |
| 11 | 0.086412150822044 | 1 | 10 | > 60 s | 6459 |
| 12 | 0.083605041891348 | 1 | 12 | > 60 s | 13086 |

### P16. Points in an isosceles right triangle

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 0.535898384862245 | 1 | 4 | 5 boxes, < 1 s | 5 |
| 7 | 0.419542091095305 | 1 | 5 | 388 boxes, < 1 s | 180 |
| 10 | 0.333333333333333 | 1 | 10 | 62 boxes, < 1 s | 62 |
| 11 | 0.300981634791721 | 1 | 10 | > 60 s | 28082 |
| 12 | 0.285363629059558 | 1 | 12 | > 60 s | 24486 |
| 14 | 0.258819045102520 | 1 | 14 | > 60 s | 269059 |
| 15 | 0.250000000000000 | 1 | 15 | > 60 s | 316897 |

### P17. Points in a 2 by 1 rectangle

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 9 | 0.647111423041700 | 1 | 9 | 188 boxes, < 1 s | 134 |
| 10 | 0.612973491859001 | 1 | 10 | 10606 boxes, 3 s | 1844 |
| 12 | 0.573223304703363 | 1 | 12 | 15 boxes, < 1 s | 19 |
| 13 | 0.523974202495645 | 2 | 13, 13 | 6763 boxes, 4 s | 6255 |
| 14 | 0.511966128287415 | 2 | 14, 14 | 3099 boxes, 3 s | 10198 |
| 16 | 0.460024937589419 | 1 | 16 | > 60 s | 124259 |
| 17 | 0.439079946762207 | 1 | 17 | > 60 s | 1524548 |

### P19. Points in an L

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 9 | 0.816262998835490 | 1 | 8 | 611 boxes, 1 s | 557 |
| 10 | 0.768028216776735 | 1 | 9 | > 60 s | 18579 |
| 11 | 0.720129479797670 | 1 | 10 | 884 boxes, 1 s | 838 |
| 12 | 0.692812237369547 | 1 | 12 | 197 boxes, 2 s | 91 |
| 13 | 0.647111423041700 | 1 | 13 | 7909 boxes, 6 s | 8593 |
| 14 | 0.613147810461235 | 1 | 13 | > 60 s | 103246 |
| 15 | 0.600925212577331 | 1 | 15 | > 60 s | 17609 |
| 16 | 0.581168053851295 | 1 | 13 | > 60 s | 481506 |
| 17 | 0.553901912450054 | 1 | 17 | > 60 s | 367675 |
| 19 | 0.518625151919279 | 1 | 19 | > 60 s | 693454 |
| 20 | 0.508811566756968 | 1 | 20 | > 60 s | 276210 |

### P20. Points in a half disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 0.685866352405511 | 1 | 7 | 1845 boxes, < 1 s | 697 |
| 8 | 0.618033988749894 | 3 | 7, 6, 8 | 22526 boxes, 7 s | 37855 |
| 9 | 0.600104486995945 | 1 | 9 | 456 boxes, < 1 s | 370 |
| 10 | 0.534514661005050 | 1 | 9 | > 60 s | 22834 |
| 11 | 0.517638090205041 | 5 | 11, 11, 11, 11, 11 | 14592 boxes, 7 s | 506734 |
| 12 | 0.500895805897058 | 1 | 11 | > 60 s | 12951 |
| 13 | 0.454334210104351 | 3 | 12, 13, 13 | > 60 s | 451535 |
| 14 | 0.439373659090306 | 1 | 13 | > 60 s | 756552 |

### P21. Points in a plus

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 1.215288802212179 | 1 | 7 | 1004 boxes, < 1 s | 884 |
| 8 | 1.166451577184967 | 2 | 8, 8 | 5544 boxes, 3 s | 364 |
| 10 | 1.035276180410083 | 2 | 8, 4 | 2078 boxes, 3 s | 2191 |
| 11 | 1.025801966157609 | 1 | 7 | > 60 s | 326 |
| 13 | 0.875914661125378 | 1 | 10 | > 60 s | 108066 |
| 14 | 0.826992231981901 | 1 | 13 | > 60 s | 1390897 |
| 15 | 0.814098238143738 | 1 | 15 | > 60 s | 125292 |

### P27. Points in an annulus

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 1.175570504584946 | 1 | 5 | none | 15 |
| 7 | 0.867767478235116 | 1 | 7 | none | 197 |
| 10 | 0.653216250483805 | 1 | 10 | none | 620194 |
| 11 | 0.619233127866668 | 2 | 11, 11 | none | 2825186 |
| 13 | 0.579677800537223 | 1 | 13 | none | 2934736 |

### P30. Equal circles in a quarter disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 11 | 0.127840596125867 | 1 | 10 | > 60 s | 17232 |
| 12 | 0.125441937332820 | 1 | 8 | 4064 boxes, 3 s | 5134 |
| 13 | 0.118280294043166 | 1 | 12 | > 60 s | 254066 |
| 14 | 0.115456141678356 | 1 | 6 | > 60 s | 368745 |

### P31. Points in a quarter disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 6 | 0.531189698647624 | 1 | 6 | 216 boxes, < 1 s | 172 |
| 8 | 0.454334210104351 | 1 | 7 | 9 boxes, < 1 s | 9 |
| 9 | 0.403158257497135 | 1 | 8 | 7425 boxes, 3 s | 5058 |
| 10 | 0.382343619056724 | 1 | 10 | 60306 boxes, 33 s | 3796 |
| 11 | 0.358221874080752 | 1 | 10 | > 60 s | 15779 |
| 12 | 0.347296355333860 | 1 | 12 | 3445 boxes, 5 s | 2751 |
| 13 | 0.323861459850925 | 1 | 12 | > 60 s | 75144 |
| 14 | 0.312868930080461 | 1 | 6 | > 60 s | 83185 |
| 15 | 0.293781114964562 | 1 | 14 | > 60 s | 2232271 |

### P82, m = 5. Equal circles in a regular pentagon

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 0.277511095116738 | 1 | 6 | > 60 s | 1982 |
| 8 | 0.257541824499761 | 1 | 7 | 39121 boxes, 30 s | 10273 |
| 9 | 0.243640224398758 | 1 | 8 | > 60 s | 64664 |
| 10 | 0.230721507966320 | 1 | 8 | > 60 s | 587292 |
| 11 | 0.224333593339507 | 1 | 10 | > 60 s | 400884 |
| 12 | 0.217384640521345 | 1 | 12 | > 60 s | 877765 |
| 14 | 0.202386816022747 | 1 | 12 | > 60 s | 4188382 |

### P82, m = 6. Equal circles in a regular hexagon

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 0.333404971007943 | 1 | 5 | 388 boxes, < 1 s | 262 |
| 8 | 0.269585370786375 | 1 | 7 | > 60 s | 12206 |
| 9 | 0.249261972966384 | 2 | 9, 8 | > 60 s | 1184617 |
| 10 | 0.242756322540443 | 1 | 10 | > 60 s | 439674 |
| 11 | 0.232050807568877 | 8 | 11, 11, 11, 11, 10, 11, 11, 11 | > 60 s | 633394 |
| 12 | 0.232050807568877 | 1 | 12 | 16511 boxes, 24 s | 15248 |
| 13 | 0.216506350946109 | 1 | 13 | > 60 s | 4017539 |
| 14 | 0.214290684432900 | 1 | 14 | > 60 s | 1212154 |

### P82, m = 8. Equal circles in a regular octagon

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 0.348203325454031 | 1 | 5 | 708 boxes, < 1 s | 455 |
| 6 | 0.317727658062272 | 1 | 6 | 38373 boxes, 19 s | 36500 |
| 7 | 0.310945216831247 | 1 | 7 | > 60 s | 1630 |
| 8 | 0.285852433676719 | 1 | 7 | > 60 s | 35177 |

### Also confirmed

Player 59.27% was first to submit proofs to MinMax Arena for the cases below (25 and 26 December 2026). The programs here confirm the same values.

- P08, n = 7 and 11
- P09, n = 7 and 10
- P12, n = 9 and 12–17
- P16, n = 8 and 9
- P30, n = 8–10

## Written proofs

The folder `written-proofs/` holds 24 further cases.

The search works on convex polygons. The region is divided into a few cells that each hold at most one point. Every point then has a polygon of possible positions. A step cuts off a part of a polygon that is impossible: it is too close to every position of another point, it lies outside the region, or a weighted sum of the distance conditions excludes it. If no step helps, a polygon is split in two. Every branch ends in an empty polygon or inside a neighbourhood of a listed layout in which that layout is the only one.

The search program (C++) writes down every step. A separate Python program of about 200 lines checks each step in whole numbers, including the division into cells, and trusts nothing from the search. The exact certificates from the earlier proofs are included for every layout: all contacts hold exactly at one value.

The layouts are the record layouts on MinMax Arena, where their finders are named. Only the proofs of optimality are new here.

### P12. Equal circles in a 2 by 1 rectangle

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 19 | 0.157764803325351 | 1 | 19 | 190,167 |
| 20 | 0.153116972779124 | 1 | 19 | 1,274,655 |

### P16. Points in an isosceles right triangle

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 16 | 0.235911123893133 | 1 | 16 | 88,678 |
| 18 | 0.219093900704678 | 1 | 17 | 384,221 |
| 20 | 0.206645901063645 | 1 | 18 | 865,877 |

### P17. Points in a 2 by 1 rectangle

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 19 | 0.408307346958629 | 1 | 18 | 1,372,537 |

### P20. Points in a half disc

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 16 | 0.403158257497135 | 1 | 14 | 148,651 |
| 17 | 0.388370924543427 | 1 | 16 | 307,043 |

### P27. Points in an annulus

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 14 | 0.560286695031337 | 3 | 14 | 66,124 |
| 17 | 0.518236901845693 | 1 | 15 | 122,643 |
| 19 | 0.485163607492511 | 1 | 19 | 170,582 |

If no point lies on the outer rim, the layout can be enlarged from the centre, which increases the distances. So one rim point is fixed at angle 0.

The three optimal layouts for n = 14 are closed chains of 14 touching points that run once around the ring. Each has 6 contacts between two points on the rim and 8 between a rim point and a hole point, so all three have the same value.

### P30. Equal circles in a quarter disc

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 15 | 0.110212024387959 | 1 | 13 | 78,558 |
| 16 | 0.107771974554386 | 1 | 16 | 84,488 |

### P31. Points in a quarter disc

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 16 | 0.282373811246822 | 1 | 15 | 195,935 |
| 18 | 0.265079731193708 | 1 | 16 | 826,861 |

### P82, m = 5. Equal circles in a regular pentagon

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 13 | 0.207999994722317 | 1 | 12 | 7,912 |
| 18 | 0.178473321196456 | 1 | 17 | 361,763 |
| 19 | 0.173441904329831 | 1 | 18 | 3,663,736 |
| 20 | 0.169279411748993 | 1 | 20 | 2,207,539 |

### P82, m = 6. Equal circles in a regular hexagon

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 20 | 0.176152871147279 | 1 | 19 | 3,675,949 |

### P82, m = 8. Equal circles in a regular octagon

| n | value | optimal layouts | locked points | steps checked |
|---|---|---|---|---|
| 11 | 0.239556874251460 | 1 | 11 | 46,397 |
| 12 | 0.234100964946960 | 1 | 11 | 14,044 |
| 13 | 0.223537235211240 | 1 | 11 | 34,048 |
| 16 | 0.204286601357868 | 1 | 16 | 721,597 |

To repeat: `g++ -O3 -march=native -o search search.cpp -lpthread`, then `python3 check.py` for all cases or `python3 check.py p30-n16` for one. All 24 take 10 to 15 minutes on two cores. `cover.cpp` finds the cells in `tiles/`. The certificates: `python3 ../exact/shapes.py p12-n19` and `python3 ../exact/certify.py p30-n16`.

## Test

As a test, the list of known neighbourhoods was left out for all 114 cases. Without it a program must not report a proof, because the record layout itself remains. In 107 cases both programs stopped at a layout with the record value, apart from the size of the last box. In 6 cases one of them did, and the other reached the time limit of 25 seconds. In 1 case both reached that limit. No program reported a proof.

## Files

- `short-programs/`: one self-contained Python program for each case that it can prove within 60 seconds. It needs only the standard library: `python3 p31-n8.py`.
- `verify/`: a program for all cases. `g++ -O3 -o verify verify.cpp`, then `python3 verify.py ../certificates/p31-n8.json 600`. It needs numpy and scipy, which only suggest weights. All decisions are made in integers or exact fractions.
- `search/`: a second program for all cases, in C++, with its input files. `g++ -O3 -o search search.cpp`, then `OBW=.1 PF=64 MD=2 FR=.002 ./search p31-n8.txt 0 1 0.2 600`.
- `certificates/`: the record layouts in 80 decimals.
- `results.csv`: for every case the settings, the number of boxes and the running time of both programs. The settings PF, OBW and MD only change where boxes are split and how often bounds are tightened. They affect the running time only.

The programs in `verify/` and `search/` were written separately. Both were run on every case in the tables, in the versions given here, and both confirm every case.

The work was done by Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.
