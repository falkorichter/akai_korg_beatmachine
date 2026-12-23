#!/usr/bin/env python3
"""Zeichnet die Belegung aller Controller als ASCII-Bild, erzeugt aus tools/mapping.py.

  python3 tools/layout.py           zeigt die Bilder im Terminal
  python3 tools/layout.py --write   aktualisiert sie in README.md (macht auch tools/build.py)"""
import sys, textwrap
import bespoke as b
import mapping as m

START, END = "<!-- belegung:start (erzeugt von tools/layout.py) -->", "<!-- belegung:ende -->"
NAME = {"bass": "Bass", "keys": "Keys", "lead": "Lead", "pad": "Fläche", "drums": "Pads", "reverb": "Hall", "master": "Gesamt"}
FIXED = {"beat_volume~scale": "Anschlag Beat", "transport~swing": "Swing", "beat~enabled": "Beat an/aus",
         "fx_reverb~freeverb~room size": "Raumgröße", "transport~play/pause": "Pause / weiter", "transport~reset": "Zum Anfang",
         "transport~ - ": "Tempo -", "transport~ + ": "Tempo +", "metronome~enabled": "Metronom",
         "bass~fmax": "Filter Bass", "keys~mod": "Klang Keys", "lead~fmax": "Filter Lead", "pad~fmax": "Filter Fläche",
         "fx_keys~mix0": "Delay Keys", "fx_lead~mix0": "Delay Lead", "lead~q": "Resonanz Lead", "pad~envA": "Attack Fläche",
         "bass~q": "Resonanz Bass", "fx_keys~delay~amount": "Echo-Länge Keys", "lead~detune": "Breite Lead", "pad~detune": "Breite Fläche",
         "bankscript~a": "Bank zurück", "bankscript~b": "Bank vor", "bankscript~c": "Loop in Bank speichern", "bankscript~d": "Pads: Loops / Drums umschalten"}


def describe(c):
    path, value = c["uicontrol"], c.get("value")
    if path in FIXED:
        return FIXED[path]
    module, control = path.split("~", 1)
    if path == "instrument~route":
        return NAME[m.TRACKS[value]] + " spielen"
    track = NAME[module.split("_", 1)[1]]
    return {"volume": f"Lautst. {track}", "amount": f"Hall {track}", "write": f"{track} aufnehmen", "del/mute": f"{track} stumm",
            "clear": f"{track} löschen", "num bars": f"Loops {value} Takt" + ("e" if value != 1 else "")}[control]


def labels(connections, extra=()):
    found = {c["control"]: describe(c) for c in connections}
    assert not set(found) & set(extra), "doppelt belegt"
    return {**found, **dict(extra)}


def grid(rows, width):
    """rows: Zeilen aus (Titel, Text); None = Luecke. Zeichnet Kaestchen mit umbrochenem Text."""
    line = "+" + ("-" * width + "+") * len(rows[0])
    out = [line]
    for row in rows:
        cells = [[title.center(width)] + [t.center(width) for t in textwrap.wrap(text or "-", width - 1)] for title, text in row]
        for i in range(max(map(len, cells))):
            out.append("|" + "|".join(c[i] if i < len(c) else " " * width for c in cells) + "|")
        out.append(line)
    return out


def beside(*blocks, gap="   "):
    height = max(map(len, blocks))
    blocks = [[""] * (height - len(x)) + x for x in blocks]  # unten buendig
    return [gap.join(t.ljust(max(map(len, x))) for t, x in zip(row, blocks)).rstrip() for row in zip(*blocks)]


def nano():
    t = labels(m.nano_connections(), m.SCRIPT_BUTTONS.items())
    cell = lambda title, cc: (title, t.get(cc))
    transport = (grid([[cell("TRACK <", 58), cell("TRACK >", 59)]], 9)
                 + grid([[cell("CYCLE", 46), cell("SET", 60), cell("MARKER<", 61), cell("MARKER>", 62)]], 9)
                 + grid([[cell("<<", 43), cell(">>", 44), cell("STOP", 42), cell("PLAY", 41), cell("REC", 45)]], 9))
    rows = [[cell(f"{name} {i + 1}", base + i) for i in range(8)] for name, base in (("Regler", 16), ("S", 32), ("M", 48), ("R", 64), ("Fader", 0))]
    return ["Linke Seite:"] + transport + ["", "Rechte Seite, Kanal 1-8 (Regler oben, S/M/R links neben dem Fader):"] + grid(rows, 11)


def drum(i):
    return m.KIT[i].split("/")[1].replace("[", "").replace("]", "")


def mpk():
    t = labels(m.key_connections())
    pads = lambda bank: grid([[(f"Pad {i + 1}", drum(bank * 8 + i)) for i in row] for row in (range(4, 8), range(4))], 11)
    knobs = grid([[(f"Regler {i + 1}", t.get(70 + i)) for i in row] for row in (range(4), range(4, 8))], 11)
    keys = ["+" + "-" * 97 + "+", "|" + "25 Tasten: spielen das mit S1-S4 gewählte Instrument".center(97) + "|", "+" + "-" * 97 + "+"]
    return beside(pads(0), knobs) + keys + ["", "Pads nach Druck auf BANK A/B:"] + pads(1)


def smc():
    t = labels(m.smc_connections())
    knobs = grid([[(f"Regler {i}", t.get(29 + i)) for i in row] for row in ((7, 8), (5, 6), (3, 4), (1, 2))], 11)
    pads = lambda text: grid([[(f"Pad {i + 1}", text(i)) for i in range(r, r + 4)] for r in (12, 8, 4, 0)], 11)
    slot = lambda i: f"{NAME[m.TRACKS[3 - i // 4]]} Bank {i % 4 + 1}"
    side = ["BT           Bluetooth, nicht nötig", "PAD BANK     -", "KNOB BANK    egal, beide gleich"]
    side += [f"{name:<12} {t.get(cc)}" for name, cc in (("<", 25), (">", 26), ("PLAY", 27), ("PAUSE", 28), ("REC", 29))]
    side += ["SHIFT        -", "NOTE REPEAT  (Gerätefunktion)"]
    return beside(knobs, pads(slot), side) + ["", "Pads nach Druck auf PLAY (Drums):"] + pads(drum)


def markdown():
    parts = [("nanoKONTROL2", "Mischpult und Loop-Steuerung.", nano()), ("MPK mini 3", "Tasten für die Instrumente, Pads für Drums. Programm „MPC“ verwenden (PROG SELECT halten, Pad 1).", mpk()),
             ("M-VAVE SMC-PAD", "Pads als Loop-Plätze: **antippen lädt, halten (0,6 s) speichert**. PLAY schaltet auf 16 Drum-Pads um. Anschluss per USB. Welcher Regler welche Nummer hat, ist noch nicht am Gerät bestätigt.", smc())]
    return "\n\n".join(f"### {title}\n\n{text}\n\n```text\n" + "\n".join(art) + "\n```" for title, text, art in parts)


def updated(readme):
    head, rest = readme.split(START)
    return head + START + "\n\n" + markdown() + "\n\n" + END + rest.split(END)[1]


def write():
    path = b.ROOT / "README.md"
    path.write_text(updated(path.read_text()))


if __name__ == "__main__":
    write() if "--write" in sys.argv else print(markdown())
