"""Hilfen fuer Build und Test: isolierte Bespoke-Instanz, .bsk-Format, virtuelles MIDI."""
import hashlib, json, os, shutil, struct, subprocess, tempfile, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = Path("/Applications/BespokeSynth.app/Contents")
FACTORY = APP / "Resources/resource/userdata_original"
REV = 426  # ModularSynth::kSaveStateRev in 1.3.0
SEP = b"ryanchallinor"  # Trenner zwischen Modulen im Savestate
# Fester Ausgang, damit Build und Test nicht vom gerade verbundenen Kopfhoerer abhaengen
# (als Einstellung geschrieben, denn "-o" ueberschreibt nur Eintraege, die in userprefs.json schon stehen)
AUDIO = {"audio_output_device": os.environ.get("BEATMACHINE_AUDIO", "MacBook Pro Speakers"), "samplerate": 48000,
         "audio_input_device": "none"}


def empty_bsk(layout):
    raw = json.dumps(layout).encode()
    return struct.pack("<Q", len(raw)) + raw + struct.pack("<ii", REV, 0) * 2


def read_bsk(data):
    n = struct.unpack_from("<Q", data)[0]
    return json.loads(data[8:8 + n]), data[8 + n:]


def write_bsk(layout, state):
    raw = json.dumps(layout, indent=1).encode()
    return struct.pack("<Q", len(raw)) + raw + state


def _str(text):
    raw = text.encode()
    return struct.pack("<Q", len(raw)) + raw


def add_script(data, code, name="setup", position=(1500, 200)):
    """Haengt ein Skriptmodul an, das Bespoke beim Laden ausfuehrt."""
    layout, state = read_bsk(data)
    layout["modules"].append({"type": "script", "name": name, "position": list(position), "start_minimized": True})
    chunk = (_str(name) + struct.pack("<ii", 2, 0)            # Modul-Version, zusaetzliche Ausgaenge
             + struct.pack("<ii?ffi", 2, 3, False, 0, 0, 1)      # Version, Basis-Version, Pin, 1 Bedienelement
             + _str("code") + struct.pack("<fi", 0, 0) + _str(code) + b"controlseparator"
             + struct.pack("<iiff", 0, 0, 500, 300))             # Kinder, Kabel, Groesse
    return write_bsk(layout, insert_chunk(state, chunk))


def remove_modules(data, drop):
    layout, state = read_bsk(data)
    layout["modules"] = [m for m in layout["modules"] if m["name"] not in drop]
    rev, count = struct.unpack_from("<ii", state)
    chunks = state[8:].split(SEP)
    name = lambda c: c[8:8 + struct.unpack_from("<Q", c)[0]].decode()
    keep = [c for c in chunks[:count] if name(c) not in drop]
    assert count - len(keep) == len(drop), (count, len(keep), drop)
    return write_bsk(layout, struct.pack("<ii", rev, len(keep)) + SEP.join(keep + chunks[count:]))


def module_chunks(state):
    count = struct.unpack_from("<ii", state)[1]
    return {c[8:8 + struct.unpack_from("<Q", c)[0]].decode(): c for c in state[8:].split(SEP)[:count]}


def insert_chunk(state, chunk):
    rev, count = struct.unpack_from("<ii", state)
    chunks = state[8:].split(SEP)
    chunks.insert(count, chunk)
    return struct.pack("<ii", rev, count + 1) + SEP.join(chunks)


def start_midi(folder, sources):
    binary = folder / "midi_source"
    subprocess.run(["swiftc", str(ROOT / "tools/midi_source.swift"), "-o", str(binary)], check=True)
    for attempt in range(3):  # CoreMIDI lehnt neue Quellen gelegentlich voruebergehend ab
        p = subprocess.Popen([str(binary), *sources], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        if p.stdout.readline().strip() == "ready":
            return p
        time.sleep(1)
    raise SystemExit("Virtuelle MIDI-Quellen lassen sich nicht anlegen")


class Session:
    def __init__(self, bsk, code, sources=(), drums=None, layouts=None, trusted=()):
        self.dir = Path(tempfile.mkdtemp(prefix="beatmachine-"))
        shutil.copytree(FACTORY, self.dir, dirs_exist_ok=True)
        # Unser eigenes Skript nur in dieser Wegwerf-Umgebung freigeben, nicht in ~/Documents/BespokeSynth
        (self.dir / "internal").mkdir(exist_ok=True)
        (self.dir / "internal/trusted_python_scripts").write_text(
            "".join("\n" + hashlib.sha256(c.encode()).hexdigest() for c in (code, *trusted)))
        if drums:
            drums(self.dir / "drums")
        for name, layout in (layouts or {}).items():
            (self.dir / f"controllers/{name}.json").write_text(json.dumps(layout))
        self.bsk = self.dir / "session.bsk"
        self.bsk.write_bytes(add_script(bsk, code))
        self.midi = start_midi(self.dir, sources) if sources else None
        self.leds = {}  # CC -> letzter an das virtuelle nanoKONTROL2 gesendeter Wert
        if self.midi:
            threading.Thread(target=self._listen, daemon=True).start()
        self.log = open(self.dir / "stdout.log", "w")
        prefs = json.loads((self.dir / "userprefs.json").read_text()) if (self.dir / "userprefs.json").exists() else {}
        prefs.update({"autosave": True, **AUDIO})
        (self.dir / "userprefs.json").write_text(json.dumps(prefs))
        self.app = subprocess.Popen([str(APP / "MacOS/BespokeSynth"), str(self.bsk)], stdout=self.log, stderr=self.log,
                                    env={**os.environ, "BESPOKE_DATA_DIR": str(self.dir)})

    def _listen(self):
        for line in self.midi.stdout:
            data = [int(x) for x in line.split()[1:]]
            for i in range(0, len(data) - 2, 3):  # Bespoke sendet hier nur 3-Byte-CCs
                if data[i] & 0xF0 == 0xB0:
                    self.leds[data[i + 1]] = data[i + 2]

    def send(self, source, *data):
        self.midi.stdin.write(" ".join(map(str, (source, *data))) + "\n")
        self.midi.stdin.flush()

    def cc(self, source, cc, value=127, channel=1):
        self.send(source, 0xB0 + channel - 1, cc, value)

    def wait(self, path, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            if self.app.poll() is not None:
                raise SystemExit(f"Bespoke beendet ({self.app.returncode}), Log: {self.log.name}")
            hits = sorted(self.dir.glob(path))
            if hits:
                time.sleep(0.4)
                return hits[-1]
            time.sleep(0.2)
        raise SystemExit(f"Timeout: {path} fehlt, Log: {self.log.name}")

    def close(self):
        for p in filter(None, (self.app, self.midi)):
            p.terminate()
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
        self.log.close()
