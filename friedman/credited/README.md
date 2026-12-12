# Entries credited to me on Erich Friedman's Packing Center

Entries of the Packing Center (https://erich-friedman.github.io/packing/) credited to Joost de Winter, with coordinates.
Snapshot of the site: 11 December 2026 (commit 69dc4cf7 of erich-friedman.github.io).

- Entries: 119 on 28 pages.
- `index.csv` lists page, n, the value on the site, the value of the coordinates, and the entry it replaced with its finder
  (where the site history since August 2026 shows one).
- `coordinates/` holds one JSON file per entry: the container and every piece (circle centre and radius, or polygon vertices).
- Every packing was checked: no two pieces overlap and every piece lies inside the container, with a gap of at least 1e-12.
  Where the original coordinates were not at hand, the packing was read from the picture on the site and optimized again.
  Some coordinates are slightly better than the value on the site.

## Left out

These entries are credited to me on the site but are left out here, because they add too little to an earlier packing.

- Octagons in Triangles, n = 26 (s = 19.06452+): refines the packing of Joshua Wolk by 5e-7 (relative).
- Octagons in Triangles, n = 32 (s = 21.28490+): refines the packing of Joshua Wolk by 5e-7 (relative).
- Triangles in Hexagons, n = 32 (s = 2.46096+): a small numerical refinement of the earlier packing.
- Triangles in Hexagons, n = 38 (s = 2.65997+): a small numerical refinement of the earlier packing.
- Triangles in Hexagons, n = 46 (s = 2.88829+): a small numerical refinement of the earlier packing.
- Triangles in Hexagons, n = 49 (s = 2.97691+): a small numerical refinement of the earlier packing.
