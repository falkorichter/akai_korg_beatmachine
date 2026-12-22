#!/usr/bin/env python3
"""Baut die Loop-Baenke in einen Song ein.

  python3 tools/banks.py SONG.bsk [...]   schreibt SONG_banks.bsk daneben, das Original bleibt unveraendert"""
import sys
from pathlib import Path
import bespoke as b

SCRIPT = (Path(__file__).parent / "banks_script.py").read_text()
CONTROLS = {60, 61, 62, 45, 36, 37, 38, 69, 70}  # uebernimmt das Skript


def add_banks(data):
    layout, state = b.read_bsk(data)
    names = {m["name"] for m in layout["modules"]}
    if names & {"banken", "bankscript"}:
        raise SystemExit("Song hat schon Loop-Baenke")
    if not {"mixer", "instrument", "loop_drums"} <= names:
        raise SystemExit("Das ist kein Beatmachine-Song")
    for m in layout["modules"]:
        if m["name"] == "mixer":
            m["connections"] = [c for c in m["connections"] if "grid_index" in c or c["control"] not in CONTROLS]
    layout["modules"].append({"type": "grid", "name": "banken", "position": [560, 100]})
    return b.add_script(b.write_bsk(layout, state), SCRIPT, "bankscript", [720, 165])


if __name__ == "__main__":
    if not sys.argv[1:]:
        raise SystemExit(__doc__)
    for path in map(Path, sys.argv[1:]):
        out = path.with_name(path.stem + "_banks.bsk")
        if out.exists():
            raise SystemExit(f"{out} existiert schon")
        out.write_bytes(add_banks(path.read_bytes()))
        print("geschrieben:", out)
