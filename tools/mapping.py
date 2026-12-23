"""Module, Verkabelung und Controller-Belegung der Beatmachine.

Hier aendern, dann `python3 tools/build.py` ausfuehren.
Die CC- und Notennummern stammen aus den Geraete-Dumps (MPK-Programm "MPC", nanoKONTROL2 im CC-Modus).
"""

MPK = "MPK mini 3"
SMC = "SINCO SMC-PAD-Master"  # M-VAVE SMC-PAD ueber USB: Pads = Noten 36-51 auf Kanal 10 (mitgeschnitten)
NANO_IN = "nanoKONTROL2 SLIDER/KNOB"
NANO_OUT = "nanoKONTROL2 CTRL"

TRACKS = ["bass", "keys", "lead", "pad"]
SYNTH_TYPE = {"bass": "oscillator", "keys": "fmsynth", "lead": "oscillator", "pad": "oscillator"}
# MPK-Regler 1-4: Klangfarbe der Spur
TONE = {"bass": "bass~fmax", "keys": "keys~mod", "lead": "lead~fmax", "pad": "pad~fmax"}
LOOPS = TRACKS + ["drums"]


def slider(cc, path):
    return {"type": "control", "control": cc, "uicontrol": path}


def toggle(cc, path):
    return {"type": "control", "control": cc, "uicontrol": path, "toggle": True}


def press(cc, path, value=1, led=False):
    return {"type": "control", "control": cc, "uicontrol": path, "value": value, "twoway": led}


def nano_connections():
    c = []
    for i, t in enumerate(TRACKS):
        c.append(slider(i, f"fx_{t}~volume"))             # Fader 1-4
        c.append(slider(16 + i, f"send_{t}~amount"))      # Regler 1-4: Hall
        c.append(press(32 + i, "instrument~route", i, led=True))  # S 1-4: Instrument waehlen
    c.append(slider(4, "fx_drums~volume"))                # Fader 5
    c.append(slider(20, "send_drums~amount"))             # Regler 5: Hall
    for i, t in enumerate(LOOPS):
        c.append(toggle(48 + i, f"loop_{t}~del/mute"))    # M 1-5
        c.append(toggle(64 + i, f"loop_{t}~write"))       # R 1-5
    for cc, t in zip([58, 59], LOOPS):                    # TRACK < >; MARKER, REC, S5-7, R6-7: tools/banks_script.py
        c.append(press(cc, f"loop_{t}~clear"))
    c.append(slider(5, "beat_volume~scale"))              # Fader 6
    c.append(slider(21, "transport~swing"))               # Regler 6
    c.append(toggle(53, "beat~enabled"))                  # M 6
    c.append(slider(6, "fx_reverb~volume"))               # Fader 7
    c.append(slider(22, "fx_reverb~freeverb~room size"))  # Regler 7
    c.append(slider(7, "fx_master~volume"))               # Fader 8
    for cc, bars in [(39, 1), (55, 2), (71, 4)]:          # S/M/R 8: Loop-Laenge
        c += [press(cc, f"loop_{t}~num bars", bars) for t in LOOPS]
    c.append(press(41, "transport~play/pause"))           # PLAY
    c.append(press(42, "transport~reset"))                # STOP
    c.append(press(43, "transport~ - "))                  # REW
    c.append(press(44, "transport~ + "))                  # FF
    c.append(toggle(46, "metronome~enabled"))             # CYCLE
    return c


# SMC-PAD: Die Regler zaehlen nach dem Einschalten ab 0, beim ersten Dreh springt der Wert also nach unten.
# Deshalb nur Effekte, bei denen das nicht stoert. Beide Reglerbaenke (CC 30-37 und 38-45) tun dasselbe.
SMC_KNOBS = ["send_drums~amount", "transport~swing", "bass~q", "fx_keys~delay~amount",
             "fx_keys~mix0", "fx_lead~mix0", "lead~detune", "pad~detune"]


def smc_connections():
    c = [slider(30 + bank + i, path) for bank in (0, 8) for i, path in enumerate(SMC_KNOBS)]
    c += [press(25, "bankscript~a"), press(26, "bankscript~b"), press(29, "bankscript~c")]  # < > REC: tools/banks_script.py
    c += [press(27, "bankscript~d"), press(28, "transport~play/pause")]  # PLAY: Pads umschalten, PAUSE
    return c


# Diese Tasten wertet tools/banks_script.py aus, hier steht nur ihre Beschriftung fuer tools/layout.py
SCRIPT_BUTTONS = {60: "Loop löschen", 61: "Bank zurück", 62: "Bank vor", 45: "Loop in Bank", 36: "Pads für REC",
                  37: "Bank 1", 38: "Bank 2", 69: "Bank 3", 70: "Bank 4"}


def key_connections():
    c = [slider(70 + i, TONE[t]) for i, t in enumerate(TRACKS)]
    c.append(slider(74, "fx_keys~mix0"))                  # Regler 5: Delay Keys
    c.append(slider(75, "fx_lead~mix0"))                  # Regler 6: Delay Lead
    c.append(slider(76, "lead~q"))                        # Regler 7: Resonanz Lead
    c.append(slider(77, "pad~envA"))                      # Regler 8: Attack Flaeche
    return c


def modules():
    m = [
        {"type": "transport", "name": "transport", "position": [14, 95]},
        {"type": "scale", "name": "scale", "position": [158, 95]},
        {"type": "midicontroller", "name": "tasten", "position": [20, 260], "devicein": MPK,
         "deviceout": "", "channelfilter": 1, "target": "instrument", "connections": key_connections(),
         "start_minimized": True},
        {"type": "midicontroller", "name": "pads", "position": [20, 700], "devicein": MPK,
         "deviceout": "", "channelfilter": 10, "noteoffset": -36, "target": "loop_drums", "connections": [],
         "start_minimized": True},
        {"type": "midicontroller", "name": "smcpad", "position": [20, 760], "devicein": SMC,
         "deviceout": "", "channelfilter": 10, "noteoffset": -36, "target": "smcwahl", "connections": [],
         "start_minimized": True},
        # Weiche fuer die SMC-Pads: 0 = Drums, 1 = Loop-Plaetze (das zweite Ziel setzt tools/banks_script.py)
        {"type": "noterouter", "name": "smcwahl", "position": [20, 880], "num_items": 2, "radiobuttonmode": True,
         "target": "loop_drums"},
        {"type": "midicontroller", "name": "smcregler", "position": [20, 820], "devicein": SMC,
         "deviceout": "", "channelfilter": 1, "connections": smc_connections(), "start_minimized": True},
        {"type": "midicontroller", "name": "mixer", "position": [20, 1000], "devicein": NANO_IN,
         "deviceout": NANO_OUT, "outchannel": 1, "connections": nano_connections(), "start_minimized": True},
        {"type": "noterouter", "name": "instrument", "position": [20, 330], "num_items": 4,
         "radiobuttonmode": True},
        {"type": "metronome", "name": "metronome", "position": [330, 95], "target": "fx_master"},
    ]
    for i, t in enumerate(TRACKS):
        y = 220 + i * 215
        m += [
            {"type": "notelooper", "name": f"loop_{t}", "position": [180, y], "target": t},
            {"type": SYNTH_TYPE[t], "name": t, "position": [580, y], "target": f"fx_{t}"},
            {"type": "effectchain", "name": f"fx_{t}", "position": [900, y], "target": f"send_{t}",
             "effects": [{"type": "delay", "name": "delay"}] if t in ("keys", "lead") else []},
            {"type": "send", "name": f"send_{t}", "position": [1120, y], "target": "fx_master",
             "target2": "fx_reverb"},
        ]
    m += [
        {"type": "notelooper", "name": "loop_drums", "position": [180, 1100], "target": "drumkit"},
        {"type": "drumsequencer", "name": "beat", "position": [180, 1290], "target": "beat_volume",
         "gridrows": 8},
        {"type": "velocityscaler", "name": "beat_volume", "position": [470, 1290], "target": "drumkit"},
        {"type": "drumplayer", "name": "drumkit", "position": [600, 1100], "target": "fx_drums"},
        {"type": "effectchain", "name": "fx_drums", "position": [920, 1100], "target": "send_drums",
         "effects": []},
        {"type": "send", "name": "send_drums", "position": [1120, 1100], "target": "fx_master",
         "target2": "fx_reverb"},
        {"type": "effectchain", "name": "fx_reverb", "position": [1280, 220], "target": "fx_master",
         "effects": [{"type": "freeverb", "name": "freeverb"}]},
        {"type": "effectchain", "name": "fx_master", "position": [1280, 500], "target": "pegel",
         "effects": []},
        {"type": "audiometer", "name": "pegel", "position": [1280, 700], "target": "splitter"},
        {"type": "splitter", "name": "splitter", "position": [1300, 800], "target": "output 1",
         "target2": "output 2"},
        {"type": "output", "name": "output 1", "position": [1280, 880], "channels": 0},
        {"type": "output", "name": "output 2", "position": [1370, 880], "channels": 1},
    ]
    return m


# Drumkit: Pad-Nummer (Bank A = 0-7, Bank B = 8-15) -> Sample aus dem mitgelieferten 808-Kit
KIT = ["Kick/Kick [argo]", "Snare/Snare [antidote]", "HatClosed/HH [short]", "HatOpen/OH [metro]",
       "Clap/Clap [team]", "Perc/Perc [classic]", "Kick/Kick [moon]", "FX/FX [808 bill]",
       "Snare/Snare [roll]", "Clap/Clap [money]", "HatClosed/HH [digital]", "HatOpen/OH [retro]",
       "Perc/Perc [dragon]", "Perc/Perc [z]", "FX/FX [signal]", "FX/FX [glock]"]


# Startwerte: Modul -> Bedienelement -> Wert (osc 2 = Dreieck, 3 = Saegezahn; interval 13 = punktierte Achtel)
SOUNDS = {
    "transport": {"tempo": 90, "swing": 0.5},
    "metronome": {"enabled": 0, "vol": 0.6},
    "bass": {"osc": 3, "vol": 0.35, "fmax": 900, "fmin": 80, "q": 1.5, "envA": 3, "envD": 200, "envS": 0.7, "envR": 80},
    "keys": {"vol": 0.35, "harmratio": 2, "mod": 2.5, "adsroscA": 2, "adsroscD": 700, "adsroscS": 0.25, "adsroscR": 250},
    "lead": {"osc": 3, "vol": 0.22, "unison": 3, "detune": 0.008, "fmax": 3500, "fmin": 300, "envA": 5, "envD": 250, "envS": 0.6, "envR": 150},
    "pad": {"osc": 2, "vol": 0.25, "unison": 4, "detune": 0.01, "fmax": 2500, "fmin": 400, "envA": 350, "envD": 400, "envS": 0.8, "envR": 800},
    "fx_keys": {"mix0": 0.15}, "fx_lead": {"mix0": 0.25},
    "fx_keys~delay": {"interval": 13, "amount": 0.4}, "fx_lead~delay": {"interval": 13, "amount": 0.45},
    "fx_reverb~freeverb": {"dry": 0, "wet": 0.6, "room size": 0.75},
    "send_bass": {"amount": 0}, "send_keys": {"amount": 0.25}, "send_lead": {"amount": 0.25},
    "send_pad": {"amount": 0.4}, "send_drums": {"amount": 0.05},
    "instrument": {"route": 1}, "smcwahl": {"route": 1},
    "beat": {"enabled": 0}, "beat_volume": {"scale": 1},
}
for t in LOOPS:
    SOUNDS["loop_" + t] = {"num bars": 2, "write": 0, "del/mute": 0}
for f in LOOPS + ["reverb", "master"]:
    SOUNDS.setdefault("fx_" + f, {})["volume"] = 1
