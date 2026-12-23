#!/usr/bin/env python3
"""Traegt fehlende Controller-Namen in einen Song ein: python3 tools/devices.py SONG.bsk

Bespoke loescht beim Speichern die Namen aller Geraete, die gerade nicht angeschlossen sind.
start.command ruft das vor jedem Oeffnen auf; unveraenderte Songs werden nicht neu geschrieben."""
import os, sys
import bespoke as b
import mapping

DEVICES = {"tasten": (mapping.MPK, mapping.MPK), "pads": (mapping.MPK, mapping.MPK),
           "mixer": (mapping.NANO_IN, mapping.NANO_OUT), "smcpad": (mapping.SMC, mapping.SMC), "smcregler": (mapping.SMC, mapping.SMC)}


def fix_devices(data):
    layout, state = b.read_bsk(data)
    fixed = []
    for m in layout["modules"]:
        if m["name"] in DEVICES and m["type"] == "midicontroller" and not m.get("devicein"):
            m["devicein"], m["deviceout"] = DEVICES[m["name"]]
            fixed.append(m["name"])
    return (b.write_bsk(layout, state) if fixed else data), fixed


if __name__ == "__main__":
    path = sys.argv[1]
    data, fixed = fix_devices(open(path, "rb").read())
    if fixed:
        with open(path + ".tmp", "wb") as f:
            f.write(data)
        os.replace(path + ".tmp", path)
        print("Controller-Namen ergaenzt:", ", ".join(fixed))
