#!/usr/bin/env python3
"""Bringt aeltere Songs auf den Stand der Vorlage: Loop-Baenke, SMC-PAD, aktuelles Skript.

  python3 tools/banks.py SONG.bsk [...]   schreibt SONG_neu.bsk daneben, das Original bleibt unveraendert"""
import sys
from pathlib import Path
import bespoke as b
import mapping

SCRIPT = (Path(__file__).parent / "banks_script.py").read_text()
CONTROLS = set(mapping.SCRIPT_BUTTONS)  # uebernimmt das Skript


def add_banks(data):
    layout, state = b.read_bsk(data)
    names = {m["name"] for m in layout["modules"]}
    if not {"mixer", "instrument", "loop_drums"} <= names:
        raise SystemExit("Das ist kein Beatmachine-Song")
    if "bankscript" in names:
        layout, state = b.read_bsk(b.remove_modules(data, {"bankscript"}))
    for m in layout["modules"]:
        if m["name"] == "mixer":
            m["connections"] = [c for c in m["connections"] if "grid_index" in c or c["control"] not in CONTROLS]
    if "banken" not in names:
        layout["modules"].append({"type": "grid", "name": "banken", "position": [560, 100]})
    return b.add_script(b.write_bsk(layout, state), SCRIPT, "bankscript", [720, 165])


def add_missing(data, template, names=("smcpad", "smcregler", "smcwahl")):
    """Uebernimmt (oder erneuert) Module samt Zustand aus der Vorlage (ohne Zustand laedt Bespoke keine Belegungen)."""
    have = {m["name"] for m in b.read_bsk(data)[0]["modules"]}
    layout, state = b.read_bsk(b.remove_modules(data, have & set(names)))
    source, source_state = b.read_bsk(template)
    chunks = b.module_chunks(source_state)
    for m in source["modules"]:
        if m["name"] in names:
            layout["modules"].append(m)
            state = b.insert_chunk(state, chunks[m["name"]])
    return b.write_bsk(layout, state)


if __name__ == "__main__":
    if not sys.argv[1:]:
        raise SystemExit(__doc__)
    template = (b.ROOT / "config/beatmachine.bsk").read_bytes()
    for path in map(Path, sys.argv[1:]):
        out = path.with_name(path.stem + "_neu.bsk")
        if out.exists():
            raise SystemExit(f"{out} existiert schon")
        out.write_bytes(add_banks(add_missing(path.read_bytes(), template)))
        print("geschrieben:", out)
