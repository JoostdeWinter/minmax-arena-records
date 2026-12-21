"""Check the grids of this folder: no four selected points on one circle or one line. Python 3.8+."""
import csv
import json
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def verify(payload, n):
    if type(payload) is not dict or set(payload) != {"rows"}:
        raise ValueError("Expected a JSON object with a rows field")
    rows = payload["rows"]
    if type(rows) is not list or len(rows) != n or any(
        type(row) is not str or len(row) != n or set(row) - {"0", "1"} for row in rows
    ):
        raise ValueError(f"Expected {n} rows of {n} binary digits")
    p = [(x, y, x*x + y*y) for y, row in enumerate(rows)
         for x, bit in enumerate(row) if bit == "1"]
    count = 0
    # Subtract the first lifted point from the other three. Coplanarity in
    # (x,y,x^2+y^2) is equivalent to a common circle or straight line.
    for i, (x, y, z) in enumerate(p):
        vectors = [(u-x, v-y, w-z) for u, v, w in p[i+1:]]
        for (a,b,c), (d,e,f), (g,h,j) in combinations(vectors, 3):
            if (b*f-c*e)*g + (c*d-a*f)*h + (a*e-b*d)*j == 0:
                bad = [(x,y), (x+a,y+b), (x+d,y+e), (x+g,y+h)]
                raise ValueError(f"Four points on one circle or line: {bad}")
            count += 1
    if count != comb(len(p), 4):
        raise RuntimeError("Enumeration incomplete")
    return len(p), count


def main():
    with (ROOT / "index.csv").open(encoding="utf-8", newline="") as fp:
        table = list(csv.DictReader(fp))
    total = 0
    for row in table:
        n = int(row["n"])
        answer = json.loads((ROOT / row["file"]).read_text(encoding="utf-8"))
        points, checks = verify(answer, n)
        if points != int(row["points"]) or checks != int(row["quadruples"]):
            raise ValueError(f"Mismatch with index.csv for {row['file']}")
        total += checks
        if row["published"]:
            published = int(row["published"])
            if points <= published or points - published != int(row["gain"]):
                raise ValueError(f"Mismatch with index.csv for {row['file']}")
            print(f"PASS  n={n:2d}  {published} -> {points}  {checks:>9,} quadruples")
        else:
            print(f"PASS  n={n:2d}  no published value, {points} points  {checks:>9,} quadruples")
    print(f"Verified {len(table)} grids and {total:,} quadruples. No violations.")
    second = json.loads((ROOT / "p104-n20-second-layout.json").read_text(encoding="utf-8"))
    points, checks = verify(second, 20)
    if points != 39:
        raise ValueError("The second layout for n = 20 has the wrong number of points")
    print(f"PASS  p104-n20-second-layout.json  {points} points  {checks:,} quadruples")


if __name__ == "__main__":
    main()
