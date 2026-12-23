#!/bin/zsh
# Startet die Beatmachine auf dem in macOS gewaehlten Tonausgang. Ohne Argument beginnt ein neuer Song
# auf Basis der Vorlage, mit Argument wird ein gespeicherter geoeffnet: ./start.command songs/mein_song.bsk
# Anderer Ausgang (Teil des Namens genuegt): AUDIO_OUT=EDIFIER ./start.command
cd "${0:A:h}" || exit 1
APP=/Applications/BespokeSynth.app/Contents/MacOS/BespokeSynth
[[ -x $APP ]] || { echo "Bespoke fehlt: brew install --cask bespoke"; exit 1; }
# Bespoke startet nicht, wenn die Abtastrate nicht zum Geraet passt, deshalb beides aus macOS lesen
AUDIO=$(system_profiler SPAudioDataType -json | python3 -c '
import json, sys
want = sys.argv[1].lower()
devices = [d for g in json.load(sys.stdin)["SPAudioDataType"] for d in g["_items"] if d.get("coreaudio_device_output")]
hits = [d for d in devices if (want in d["_name"].lower() if want else "coreaudio_default_audio_output_device" in d)]
if not hits:
    sys.exit("Tonausgang nicht gefunden. Vorhanden: " + ", ".join(d["_name"] for d in devices))
print(hits[0]["_name"], int(hits[0]["coreaudio_device_srate"]), sep="\t")
' "$AUDIO_OUT") || exit 1
OUT=${AUDIO%$'\t'*} RATE=${AUDIO_RATE:-${AUDIO#*$'\t'}}
# "-o" wirkt nur auf Eintraege, die es in den Einstellungen schon gibt: fehlende ergaenzen, vorhandene bleiben
python3 - "${BESPOKE_DATA_DIR:-$HOME/Documents/BespokeSynth}/userprefs.json" <<'PY' || exit 1
import json, os, sys
path = sys.argv[1]
prefs = json.load(open(path)) if os.path.exists(path) else {}
new = {k: v for k, v in {"audio_output_device": "auto", "samplerate": 48000, "audio_input_device": "none"}.items() if k not in prefs}
if new:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump({**prefs, **new}, open(path, "w"), indent=3)
PY
if [[ -n $1 ]]; then
  SONG=${1:A}
  [[ -f $SONG ]] || { echo "Song nicht gefunden: $SONG"; exit 1; }
  python3 tools/devices.py "$SONG"
else
  mkdir -p songs
  SONG=$PWD/songs/beat_$(date +%Y-%m-%d_%H-%M-%S).bsk
  cp config/beatmachine.bsk "$SONG"
fi
echo "Song: $SONG"
echo "Ton:  $OUT ($RATE Hz)"
exec "$APP" -o audio_output_device "$OUT" -o samplerate "$RATE" "$SONG"
