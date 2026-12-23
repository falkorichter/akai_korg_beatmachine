# Beatmachine

Loop-Station für Akai MPK mini 3, Korg nanoKONTROL2 und (optional) M-VAVE SMC-PAD auf Basis von [Bespoke Synth](https://www.bespokesynth.com).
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

**Beim ersten Start** pausiert Bespoke und fragt, ob du dem Skript für die Loop-Bänke vertraust ([tools/banks_script.py](tools/banks_script.py)). Modul `bankscript` aufklappen (Dreieck in der Titelzeile) und „yes, I trust this script“ klicken. Das gilt dann für alle Songs, bis sich das Skript ändert.

**Lautsprecher wechseln:** Bespoke beenden, Ausgang im Ton-Menü von macOS wählen, `./start.command` neu starten. Die Abtastrate stellt das Skript passend ein.
Ohne macOS umzustellen: `AUDIO_OUT=EDIFIER ./start.command` (ein Teil des Namens genügt).

## Erster Beat

1. **M6** drücken: Der Start-Beat läuft.
2. **S1–S4** wählt das Instrument für die Tasten: Bass, Keys, Lead, Fläche. Beim Start sind Keys aktiv.
3. **R2** drücken, zwei Takte spielen, **R2** wieder drücken: Die Melodie läuft im Kreis. Ohne Ausschalten nimmst du weiter darüber auf.
4. Mit **R5** nimmst du genauso die Pads auf.

## Belegung

Die Bilder entstehen aus [tools/mapping.py](tools/mapping.py) und werden bei jedem Build erneuert. Im Terminal: `python3 tools/layout.py`.
Ein Strich bedeutet: nicht belegt.

<!-- belegung:start (erzeugt von tools/layout.py) -->

### nanoKONTROL2

Mischpult und Loop-Steuerung.

```text
Linke Seite:
+---------+---------+
| TRACK < | TRACK > |
|   Bass  |   Keys  |
| löschen | löschen |
+---------+---------+
+---------+---------+---------+---------+
|  CYCLE  |   SET   | MARKER< | MARKER> |
| Metronom|   Loop  |   Bank  | Bank vor|
|         | löschen |  zurück |         |
+---------+---------+---------+---------+
+---------+---------+---------+---------+---------+
|    <<   |    >>   |   STOP  |   PLAY  |   REC   |
| Tempo - | Tempo + |   Zum   | Pause / | Loop in |
|         |         |  Anfang |  weiter |   Bank  |
+---------+---------+---------+---------+---------+

Rechte Seite, Kanal 1-8 (Regler oben, S/M/R links neben dem Fader):
+-----------+-----------+-----------+-----------+-----------+-----------+-----------+-----------+
|  Regler 1 |  Regler 2 |  Regler 3 |  Regler 4 |  Regler 5 |  Regler 6 |  Regler 7 |  Regler 8 |
| Hall Bass | Hall Keys | Hall Lead |    Hall   | Hall Pads |   Swing   | Raumgröße |     -     |
|           |           |           |   Fläche  |           |           |           |           |
+-----------+-----------+-----------+-----------+-----------+-----------+-----------+-----------+
|    S 1    |    S 2    |    S 3    |    S 4    |    S 5    |    S 6    |    S 7    |    S 8    |
|    Bass   |    Keys   |    Lead   |   Fläche  |  Pads für |   Bank 1  |   Bank 2  |  Loops 1  |
|  spielen  |  spielen  |  spielen  |  spielen  |    REC    |           |           |    Takt   |
+-----------+-----------+-----------+-----------+-----------+-----------+-----------+-----------+
|    M 1    |    M 2    |    M 3    |    M 4    |    M 5    |    M 6    |    M 7    |    M 8    |
| Bass stumm| Keys stumm| Lead stumm|   Fläche  | Pads stumm|    Beat   |     -     |  Loops 2  |
|           |           |           |   stumm   |           |   an/aus  |           |   Takte   |
+-----------+-----------+-----------+-----------+-----------+-----------+-----------+-----------+
|    R 1    |    R 2    |    R 3    |    R 4    |    R 5    |    R 6    |    R 7    |    R 8    |
|    Bass   |    Keys   |    Lead   |   Fläche  |    Pads   |   Bank 3  |   Bank 4  |  Loops 4  |
| aufnehmen | aufnehmen | aufnehmen | aufnehmen | aufnehmen |           |           |   Takte   |
+-----------+-----------+-----------+-----------+-----------+-----------+-----------+-----------+
|  Fader 1  |  Fader 2  |  Fader 3  |  Fader 4  |  Fader 5  |  Fader 6  |  Fader 7  |  Fader 8  |
|  Lautst.  |  Lautst.  |  Lautst.  |  Lautst.  |  Lautst.  |  Anschlag |  Lautst.  |  Lautst.  |
|    Bass   |    Keys   |    Lead   |   Fläche  |    Pads   |    Beat   |    Hall   |   Gesamt  |
+-----------+-----------+-----------+-----------+-----------+-----------+-----------+-----------+
```

### MPK mini 3

Tasten für die Instrumente, Pads für Drums. Programm „MPC“ verwenden (PROG SELECT halten, Pad 1).

```text
+-----------+-----------+-----------+-----------+   +-----------+-----------+-----------+-----------+
|   Pad 5   |   Pad 6   |   Pad 7   |   Pad 8   |   |  Regler 1 |  Regler 2 |  Regler 3 |  Regler 4 |
| Clap team |    Perc   | Kick moon |   FX 808  |   |   Filter  | Klang Keys|   Filter  |   Filter  |
|           |  classic  |           |    bill   |   |    Bass   |           |    Lead   |   Fläche  |
+-----------+-----------+-----------+-----------+   +-----------+-----------+-----------+-----------+
|   Pad 1   |   Pad 2   |   Pad 3   |   Pad 4   |   |  Regler 5 |  Regler 6 |  Regler 7 |  Regler 8 |
| Kick argo |   Snare   |  HH short |  OH metro |   | Delay Keys| Delay Lead|  Resonanz |   Attack  |
|           |  antidote |           |           |   |           |           |    Lead   |   Fläche  |
+-----------+-----------+-----------+-----------+   +-----------+-----------+-----------+-----------+
+-------------------------------------------------------------------------------------------------+
|                       25 Tasten: spielen das mit S1-S4 gewählte Instrument                      |
+-------------------------------------------------------------------------------------------------+

Pads nach Druck auf BANK A/B:
+-----------+-----------+-----------+-----------+
|   Pad 5   |   Pad 6   |   Pad 7   |   Pad 8   |
|    Perc   |   Perc z  | FX signal |  FX glock |
|   dragon  |           |           |           |
+-----------+-----------+-----------+-----------+
|   Pad 1   |   Pad 2   |   Pad 3   |   Pad 4   |
| Snare roll| Clap money| HH digital|  OH retro |
+-----------+-----------+-----------+-----------+
```

### M-VAVE SMC-PAD

Pads als Loop-Plätze: **antippen lädt, halten (0,6 s) speichert**. PLAY schaltet auf 16 Drum-Pads um. Anschluss per USB. Welcher Regler welche Nummer hat, ist noch nicht am Gerät bestätigt.

```text
                            +-----------+-----------+-----------+-----------+
                            |   Pad 13  |   Pad 14  |   Pad 15  |   Pad 16  |
+-----------+-----------+   | Bass Bank | Bass Bank | Bass Bank | Bass Bank |
|  Regler 7 |  Regler 8 |   |     1     |     2     |     3     |     4     |
|   Breite  |   Breite  |   +-----------+-----------+-----------+-----------+
|    Lead   |   Fläche  |   |   Pad 9   |   Pad 10  |   Pad 11  |   Pad 12  |
+-----------+-----------+   | Keys Bank | Keys Bank | Keys Bank | Keys Bank |
|  Regler 5 |  Regler 6 |   |     1     |     2     |     3     |     4     |   BT           Bluetooth, nicht nötig
| Delay Keys| Delay Lead|   +-----------+-----------+-----------+-----------+   PAD BANK     -
+-----------+-----------+   |   Pad 5   |   Pad 6   |   Pad 7   |   Pad 8   |   KNOB BANK    egal, beide gleich
|  Regler 3 |  Regler 4 |   | Lead Bank | Lead Bank | Lead Bank | Lead Bank |   <            Bank zurück
|  Resonanz | Echo-Länge|   |     1     |     2     |     3     |     4     |   >            Bank vor
|    Bass   |    Keys   |   +-----------+-----------+-----------+-----------+   PLAY         Pads: Loops / Drums umschalten
+-----------+-----------+   |   Pad 1   |   Pad 2   |   Pad 3   |   Pad 4   |   PAUSE        Pause / weiter
|  Regler 1 |  Regler 2 |   |   Fläche  |   Fläche  |   Fläche  |   Fläche  |   REC          Loop in Bank speichern
| Hall Pads |   Swing   |   |   Bank 1  |   Bank 2  |   Bank 3  |   Bank 4  |   SHIFT        -
+-----------+-----------+   +-----------+-----------+-----------+-----------+   NOTE REPEAT  (Gerätefunktion)

Pads nach Druck auf PLAY (Drums):
+-----------+-----------+-----------+-----------+
|   Pad 13  |   Pad 14  |   Pad 15  |   Pad 16  |
|    Perc   |   Perc z  | FX signal |  FX glock |
|   dragon  |           |           |           |
+-----------+-----------+-----------+-----------+
|   Pad 9   |   Pad 10  |   Pad 11  |   Pad 12  |
| Snare roll| Clap money| HH digital|  OH retro |
+-----------+-----------+-----------+-----------+
|   Pad 5   |   Pad 6   |   Pad 7   |   Pad 8   |
| Clap team |    Perc   | Kick moon |   FX 808  |
|           |  classic  |           |    bill   |
+-----------+-----------+-----------+-----------+
|   Pad 1   |   Pad 2   |   Pad 3   |   Pad 4   |
| Kick argo |   Snare   |  HH short |  OH metro |
|           |  antidote |           |           |
+-----------+-----------+-----------+-----------+
```

<!-- belegung:ende -->

## Bedienung im Detail

- Das Beat-Muster setzt du mit der Maus im Modul `beat`.
- Fader in der Mitte bedeutet normale Lautstärke.
- **Loop löschen:** MARKER SET löscht den Loop des gewählten Instruments (S1–S5). TRACK ◀ = immer Bass, TRACK ▶ = immer Keys.
- **R und M gleichzeitig an** radiert die Stellen, über die der Loop gerade läuft.
- **PLAY** pausiert und startet, **STOP** springt an den Anfang, **◀◀ / ▶▶** ändert das Tempo, **CYCLE** schaltet das Metronom.
- Loop-Länge vor der Aufnahme wählen, ein vorhandener Loop wird sonst gestaucht oder gedehnt.

- Ist ein Controller beim Speichern nicht angesteckt, vergisst Bespoke ihn. `./start.command SONG.bsk` trägt ihn beim Öffnen wieder ein.

### Loop-Bänke

Jedes Instrument hat vier Speicherplätze für Loops.

- **REC** speichert den Loop des gewählten Instruments in die aktuelle Bank. Für die Pads vorher **S5** drücken.
- **MARKER ◀ / ▶** wechselt die Bank und lädt sie für alle Instrumente, samt Loop-Länge. **S6, S7, R6, R7** springen direkt zu Bank 1–4.
- Ist ein Platz leer, läuft der bisherige Loop weiter. Ist er belegt, ersetzt er den laufenden Loop: vorher mit REC sichern.
- **Anzeige:** Oben im Fenster steht die Bank und was REC speichert. Im Raster `banken` sind belegte Plätze grün, der geladene Platz jedes Instruments gelb und leere Plätze der aktuellen Bank blau. Am Controller leuchtet die Taste der Bank, und **REC** leuchtet, wenn der Platz schon belegt ist.
- Die Bänke werden mit Cmd+S im Song gespeichert.

Ältere Songs auf den aktuellen Stand bringen, samt Loop-Bänken und SMC-PAD (schreibt eine Kopie `SONG_neu.bsk`): `python3 tools/banks.py SONG.bsk`

### SMC-PAD

- Per USB anschließen, das Gerät meldet sich als „SINCO SMC-PAD“. Bluetooth ist nicht nötig.
- **Pads als Loop-Plätze** (Standard): Zeilen sind Bass, Keys, Lead, Fläche von oben nach unten, Spalten Bank 1–4, wie im Raster `banken`. **Antippen** lädt nur diesen Loop, die anderen Instrumente laufen weiter. **Halten** (0,6 s) speichert den laufenden Loop dorthin und überschreibt, was dort lag. Ein leerer Platz reagiert nicht aufs Antippen.
- **PLAY** schaltet die Pads zwischen Loops und Drums um, oben im Fenster steht „SMC: LOOPS“ oder „SMC: DRUMS“.
- **< / >** wechseln die Loop-Bank, **REC** speichert den Loop des gewählten Instruments, wie am nanoKONTROL2.
- Die Regler zählen vermutlich ab dem Einschalten bei 0 los: Beim ersten Dreh springt der Effekt nach unten. Darum liegen dort keine Lautstärken.
- Die Pad-Lichter lassen sich nicht über normale MIDI-Noten steuern (getestet am 23.12.2026).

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

## Anpassen

- [tools/mapping.py](tools/mapping.py): Belegung, Klänge, Drumkit, Verkabelung
- `python3 tools/build.py` erzeugt daraus [config/beatmachine.bsk](config/beatmachine.bsk)
- `python3 tests/test_setup.py` spielt alles mit virtuellen Controllern durch
