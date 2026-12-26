# Packing records of Joost de Winter

Records on MinMax Arena (https://minmaxarena.com) that beat the reference tables, and entries credited to me
on Erich Friedman's Packing Center, with full coordinates.

- `packomania/` holds my Arena records that beat the Packomania tables of Eckard Specht. See `packomania/README.md`.
- `friedman/` holds my Arena records that beat Erich Friedman's Packing Center. See `friedman/README.md`.
- `friedman/credited/` holds the entries credited to me on the Packing Center itself, with checked coordinates.
  See `friedman/credited/README.md`.
- `no-four-on-a-circle/` holds my Arena records for the no-four-on-a-circle problem that beat the published lower bounds
  of Ghosal et al. (2026) and IRSI, for the grids of size 20, 22, 25, 27, 28 and 29, and my records for the grids of
  size 31, 39 and 47, where no lower bound has been published. See `no-four-on-a-circle/README.md`.
- `l-trominoes-in-square/` holds exact packings of 28, 29, 35 and 43 L-trominoes in a square that are smaller than the
  values on Friedman's Packing Center, and 20 packings for 51 to 100 pieces, beyond the end of his table. Those for 28, 29
  and 35 match my Arena records. See `l-trominoes-in-square/README.md`.
- `optimality-proofs/` holds computer-assisted proofs that the best known layouts of points and equal circles cannot be improved,
  for 113 cases in fourteen families of the Arena. See `optimality-proofs/README.md`.

## Credit

These folders list packings to which I made a real contribution. The rule is applied from the record history on each Arena page.

- A record is listed when I was the first to beat the reference (Packomania or Friedman) on the Arena,
  or when my own step on the previous holder's value is at least 1e-6 (relative).
- A record must also beat the reference itself by at least 1e-6 (relative).
- Where another player was the first to beat the reference, the index names that player in the column
  `first_to_beat_packomania` or `first_to_beat_friedman`, together with the previous holder.
- Small refinements of another player's packing, or of the reference packing, are left out.
- For the Packing Center entries, the index names the entry each one replaced and its finder.

## Rebuilding

- `python3 backup_packomania.py` rebuilds `packomania/` from the live Arena data and the live Packomania tables.
- `python3 backup_friedman.py` rebuilds `friedman/` from the live Arena data.
- `credits.py` holds the credit check used by both.
- `no-four-on-a-circle/` is a fixed folder with its own checker, `python3 no-four-on-a-circle/verify.py`.
- `l-trominoes-in-square/` is a fixed folder with its own checks, `python3 controls.py` inside that folder and
  `python3 verify.py` inside its subfolder `to-100/`.

## Licence

All files are released under the MIT licence (see `LICENSE`).
