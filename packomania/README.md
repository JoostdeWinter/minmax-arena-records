# Records that beat Packomania

MinMax Arena records held by Joost de Winter that are better than the value in the Packomania tables of Eckard Specht.

- Arena data: snapshot of 2026-12-12T13:12:38.766Z (UTC).
- Records: 175, recorded on the Arena between 2026-10-27 and 2026-12-12.
- Written on 2026-12-12.

| Family | Shape | Records | Packomania table, last update |
|---|---|---:|---|
| Equal circles in a 2:1 rectangle |  | 18 | [crc](https://www.packomania.com/crc_500/crc.html), 24-Jun-2013 |
| Circles of radius 1, 2, ..., n in a square |  | 32 | [csqn](https://www.packomania.com/csqn/csqn.html), 10-Sep-2026 |
| Circles of radius 1, 2, ..., n in a circle |  | 115 | [ccin](https://www.packomania.com/ccin/ccin.html), 10-Sep-2026 |
| Equal circles in a regular pentagon, hexagon or octagon | hexagon | 6 | [chx](https://www.packomania.com/chx/chx.html), 18-Dec-2020 |
| Equal circles in a regular pentagon, hexagon or octagon | pentagon | 4 | [cpt](https://www.packomania.com/cpt/cpt.html), 06-Mar-2023 |

## Files

- `index.csv` has one row per record: family, shape, n, instance, objective, my value, the Packomania value, the gain,
  the relative gain in percent, the time the Arena recorded it (UTC), the method label, both links and the file name.
- Each family has a folder with one JSON file per record. A file holds the answer as submitted to the Arena (coordinates),
  the Packomania reference, the gain and the time of recording.

## Notes

- `recorded_at_utc` is the time at which the Arena accepted the current record. A later, better record on the same instance replaces an earlier one.
- Values use the units of the Arena. For the 2:1 rectangle the Packomania radius (1 x 0.5 rectangle) is doubled.
- The Arena checks every answer with exact arithmetic on nine decimals.
- `first_to_beat_packomania` names the player who first beat the Packomania value on the Arena.
  Where this is another player, that player found the first packing better than Packomania, and my record improves on it.
- `previous_holder` is the player who held the record before me, and `own_step_relative` is my improvement on that value.
- A record is left out when it beats Packomania by less than 0.000001 (relative), or when another player first beat Packomania and my own step is below 0.000001: such records refine another packing.
- `python3 backup_packomania.py` in the folder above rebuilds this folder from the live data.
