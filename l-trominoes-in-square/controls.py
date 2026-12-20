"""Positive and negative controls for the L-tromino certificates. Python 3."""
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from verify_exact import verify as exact
from verify_arena import verify as arena

HERE = Path(__file__).resolve().parent

def run(name, n, check, transform, reason, scratch):
    data = json.loads((HERE / name).read_text(encoding="utf-8"))
    transform(data)
    path = scratch / name
    path.write_text(json.dumps(data),encoding="utf-8")
    try:
        with redirect_stdout(io.StringIO()):
            check(path,n)
    except ValueError as err:
        if reason.lower() in str(err).lower():
            print(f"PASS  {name} rejected {transform.__name__}")
            return
        raise
    raise RuntimeError(f"Undetected error in {name}, {transform.__name__}")

def duplicate(data):
    data["placements"][1] = data["placements"][0]

def outside(data):
    first = data["placements"][0]
    if type(first) is list:
        first[0] = [0,0]
    else:
        first["x"] = "0.000000000"

def tiny_overlap(data):
    # Piece 3 touches a neighbour. Move its centre one decimal grid unit left.
    first = data["placements"][2]
    first["x"] = "0.204755087"

def excess_precision(data):
    data["placements"][0]["turn"] = "0.0000000000"

def main():
    for n in (28,43):
        exact(HERE / f"L{n}-exact.json",n)
    arena(HERE / "p91-n28-v1.json")
    with TemporaryDirectory() as d:
        scratch = Path(d)
        for n in (28,43):
            name = f"L{n}-exact.json"
            run(name,n,exact,duplicate,"overlap",scratch)
            run(name,n,exact,outside,"outside",scratch)
        name = "p91-n28-v1.json"
        for change,reason in [(duplicate,"overlap"),(outside,"wall"),
                              (tiny_overlap,"overlap"),(excess_precision,"nine decimal")]:
            run(name,28,arena,change,reason,scratch)

if __name__ == "__main__":
    main()
