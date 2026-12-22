# Beatmachine

Loop-Station für Akai MPK mini 3 und Korg nanoKONTROL2 auf Basis von [Bespoke Synth](https://www.bespokesynth.com).
Vier Instrumente und ein Drumkit, jeweils mit eigenem Looper, dazu ein Step-Sequencer. Warum Bespoke: [docs/recherche.md](docs/recherche.md).

## Start

```bash
brew install --cask bespoke
```

```bash
./start.command
```

Jeder Start legt einen neuen Song in `songs/` an, gespeichert wird mit Cmd+S. Einen alten Song öffnet `./start.command songs/NAME.bsk`.
Hörbeispiel: [examples/jam.mp3](examples/jam.mp3).

**Beim ersten Start** pausiert Bespoke und fragt, ob du dem Skript für die Loop-Bänke vertraust ([tools/banks_script.py](tools/banks_script.py)). Modul `bankscript` aufklappen (Dreieck in der Titelzeile) und „yes, I trust this script“ klicken. Das gilt dann für alle Songs.

**Lautsprecher wechseln:** Bespoke beenden, Ausgang im Ton-Menü von macOS wählen, `./start.command` neu starten. Die Abtastrate stellt das Skript passend ein.
Ohne macOS umzustellen: `AUDIO_OUT=EDIFIER ./start.command` (ein Teil des Namens genügt).

## Erster Beat

1. **M6** drücken: Der Start-Beat läuft.
2. **S1–S4** wählt das Instrument für die Tasten: Bass, Keys, Lead, Fläche. Beim Start sind Keys aktiv.
3. **R2** drücken, zwei Takte spielen, **R2** wieder drücken: Die Melodie läuft im Kreis. Ohne Ausschalten nimmst du weiter darüber auf.
4. Mit **R5** nimmst du genauso die Pads auf.

## nanoKONTROL2

| Kanal | 1 Bass | 2 Keys | 3 Lead | 4 Fläche | 5 Pads | 6 Beat | 7 Hall | 8 Gesamt |
|---|---|---|---|---|---|---|---|---|
| Fader | Lautstärke | Lautstärke | Lautstärke | Lautstärke | alle Drums | Anschlag Beat | Hall-Lautstärke | Gesamtlautstärke |
| Regler | Hall | Hall | Hall | Hall | Hall | Swing | Raumgröße | – |
| S | Instrument wählen | Instrument wählen | Instrument wählen | Instrument wählen | Pads für REC wählen | Bank 1 | Bank 2 | Loops 1 Takt |
| M | Loop stumm | Loop stumm | Loop stumm | Loop stumm | Loop stumm | Beat an/aus | – | Loops 2 Takte |
| R | Loop aufnehmen | Loop aufnehmen | Loop aufnehmen | Loop aufnehmen | Loop aufnehmen | Bank 3 | Bank 4 | Loops 4 Takte |

- Fader in der Mitte bedeutet normale Lautstärke.
- **Loop löschen:** MARKER SET löscht den Loop des gewählten Instruments (S1–S5). TRACK ◀ = immer Bass, TRACK ▶ = immer Keys.
- **R und M gleichzeitig an** radiert die Stellen, über die der Loop gerade läuft.
- **PLAY** pausiert und startet, **STOP** springt an den Anfang, **◀◀ / ▶▶** ändert das Tempo, **CYCLE** schaltet das Metronom.
- Loop-Länge vor der Aufnahme wählen, ein vorhandener Loop wird sonst gestaucht oder gedehnt.

### Loop-Bänke

Jedes Instrument hat vier Speicherplätze für Loops.

- **REC** speichert den Loop des gewählten Instruments in die aktuelle Bank. Für die Pads vorher **S5** drücken.
- **MARKER ◀ / ▶** wechselt die Bank und lädt sie für alle Instrumente, samt Loop-Länge. **S6, S7, R6, R7** springen direkt zu Bank 1–4.
- Ist ein Platz leer, läuft der bisherige Loop weiter. Ist er belegt, ersetzt er den laufenden Loop: vorher mit REC sichern.
- **Anzeige:** Oben im Fenster steht die Bank und was REC speichert. Im Raster `banken` ist die aktuelle Spalte blau (leer) oder gelb (belegt), andere belegte Plätze sind grün. Am Controller leuchtet die Taste der Bank, und **REC** leuchtet, wenn der Platz schon belegt ist.
- Die Bänke werden mit Cmd+S im Song gespeichert.

Ältere Songs umrüsten (schreibt eine Kopie `SONG_banks.bsk`): `python3 tools/banks.py SONG.bsk`

### LEDs

- **R** leuchtet, solange der Loop aufnimmt. **M1–M5** leuchten, wenn der Loop stumm ist, **M6**, wenn der Beat läuft.
- **S1–S4** zeigt das gewählte Instrument, **CYCLE** das Metronom.

Dafür steht der LED-Modus im Gerät auf „extern“. Ohne Bespoke bleiben die LEDs dadurch dunkel.

```bash
swift tools/nano_led.swift status
```

Zurück zum Originalzustand (Sicherung vom 22.12.2026):

```bash
swift tools/nano_led.swift restore config/nanokontrol2_original.syx.txt
```

## MPK mini 3

Programm „MPC“ verwenden (PROG SELECT halten, Pad 1).

| Regler | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Wirkung | Filter Bass | Klang Keys | Filter Lead | Filter Fläche | Delay Keys | Delay Lead | Resonanz Lead | Einschwingen Fläche |

Pads Bank A: Kick, Snare, Hi-Hat zu, Hi-Hat offen, Clap, Perc, Kick 2, FX. Bank B: acht weitere Sounds.
Das Beat-Muster setzt du mit der Maus im Modul `beat`.

## Anpassen

- [tools/mapping.py](tools/mapping.py): Belegung, Klänge, Drumkit, Verkabelung
- `python3 tools/build.py` erzeugt daraus [config/beatmachine.bsk](config/beatmachine.bsk)
- `python3 tests/test_setup.py` spielt alles mit virtuellen Controllern durch
