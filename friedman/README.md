# Records that beat Friedman

MinMax Arena records held by Joost de Winter that are better than the value on Erich Friedman's Packing Center.

- Arena data: snapshot of 2026-12-18T14:20:51.258Z (UTC).
- Records: 12.
- Written on 2026-12-18.

| Problem | n | My value | Friedman | First to beat Friedman | Recorded (UTC) |
|---|---:|---:|---:|---|---|
| [Consecutive L shapes in a square](https://minmaxarena.com/en/problems/consecutive-ells-in-square/p96-n11-v1) | 11 | 40.970020954 | [40.97498](https://erich-friedman.github.io/packing/conLinsqu/) | Joost de Winter | 2026-12-13 |
| [Consecutive L shapes in a square](https://minmaxarena.com/en/problems/consecutive-ells-in-square/p96-n20-v1) | 20 | 94.717989438 | [95](https://erich-friedman.github.io/packing/conLinsqu/) | T.A. | 2026-12-15 |
| [Consecutive dominoes in a square](https://minmaxarena.com/en/problems/consecutive-dominoes-in-square/p95-n35-v1) | 35 | 173 | [174](https://erich-friedman.github.io/packing/condominsqu/) | Joost de Winter | 2026-12-16 |
| [Consecutive dominoes in a square](https://minmaxarena.com/en/problems/consecutive-dominoes-in-square/p95-n39-v1) | 39 | 203 | [204](https://erich-friedman.github.io/packing/condominsqu/) | Joost de Winter | 2026-12-16 |
| [Consecutive rectangles in similar rectangles](https://minmaxarena.com/en/problems/consecutive-rectangles-in-rectangle/p97-n16-v1) | 16 | 38.832975684 | [38.884444190447161385795804](https://erich-friedman.github.io/packing/minrect/) | Joost de Winter | 2026-11-21 |
| [Dominoes in a square](https://minmaxarena.com/en/problems/dominoes-in-square/p90-n27-v1) | 27 | 7.950474017 | [7.95092](https://erich-friedman.github.io/packing/dominsqu/) | Joost de Winter | 2026-12-15 |
| [L's in a square](https://minmaxarena.com/en/problems/ells-in-square/p91-n28-v1) | 28 | 9.792633543 | [9.79450](https://erich-friedman.github.io/packing/linsqu/) | Joost de Winter | 2026-12-14 |
| [L's in a square](https://minmaxarena.com/en/problems/ells-in-square/p91-n29-v1) | 29 | 9.914213599 | [9.93198](https://erich-friedman.github.io/packing/linsqu/) | Joost de Winter | 2026-12-14 |
| [L's in a square](https://minmaxarena.com/en/problems/ells-in-square/p91-n35-v1) | 35 | 10.828427199 | [10.8639610306789277196075992589405](https://erich-friedman.github.io/packing/linsqu/) | Joost de Winter | 2026-12-14 |
| [Lighting a unit square](https://minmaxarena.com/en/problems/lights-in-a-square/p51-n15-v1) | 15 | 115.163545 | [115.159](https://erich-friedman.github.io/packing/lightsqu/) | 今天 | 2026-12-08 |
| [Tans in a square](https://minmaxarena.com/en/problems/tans-in-square/p89-n23-v1) | 23 | 3.457946212 | [3.45801](https://erich-friedman.github.io/packing/taninsqu/) | Joost de Winter | 2026-11-17 |
| [Unit circles in a minimum-area triangle](https://minmaxarena.com/en/problems/unit-circles-in-minimum-area-triangle/p66-n41-v1) | 41 | 159.4407486445534131195 | [160.08329](https://erich-friedman.github.io/packing/cirinttt/) | Joost de Winter | 2026-12-18 |

## Notes

- A record is included when the Arena's reference for the instance is a Friedman page and the Arena marks the record as ahead of it.
- Each JSON file holds the answer as submitted to the Arena (the construction), the Friedman value and the time of recording.
- The column First to beat Friedman names the player who first beat the Friedman value on the Arena.
- A record is left out when it beats Friedman by less than 0.000001 (relative), or when another player first beat Friedman and my own step over the previous holder is below 0.000001.
- Where Friedman's page changed after the Arena stored its reference, the table gives the value and address of his current page (`LIVE_REFERENCE` in the script).
- `python3 backup_friedman.py` in the folder above rebuilds this folder from the live data.
