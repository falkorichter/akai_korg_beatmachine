# Achtung: keine mehrzeiligen Ausdruecke, Bespoke fuegt vor jeder Zeile eigenen Code ein.
# Laeuft einmalig in Bespoke waehrend `tools/build.py`: setzt Klaenge, Pegel und den Start-Beat.
import module
import drumsequencer
import json
import os

OUT = os.path.join(os.environ["BESPOKE_DATA_DIR"], "setup_result.json")

VALUES = json.loads(VALUES_JSON)  # VALUES_JSON setzt build.py aus mapping.SOUNDS davor

result = {"missing": [], "values": {}}
router = module.get("instrument")
for i, t in enumerate(["bass", "keys", "lead", "pad"]):
    router.set_target(i + 1, "loop_" + t)
result["router"] = router.get_targets()

for name, controls in VALUES.items():
    m = module.get(name)
    if m is None:
        result["missing"].append(name)
        continue
    for control, value in controls.items():
        module.module.set(m, control, value)

beat = drumsequencer.get("beat")
for step in range(16):
    beat.set(step, 0, 127 if step in (0, 7, 10) else 0)
    beat.set(step, 1, 127 if step in (4, 12) else 0)
    beat.set(step, 2, 90 if step % 2 == 0 else 0)
    beat.set(step, 3, 80 if step == 14 else 0)

# Kontrolle und Speichern erst, nachdem alles uebernommen ist.
# Mit "autosave" legt Bespoke vor jedem neuen Modul einen Savestate an; genau den holt build.py ab.
def finish():
    for name, controls in VALUES.items():
        for control, value in controls.items():
            result["values"][name + "~" + control] = [value, me.get(name + "~" + control)]
    result["steps"] = [beat.get(step, 0) for step in range(16)]
    module.create("comment", 1500, 100)
    with open(OUT, "w") as f:
        json.dump(result, f)

me.schedule_call(0.5, "finish()")
