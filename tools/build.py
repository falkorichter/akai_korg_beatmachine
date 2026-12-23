#!/usr/bin/env python3
"""Erzeugt config/beatmachine.bsk aus tools/mapping.py und tools/setup_script.py."""
import json, shutil
import bespoke as b
import banks
import devices
import layout
import mapping


def kit(drums):
    dirs = []
    for i, name in enumerate(mapping.KIT):
        d = drums / f"beatmachine/{i:02d}"
        d.mkdir(parents=True)
        shutil.copy(drums / f"808kit/{name}.wav", d)
        dirs.append(f"beatmachine/{i:02d}")
    (drums / "drums.json").write_text(json.dumps({"directories": dirs}))


def add_connections(data):
    """Bespoke laedt Belegungen nur mit Modulzustand, deshalb erst in den fertigen Savestate eintragen."""
    layout, state = b.read_bsk(data)
    wanted = {m["name"]: m["connections"] for m in mapping.modules() if m["type"] == "midicontroller"}
    for m in layout["modules"]:
        if m["name"] in wanted:
            grids = [c for c in m.get("connections") or [] if "grid_index" in c]
            m["connections"] = wanted.pop(m["name"]) + grids
    assert not wanted, wanted
    return b.write_bsk(layout, state)


def main():
    code = f"VALUES_JSON = {json.dumps(mapping.SOUNDS)!r}\n" + (b.ROOT / "tools/setup_script.py").read_text()
    s = b.Session(b.empty_bsk({"modules": mapping.modules()}), code, drums=kit)
    try:
        s.wait("setup_result.json")
        saved = s.wait("savestate/autosave/*.bsk")
        result = json.loads((s.dir / "setup_result.json").read_text())
        data = saved.read_bytes()
    finally:
        s.close()
    bad = {k: v for k, v in result["values"].items() if abs(v[0] - v[1]) > 0.01 * max(1, abs(v[0]))}
    print("fehlende Module:", result["missing"], "| abweichende Werte:", bad, "| Router:", result["router"], "| Kick:", result["steps"])
    if result["missing"] or bad or len(result["router"]) != 4:
        raise SystemExit("Build fehlgeschlagen")
    out = b.ROOT / "config/beatmachine.bsk"
    out.write_bytes(devices.fix_devices(banks.add_banks(add_connections(b.remove_modules(data, {"setup"}))))[0])
    print("geschrieben:", out, out.stat().st_size // 1024, "KB")
    layout.write()
    shutil.rmtree(s.dir)


if __name__ == "__main__":
    main()
