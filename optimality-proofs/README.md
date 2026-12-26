# Optimality proofs for packings of points and equal circles

Computer-assisted proofs that the current records on MinMax Arena cannot be improved for the cases below. "Points" means: the largest smallest distance between n points. "Circles" means: the largest common radius of n circles.

## Method

1. **One point per tile.** For circles we look at the centres, so every case is about points. Cut the region into tiles whose diagonal is shorter than the required distance d. A tile then holds at most one point, and it is enough to go through all sets of n tiles.
2. **Trimming and splitting.** Each point starts in a box, its tile. The part of a box that is too close to every position in another box, or outside the region, is removed. If a box becomes empty, that set of positions is impossible. If nothing more can be removed, one box is split in two and both halves are treated in the same way. This step uses integers only, in units of 2^-40, and rounds so that no valid position is ever removed.
3. **Near the record layout.** The contacts of the record layout are the pairs at distance exactly d and the points on the boundary. For every locked point and each of the directions +x, -x, +y and -y, the program finds nonnegative weights with which the contact conditions add up to a bound on the movement in that direction. Let h be the largest movement of a locked point. The bounds give h <= K h^2, apart from rounding, with a constant K that is computed with exact fractions. So if h < 1/K, then h = 0. Within that distance the record layout cannot be changed or improved, and a box that lies completely inside this neighbourhood is finished. Loose points can move freely and play no role here. In the L and the plus, a point at an inner corner can respect the corner in two ways, and each way is treated separately.
4. **End of the search.** Every set of tiles ends in empty boxes or inside a neighbourhood of a listed layout. No layout has a larger value.

The decimals are cut off at 42 digits. The search excludes every layout with a value above the listed one by more than 10^-28, and the maximum itself is the solution of the contact equations of the listed layout.

## Cases

"Optimal layouts" counts the different optimal layouts, apart from symmetry and loose points. "Locked" is the number of points that cannot move.

### P08. Equal circles in an L

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 13 | 0.226950611631385 | 1 | 12 | too slow | 4711 |
| 14 | 0.220121448689572 | 1 | 14 | 5615 boxes, 9 s | 3701 |
| 15 | 0.212480025016901 | 1 | 14 | too slow | 441439 |
| 16 | 0.207560473895530 | 1 | 15 | 7705 boxes, 19 s | 48584 |
| 17 | 0.199914964442571 | 1 | 15 | too slow | 797610 |

### P09. Equal circles in a half disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 11 | 0.180813296439582 | 1 | 11 | too slow | 335710 |
| 12 | 0.174492346043946 | 1 | 10 | too slow | 176523 |
| 13 | 0.166736205797815 | 1 | 12 | too slow | 385618 |

### P10. Equal circles in a plus

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 11 | 0.298412502451810 | 1 | 11 | 21009 boxes, 19 s | 2523 |
| 12 | 0.295146444887219 | 1 | 12 | 157 boxes, 3 s | 2 |
| 14 | 0.274003143025572 | 2 | 14 | too slow | 21262 |
| 15 | 0.270535040995670 | 1 | 15 | too slow | 6157 |
| 16 | 0.268046126346562 | 1 | 16 | 61 boxes, 42 s | 14 |
| 17 | 0.263932022500210 | 1 | 17 | 12 boxes, 19 s | 8 |
| 18 | 0.254333095030249 | 1 | 8 | too slow | 23884 |

### P11. Equal circles in a 3-4-5 triangle

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 0.107342235797719 | 1 | 7 | 3035 boxes, 1 s | 82 |
| 8 | 0.101157877848145 | 1 | 5 | too slow | 127432 |
| 9 | 0.096153846153846 | 1 | 9 | 1339 boxes, < 1 s | 699 |
| 10 | 0.090978851299894 | 1 | 9 | too slow | 2771 |
| 11 | 0.086412150822044 | 1 | 10 | too slow | 38936 |
| 12 | 0.083605041891348 | 1 | 12 | too slow | 17147 |

### P16. Points in an isosceles right triangle

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 0.535898384862245 | 1 | 4 | 5 boxes, < 1 s | 5 |
| 7 | 0.419542091095305 | 1 | 5 | 388 boxes, < 1 s | 180 |
| 8 | 0.378937381963011 | 2 | 7 | 9296 boxes, 2 s | 22409 |
| 9 | 0.353553390593273 | 1 | 9 | 2381 boxes, < 1 s | 2003 |
| 10 | 0.333333333333333 | 1 | 10 | 62 boxes, < 1 s | 307 |
| 11 | 0.300981634791721 | 1 | 10 | too slow | 66032 |
| 12 | 0.285363629059558 | 1 | 12 | too slow | 51811 |
| 14 | 0.258819045102520 | 1 | 14 | too slow | 89424 |
| 15 | 0.250000000000000 | 1 | 15 | too slow | 74847 |

### P17. Points in a 2 by 1 rectangle

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 9 | 0.647111423041700 | 1 | 9 | 188 boxes, < 1 s | 85 |
| 10 | 0.612973491859001 | 1 | 10 | 10606 boxes, 3 s | 438 |
| 12 | 0.573223304703363 | 1 | 12 | 15 boxes, < 1 s | 56 |
| 13 | 0.523974202495645 | 2 | 13 | 6763 boxes, 4 s | 6046 |
| 14 | 0.511966128287415 | 2 | 14 | 3099 boxes, 3 s | 2912 |
| 16 | 0.460024937589419 | 1 | 16 | too slow | 85475 |
| 17 | 0.439079946762207 | 1 | 17 | too slow | 1524530 |

### P19. Points in an L

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 9 | 0.816262998835490 | 1 | 8 | 611 boxes, 1 s | 827 |
| 10 | 0.768028216776735 | 1 | 9 | too slow | 2535224 |
| 11 | 0.720129479797670 | 1 | 10 | 884 boxes, 1 s | 736 |
| 12 | 0.692812237369547 | 1 | 12 | 197 boxes, 2 s | 146 |
| 13 | 0.647111423041700 | 1 | 13 | 7909 boxes, 6 s | 781 |
| 14 | 0.613147810461235 | 1 | 13 | too slow | 376650 |
| 15 | 0.600925212577331 | 1 | 15 | too slow | 70662 |
| 16 | 0.581168053851295 | 1 | 13 | too slow | 286546 |
| 17 | 0.553901912450054 | 1 | 17 | too slow | 2229268 |
| 19 | 0.518625151919279 | 1 | 19 | too slow | 2856324 |
| 20 | 0.508811566756968 | 1 | 20 | too slow | 719315 |

### P20. Points in a half disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 0.685866352405511 | 1 | 7 | 1845 boxes, < 1 s | 564 |
| 8 | 0.618033988749894 | 3 | 7 | too slow | 1320174 |
| 9 | 0.600104486995945 | 1 | 9 | 456 boxes, < 1 s | 378 |
| 10 | 0.534514661005050 | 1 | 9 | too slow | 45472 |
| 11 | 0.517638090205041 | 5 | 11 | 14592 boxes, 7 s | 5995 |
| 12 | 0.500895805897058 | 1 | 11 | too slow | 18338 |
| 13 | 0.454334210104351 | 3 | 12 | too slow | 623294 |
| 14 | 0.439373659090306 | 1 | 13 | too slow | 756552 |

### P21. Points in a plus

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 1.215288802212179 | 1 | 7 | 1004 boxes, < 1 s | 588 |
| 8 | 1.166451577184967 | 2 | 8 | 5544 boxes, 3 s | 170 |
| 10 | 1.035276180410083 | 2 | 8 | 2078 boxes, 3 s | 3712 |
| 11 | 1.025801966157609 | 1 | 7 | too slow | 424 |
| 13 | 0.875914661125378 | 1 | 10 | too slow | 108066 |
| 14 | 0.826992231981901 | 1 | 13 | too slow | 1390897 |
| 15 | 0.814098238143738 | 1 | 15 | too slow | 428594 |

### P27. Points in an annulus

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 1.175570504584946 | 1 | 5 | too slow | 15 |
| 7 | 0.867767478235116 | 1 | 7 | too slow | 197 |
| 10 | 0.653216250483805 | 1 | 10 | too slow | 163424 |
| 11 | 0.619233127866668 | 2 | 11 | too slow | 185391 |
| 13 | 0.579677800537223 | 1 | 13 | too slow | 2934736 |

### P30. Equal circles in a quarter disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 11 | 0.127840596125867 | 1 | 10 | too slow | 143661 |
| 12 | 0.125441937332820 | 1 | 8 | 4064 boxes, 3 s | 44040 |
| 13 | 0.118280294043166 | 1 | 12 | too slow | 1236619 |
| 14 | 0.115456141678356 | 1 | 6 | too slow | 368739 |

### P31. Points in a quarter disc

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 6 | 0.531189698647624 | 1 | 6 | 216 boxes, < 1 s | 108 |
| 8 | 0.454334210104351 | 1 | 7 | 9 boxes, < 1 s | 1 |
| 9 | 0.403158257497135 | 1 | 8 | 7425 boxes, 3 s | 2839 |
| 10 | 0.382343619056724 | 1 | 10 | 60306 boxes, 33 s | 3552 |
| 11 | 0.358221874080752 | 1 | 10 | too slow | 16081 |
| 12 | 0.347296355333860 | 1 | 12 | 3445 boxes, 5 s | 6452 |
| 13 | 0.323861459850925 | 1 | 12 | too slow | 75144 |
| 14 | 0.312868930080461 | 1 | 6 | too slow | 83185 |
| 15 | 0.293781114964562 | 1 | 14 | too slow | 2232227 |

### P82, m = 5. Equal circles in a regular pentagon

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 7 | 0.277511095116738 | 1 | 6 | too slow | 3957 |
| 8 | 0.257541824499761 | 1 | 7 | 39121 boxes, 30 s | 18133 |
| 9 | 0.243640224398758 | 1 | 8 | too slow | 21830 |
| 10 | 0.230721507966320 | 1 | 8 | too slow | 587292 |
| 11 | 0.224333593339507 | 1 | 10 | too slow | 409413 |
| 12 | 0.217384640521345 | 1 | 12 | too slow | 168816 |
| 14 | 0.202386816022747 | 1 | 12 | too slow | 4191222 |

### P82, m = 6. Equal circles in a regular hexagon

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 0.333404971007943 | 1 | 5 | 388 boxes, < 1 s | 213 |
| 8 | 0.269585370786375 | 1 | 7 | too slow | 83981 |
| 9 | 0.249261972966384 | 2 | 9 | too slow | 226365 |
| 10 | 0.242756322540443 | 1 | 10 | too slow | 120829 |
| 11 | 0.232050807568877 | 8 | 11 | too slow | 396528 |
| 12 | 0.232050807568877 | 1 | 12 | 16511 boxes, 24 s | 5748 |
| 13 | 0.216506350946109 | 1 | 13 | too slow | 4095619 |
| 14 | 0.214290684432900 | 1 | 14 | too slow | 470924 |

### P82, m = 8. Equal circles in a regular octagon

| n | value | optimal layouts | locked | short program | boxes in verify |
|---|---|---|---|---|---|
| 5 | 0.348203325454031 | 1 | 5 | 708 boxes, < 1 s | 481 |
| 6 | 0.317727658062272 | 1 | 6 | 38373 boxes, 19 s | 3553 |
| 7 | 0.310945216831247 | 1 | 7 | too slow | 1736 |
| 8 | 0.285852433676719 | 1 | 7 | too slow | 180415 |

### Also confirmed

Player 59.27% was first to submit proofs to MinMax Arena for the cases below (25 and 26 December 2026). The programs here confirm the same values.

- P08, n = 7 and 11
- P09, n = 7 and 10
- P12, n = 9 and 12–17
- P30, n = 8–10

## Test

As a test, the list of known neighbourhoods was left out for 90 of the cases. Without it a program must not report a proof, because the record layout itself remains. In 87 cases both programs then stopped exactly at a layout with the record value, and in 3 cases the time limit of 8 seconds came first. No program reported a proof.

## Files

- `short-programs/`: one self-contained Python program for each case that it can handle within about a minute. It needs only the standard library: `python3 p31-n8.py`.
- `verify/`: a separate program for all cases. `g++ -O3 -o verify verify.cpp`, then `python3 verify.py ../certificates/p31-n8.json 600`. It needs numpy and scipy, which only suggest weights. All decisions are made in integers or exact fractions.
- `search/`: the C++ program with which the cases were found first, with its input files.
- `certificates/`: the record layouts in 80 decimals.

The programs in `verify/` and `search/` were written separately, and both confirm every case in the tables.

The work was done by Claude Opus 5.6 (Anthropic) under the direction of Joost de Winter.
