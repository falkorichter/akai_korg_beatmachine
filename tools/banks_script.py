# Loop-Baenke, laeuft als Modul "bankscript" dauerhaft in Bespoke. Nach Aenderungen fragt Bespoke einmal nach Vertrauen.
# Achtung: keine mehrzeiligen Ausdruecke, Bespoke fuegt vor jeder Zeile eigenen Code ein.
# MARKER </> waehlt die Bank und laedt sie, REC speichert den Loop des aktuellen Instruments, MARKER SET loescht ihn.
import module
import grid
import midicontroller
import bespoke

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
for r in range(5):
    view.set_label(r, NAMES[r])

# Die Kaestchen speichern mit dem Song, was belegt ist: Wert = Taktzahl / 8, 0 = leer
bars = [[round(view.get(c, r) * 8) for c in range(4)] for r in range(5)]
state = {"bank": 0, "drums": False}
for c in range(4):
    if view.get_cell_color(c, 0) in (1, 3):
        state["bank"] = c

def current():
    return 4 if state["drums"] else int(me.get("instrument~route"))

def refresh():
    for r in range(5):
        for c in range(4):
            here = c == state["bank"]
            view.set(c, r, bars[r][c] / 8)
            view.set_cell_color(c, r, (3 if here else 2) if bars[r][c] else (1 if here else -1))
    for c in range(4):
        mixer.send_cc(BANK_BUTTONS[c], 127 if c == state["bank"] else 0)
    mixer.send_cc(36, 127 if state["drums"] else 0)
    mixer.send_cc(45, 127 if bars[current()][state["bank"]] else 0)
    # Fensterkoordinaten: bleibt beim Zoomen und Verschieben stehen
    bespoke.set_background_text("BANK " + str(state["bank"] + 1) + "  REC: " + NAMES[current()], 36, 930, 130, 1, 0.8, 0.1)

def select(bank):
    state["bank"] = bank
    for r in range(5):
        if bars[r][bank]:
            loops[r].set("num bars", bars[r][bank])
            loops[r].set("load" + str(bank), 1)
    refresh()

def store():
    r = current()
    loops[r].set("store" + str(state["bank"]), 1)
    bars[r][state["bank"]] = round(loops[r].get("num bars"))
    refresh()
    view.highlight_cell(state["bank"], r, 0, 0.25, 0)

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

refresh()
