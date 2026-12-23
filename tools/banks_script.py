# Loop-Baenke, laeuft als Modul "bankscript" dauerhaft in Bespoke. Nach Aenderungen fragt Bespoke einmal nach Vertrauen.
# Achtung: keine mehrzeiligen Ausdruecke, Bespoke fuegt vor jeder Zeile eigenen Code ein.
# MARKER </> waehlt die Bank und laedt sie, REC speichert den Loop des aktuellen Instruments, MARKER SET loescht ihn.
import module
import grid
import midicontroller
import bespoke
from time import monotonic

NAMES = ["bass", "keys", "lead", "pad", "drums"]
BANK_BUTTONS = [37, 38, 69, 70]  # S6, S7, R6, R7: LED zeigt die Bank, Druck waehlt sie direkt
loops = [module.get("loop_" + n) for n in NAMES]
view = grid.get("banken")
mixer = midicontroller.get("mixer")
# Bespoke ersetzt nur "me" mit Punkt dahinter, auch in Texten: daraus den echten Namen des Moduls holen
SELF = globals()["me.".rstrip(".")]
mixer.add_script_listener(SELF)
view.add_listener(SELF)
view.set_grid(4, 5)
view.set_color(1, 0.15, 0.3, 0.6)
view.set_color(2, 0.1, 0.55, 0.25)
view.set_color(3, 1, 0.8, 0.1)
view.set_color(4, 0.2, 0.8, 0.6)
smcwahl = module.get("smcwahl")
smcwahl.set_target(1, "loop_drums")
smcwahl.set_target(2, "bankscript")
for r in range(5):
    view.set_label(r, NAMES[r])

# Die Kaestchen speichern mit dem Song, was belegt ist: Wert = Taktzahl / 8, 0 = leer
bars = [[round(view.get(c, r) * 8) for c in range(4)] for r in range(5)]
state = {"bank": 0, "drums": False}
# Farben: 1 aktuelle Bank, leer; 2 belegt; 3 geladen; 4 aktuelle Bank, belegt, aber nicht geladen
colors = [[view.get_cell_color(c, r) for c in range(4)] for r in range(5)]
loaded = [row.index(3) if 3 in row else -1 for row in colors]
for c in range(4):
    if all(row[c] == 3 for row in colors):
        state["bank"] = c
for c in range(4):
    if any(row[c] in (1, 4) for row in colors):
        state["bank"] = c
held = {}

def current():
    return 4 if state["drums"] else int(me.get("instrument~route"))

def refresh():
    for r in range(5):
        for c in range(4):
            here = c == state["bank"]
            view.set(c, r, bars[r][c] / 8)
            view.set_cell_color(c, r, (3 if loaded[r] == c else 4 if here else 2) if bars[r][c] else (1 if here else -1))
    for c in range(4):
        mixer.send_cc(BANK_BUTTONS[c], 127 if c == state["bank"] else 0)
    mixer.send_cc(36, 127 if state["drums"] else 0)
    mixer.send_cc(45, 127 if bars[current()][state["bank"]] else 0)
    # Fensterkoordinaten: bleibt beim Zoomen und Verschieben stehen
    pads = "LOOPS" if me.get("smcwahl~route") > 0.5 else "DRUMS"
    bespoke.set_background_text("BANK " + str(state["bank"] + 1) + "  REC: " + NAMES[current()] + "  SMC: " + pads, 36, 930, 130, 1, 0.8, 0.1)

def load_slot(r, bank):
    if bars[r][bank]:
        loops[r].set("num bars", bars[r][bank])
        loops[r].set("load" + str(bank), 1)
        loaded[r] = bank

def store_slot(r, bank):
    loops[r].set("store" + str(bank), 1)
    bars[r][bank] = round(loops[r].get("num bars"))
    loaded[r] = bank
    refresh()
    view.highlight_cell(bank, r, 0, 0.25, 0)

def select(bank):
    state["bank"] = bank
    for r in range(5):
        load_slot(r, bank)
    refresh()

def store():
    store_slot(current(), state["bank"])

# SMC-Pads als Loop-Plaetze, angeordnet wie das Raster: oben Bass, dann Keys, Lead, Flaeche; links Bank 1.
# Antippen laedt, 0,6 Sekunden halten speichert (das loest poll aus).
def on_note(pitch, velocity):
    pad = int(pitch)
    if pad < 0 or pad > 15:
        return
    if velocity > 0:
        held[pad] = monotonic()
    if velocity == 0 and pad in held:
        del held[pad]
        load_slot(3 - pad // 4, pad % 4)
        refresh()

def on_grid_button(col, row, velocity):
    if velocity > 0:
        select(int(col))
    refresh()

def on_midi(messageType, control, value, channel):
    if messageType != midicontroller.midicontroller.Control or value == 0:
        return
    if control in (61, 62):
        select((state["bank"] + (1 if control == 62 else -1)) % 4)
    if control in BANK_BUTTONS:
        select(BANK_BUTTONS.index(control))
    if control == 45:
        store()
    if control == 60:
        loops[current()].set("clear", 1)
    if control in (32, 33, 34, 35, 36):
        state["drums"] = control == 36
        me.schedule_call(0.02, "refresh()")

# <, >, REC und PLAY am SMC-PAD setzen die Regler a bis d dieses Moduls. Seine CC-Nummern ueberschneiden sich mit dem
# nanoKONTROL2, on_midi koennte die Geraete nicht unterscheiden.
def poll():
    if me.get("bankscript~a") > 0.5:
        me.set("bankscript~a", 0)
        select((state["bank"] - 1) % 4)
    if me.get("bankscript~b") > 0.5:
        me.set("bankscript~b", 0)
        select((state["bank"] + 1) % 4)
    if me.get("bankscript~c") > 0.5:
        me.set("bankscript~c", 0)
        store()
    if me.get("bankscript~d") > 0.5:
        me.set("bankscript~d", 0)
        smcwahl.set("route", 0 if me.get("smcwahl~route") > 0.5 else 1)
        held.clear()
        refresh()
    for pad in list(held):
        if monotonic() - held[pad] > 0.6:
            del held[pad]
            store_slot(3 - pad // 4, pad % 4)
    me.schedule_call(0.02, "poll()")

refresh()
poll()
