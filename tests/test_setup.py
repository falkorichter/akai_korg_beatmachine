#!/usr/bin/env python3
"""Spielt config/beatmachine.bsk mit virtuellen Controllern durch und prueft Werte und Ausgangspegel.

Ohne Argument laufen alle Teile parallel, sonst nur der genannte: regler, spuren12, spuren34, drums, baenke."""
import json, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import bespoke as b
import banks
import layout
import mapping

# Gleich lange Namen, damit sie im binaeren Savestate 1:1 ersetzt werden koennen
PARTS = ["regler", "spuren12", "spuren34", "drums", "baenke"]
PROBE = '''
import json
import os
import module
import grid
banken = grid.get("banken")
OUT = os.path.join(os.environ["BESPOKE_DATA_DIR"], "probe.json")
PATHS = json.loads(PATHS_JSON)
me.set("transport~tempo", 200)
peak = [0, 0, 0, 0, 0, 0, 0, 0]
count = [0]
def tick():
    count[0] += 1
    peak.pop(0)
    peak.append(me.get("pegel~level"))
    if os.path.exists(OUT + ".save"):
        os.remove(OUT + ".save")
        module.create("comment", 1500, 100)
    with open(OUT + ".tmp", "w") as f:
        json.dump({"n": count[0], "level": max(peak), "grid": [[banken.get_cell_color(c, r) for c in range(4)] for r in range(5)], "v": {p: me.get(p) for p in PATHS}}, f)
    os.replace(OUT + ".tmp", OUT)
    me.schedule_call(0.03, "tick()")
tick()
'''
failed = []


def check(name, ok, info=""):
    print("ok  " if ok else "FAIL", name, info if not ok else "")
    if not ok:
        failed.append(name)


def run(part, song=None):
    n = PARTS.index(part)
    KB, NANO, SMC = f"BM test K{n}", f"BM test nan{n} SLIDER/KNOB", f"BM test smcpad{n} Mstr"
    data = song or (b.ROOT / "config/beatmachine.bsk").read_bytes()
    saved = None
    for real, fake in ((mapping.MPK, KB), (mapping.NANO_IN, NANO), (mapping.SMC, SMC)):
        assert len(real) == len(fake)
        data = data.replace(real.encode(), fake.encode())
        data = data.replace(json.dumps(real).encode(), json.dumps(fake).encode())
    conns = [(0, c) for c in mapping.key_connections()] + [(1, c) for c in mapping.nano_connections()] + [(2, c) for c in mapping.smc_connections()]
    paths = sorted({c["uicontrol"] for _, c in conns} | {"transport~tempo", "smcwahl~route"})
    OUT = f"BM test nan{n} CTRL"
    layout = json.loads((b.FACTORY / "controllers/nanoKONTROL2 SLIDERKNOB.json").read_text())
    layout["outdevice"] = OUT
    data = data.replace(json.dumps(mapping.NANO_OUT).encode(), json.dumps(OUT).encode())
    s = b.Session(data, f"PATHS_JSON = {json.dumps(paths)!r}\n" + PROBE, sources=(KB, NANO, SMC, ">" + OUT), trusted=(banks.SCRIPT,), layouts={NANO.replace("/", ""): layout,
                  # Der Savestate nennt die Original-Layoutdatei, sie darf nicht auf das echte Geraet zeigen
                  "nanoKONTROL2 SLIDERKNOB": layout})
    try:
        s.wait("probe.json")
        read = lambda: json.loads((s.dir / "probe.json").read_text())
        value = lambda p: read()["v"][p]

        def nano(cc, v=127):
            s.cc(1, cc, v)
            if v == 127:
                s.cc(1, cc, 0)
            time.sleep(0.12)

        def smc(cc):
            s.cc(2, cc, 127); s.cc(2, cc, 0); time.sleep(0.25)

        def level(seconds=1.5):
            time.sleep(0.45)  # alte Messwerte und Ausklang abwarten
            end, top = time.time() + seconds, 0
            while time.time() < end:
                top = max(top, read()["level"])
                time.sleep(0.05)
            return top

        s.cc(1, 7, 12)          # leise
        if part == "regler":
            for src, c in conns:  # Regler und Schalter
                p = c["uicontrol"]
                if "value" in c:
                    continue
                if c.get("toggle"):
                    before = value(p)
                    nano(c["control"])
                    on = value(p)
                    nano(c["control"])
                    check(f"CC {c['control']:3} schaltet {p}", on != before and value(p) == before, (before, on))
                    nano(c["control"]); time.sleep(0.1); lit = s.leds.get(c["control"])
                    nano(c["control"]); time.sleep(0.1); dark = s.leds.get(c["control"])
                    expect = (127, 0) if before == 0 else (0, 127)
                    check(f"CC {c['control']:3} LED folgt {p}", (lit, dark) == expect, (lit, dark))
                else:
                    s.cc(src, c["control"], 20); time.sleep(0.12); lo = value(p)
                    s.cc(src, c["control"], 100); time.sleep(0.12); hi = value(p)
                    check(f"CC {c['control']:3} regelt {p}", hi > lo, (lo, hi))
                    s.cc(src, c["control"], {7: 12}.get(c["control"], 64) if src == 1 else 64)
            for cc, bars in ((55, 2), (71, 4), (39, 1)):
                nano(cc)
                check(f"CC  {cc} setzt Loop-Laenge {bars}", all(value(f"loop_{t}~num bars") == bars for t in mapping.LOOPS))
            t0 = value("transport~tempo"); nano(44); t1 = value("transport~tempo"); nano(43)
            check("FF/REW aendern das Tempo", t1 == t0 + 1 and value("transport~tempo") == t0, (t0, t1))
            nano(41); time.sleep(0.3); a = read()["n"]; time.sleep(0.4)
            check("PLAY pausiert", read()["n"] == a)
            nano(41); time.sleep(0.4)
            check("PLAY laeuft weiter", read()["n"] > a)
            smc(28); time.sleep(0.3); a = read()["n"]; time.sleep(0.4)
            check("SMC PAUSE pausiert", read()["n"] == a)
            smc(28); time.sleep(0.4)
            check("SMC PAUSE laeuft weiter", read()["n"] > a)
            for i in (0, 1, 2, 3, 1):
                nano(32 + i); time.sleep(0.1)
                lit = [s.leds.get(32 + k) for k in range(4)]
                check(f"S{i + 1} LED zeigt das Instrument", lit == [127 * (k == i) for k in range(4)], lit)
        for cc in range(16, 21):
            s.cc(1, cc, 0)      # Hall aus, sonst misst der Test den Nachhall
        for cc in (74, 75, 77):
            s.cc(0, cc, 0)      # Delay und langes Einschwingen aus
        nano(39)                # Loops auf 1 Takt
        if song:  # gespeichert wurde mit laufendem Keys-Loop
            check("Neu geladen: Loop laeuft gleich weiter", (l := level()) > 0.001, l)
        else:
            check("Stille am Anfang", level(0.6) < 0.001)
        if part.startswith("spuren"):
            for i, t in list(enumerate(mapping.TRACKS))[:2] if part == "spuren12" else list(enumerate(mapping.TRACKS))[2:]:
                nano(32 + i)
                check(f"S{i + 1} waehlt {t}", value("instrument~route") == i)
                nano(64 + i)
                s.send(0, 0x90, 60, 110); time.sleep(0.3); s.send(0, 0x80, 60, 0); time.sleep(1.2)
                nano(64 + i)
                time.sleep(1)
                check(f"{t}: Loop spielt weiter", (l := level()) > 0.001, l)
                nano(48 + i); time.sleep(1.2)
                check(f"{t}: Mute", (l := level(1.3)) < 0.001, l)
                nano(48 + i)
                check(f"{t}: Mute aus", (l := level()) > 0.001, l)
                nano(58 + i if i < 2 else 60); time.sleep(1.2)
                check(f"{t}: Loeschen", (l := level(1.3)) < 0.001, l)
        if part == "drums":
            smc(27)
            check("SMC PLAY schaltet die Pads auf Drums", value("smcwahl~route") == 0, value("smcwahl~route"))
            for src, n in [(0, n) for n in range(16)] + [(2, n) for n in range(16)]:
                time.sleep(0.5)
                s.send(src, 0x99, 36 + n, 120)
                end, top = time.time() + 0.5, 0
                while time.time() < end:
                    top = max(top, read()["level"]); time.sleep(0.03)
                s.send(src, 0x89, 36 + n, 64)
                check(f"{('MPK', '', 'SMC')[src]}-Pad {n + 1} klingt", top > 0.001, top)
            time.sleep(1)
            nano(68); s.send(0, 0x99, 36, 120); time.sleep(0.1); s.send(0, 0x89, 36, 0); time.sleep(1.2); nano(68)
            time.sleep(1)
            check("Pads: Loop spielt weiter", (l := level()) > 0.001, l)
            nano(36); nano(60); time.sleep(1)
            check("Pads: Loeschen", (l := level(1.3)) < 0.001, l)
            nano(53)
            check("M6 startet den Beat", (l := level()) > 0.001, l)
            nano(53); time.sleep(1)
            check("M6 stoppt den Beat", (l := level(1.3)) < 0.001, l)
        if part == "baenke":
            leds = lambda: [s.leds.get(c) for c in (37, 38, 69, 70)]
            one = lambda k: [127 * (i == k) for i in range(4)]
            if song:
                check("Neu geladen: Anzeige", read()["grid"][1] == [2, 4, 2, 3], read()["grid"])
                nano(61); time.sleep(1.2)
                check("Neu geladen: Bank 1 klingt", (l := level()) > 0.001, l)
                nano(62); time.sleep(1.2)
                check("Neu geladen: Bank 2 ist still", (l := level(1.3)) < 0.001, l)
            else:
                check("Start: Bank 1, REC-LED aus", leds() == one(0) and s.leds.get(45) == 0, (leds(), s.leds.get(45)))
                nano(65); s.send(0, 0x90, 60, 110); time.sleep(0.3); s.send(0, 0x80, 60, 0); time.sleep(1.2); nano(65)
                nano(45); time.sleep(0.2)
                g = read()["grid"]
                check("REC speichert nur Keys in Bank 1", g == [[1, -1, -1, -1], [3, -1, -1, -1]] + [[1, -1, -1, -1]] * 3, g)
                check("REC-LED zeigt belegt", s.leds.get(45) == 127, s.leds.get(45))
                nano(62); time.sleep(0.2)
                check("MARKER > zeigt Bank 2", leds() == one(1) and s.leds.get(45) == 0, (leds(), s.leds.get(45)))
                check("Leere Bank laesst den Loop laufen", (l := level()) > 0.001, l)
                nano(60); nano(71); time.sleep(1.2)
                check("MARKER SET loescht den aktuellen Loop", (l := level(1.3)) < 0.001, l)
                nano(45); nano(61); time.sleep(1.2)
                check("Bank 1 bringt den Loop zurueck", (l := level()) > 0.001, l)
                check("Bank 1 bringt die Taktzahl zurueck", value("loop_keys~num bars") == 1, value("loop_keys~num bars"))
                nano(62); time.sleep(1.2)
                check("Bank 2 ist still", (l := level(1.3)) < 0.001, l)
                check("Bank 2 hat 4 Takte", value("loop_keys~num bars") == 4, value("loop_keys~num bars"))
                nano(61); nano(61); time.sleep(0.2)
                check("MARKER < springt von 1 auf 4", leds() == one(3), leds())
                nano(69); nano(36); time.sleep(0.2)
                check("R6 waehlt Bank 3, S5 leuchtet", leds() == one(2) and s.leds.get(36) == 127, (leds(), s.leds.get(36)))
                nano(45); time.sleep(0.2)
                check("S5 + REC speichert die Pads", read()["grid"][4] == [-1, -1, 3, -1], read()["grid"][4])
                nano(33); nano(38); time.sleep(0.2)
                check("S2 schaltet zurueck auf Keys", s.leds.get(36) == 0 and s.leds.get(45) == 127, (s.leds.get(36), s.leds.get(45)))
                smc(26)
                check("SMC > waehlt die naechste Bank", leds() == one(2), leds())
                smc(29)
                check("SMC REC speichert", read()["grid"][1] == [2, 2, 3, -1], read()["grid"][1])
                smc(25)
                check("SMC < waehlt die vorige Bank", leds() == one(1), leds())

                def pad(note, seconds):
                    s.send(2, 0x99, note, 100); time.sleep(seconds); s.send(2, 0x89, note, 64); time.sleep(0.25)
                pad(44, 0.1); time.sleep(1.2)
                check("Pad 9 antippen laedt Keys Bank 1", (l := level()) > 0.001 and value("loop_keys~num bars") == 1, (l, value("loop_keys~num bars")))
                check("Anzeige: Keys Bank 1 geladen", read()["grid"][1] == [3, 4, 2, -1], read()["grid"][1])
                before = read()["grid"]
                pad(48, 0.1)
                check("Leeren Platz antippen aendert nichts", read()["grid"] == before, read()["grid"])
                pad(51, 0.4)
                check("Kurzes Halten speichert nicht", read()["grid"] == before, read()["grid"])
                pad(51, 1.0)
                check("Pad 16 halten speichert Bass Bank 4", read()["grid"][0] == [-1, 1, -1, 3], read()["grid"][0])
                pad(47, 1.0); nano(33); nano(60); time.sleep(1.2)
                check("Keys geloescht", (l := level(1.3)) < 0.001, l)
                pad(47, 0.1); time.sleep(1.2)
                check("Pad 12: Gehaltenes laesst sich wieder laden", (l := level()) > 0.001, l)
                for f in s.dir.glob("savestate/autosave/*"):
                    f.unlink()
                (s.dir / "probe.json.save").touch()
                saved = b.remove_modules(s.wait("savestate/autosave/*.bsk").read_bytes(), {"setup"})
    finally:
        s.close()
    if saved:  # gespeicherten Song neu oeffnen
        run(part, saved)
    print(f"\n{len(failed)} Fehler", failed)
    if not failed:
        shutil.rmtree(s.dir)
    else:
        print("Umgebung:", s.dir)
    return bool(failed)


if __name__ == "__main__":
    readme = (b.ROOT / "README.md").read_text()
    check("Belegungsbilder in README.md sind aktuell (sonst: python3 tools/layout.py --write)", layout.updated(readme) == readme)
    if sys.argv[1:]:
        sys.exit(run(sys.argv[1]))
    jobs = [(p, subprocess.Popen([sys.executable, __file__, p], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for p in PARTS]
    bad = len(failed)
    for p, job in jobs:
        out = job.communicate()[0]
        bad += job.returncode != 0
        print(f"== {p}\n{out}")
    sys.exit(bool(bad))
