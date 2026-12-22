# Recherche: kostenlose Beatmachine für MPK mini 3 und nanoKONTROL2

Stand: 22.12.2026, macOS 27.2, Apple Silicon. Entscheidung: **Bespoke Synth 1.3.0**.

## Anforderungen

Melodien einspielen und loopen, Drums dazusetzen, mit Pads arbeiten, beide Controller sinnvoll nutzen, kein Geld ausgeben.

## Vergleich

| Software | Kosten | Loopen | Controller | Ergebnis |
|---|---|---|---|---|
| [Bespoke Synth](https://www.bespokesynth.com) | frei, GPLv3 | [Note-Looper mit Overdub, Drum-Sequencer](https://www.bespokesynth.com/docs/index.html) | Layouts für [MPK mini 3](https://github.com/BespokeSynth/BespokeSynth/blob/main/resource/userdata_original/controllers/MPK%20mini%203.json) und [nanoKONTROL2](https://github.com/BespokeSynth/BespokeSynth/blob/main/resource/userdata_original/controllers/nanoKONTROL2.json) liegen bei | **gewählt** |
| [Ableton Live 12 Lite](https://www.ableton.com/en/products/live-lite/) | Lizenz nötig, liegt manchen Geräten bei | Session-Ansicht, [8 Spuren, 16 Szenen](https://www.ableton.com/en/products/live-lite/features/) | gut | beste Alternative, falls eine Lizenz vorhanden ist |
| GarageBand | schon installiert | Live Loops nach meinem Wissen nur auf iPhone/iPad, nicht belegt | [Korg-Plug-in](https://www.korg.com/us/support/download/software/0/159/1472/) für das nanoKONTROL2 | eher zum Aufnehmen |
| [MPC Beats](https://www.akaipro.com/mpc-beats) | frei | keine Angaben gefunden | MPK direkt unterstützt | eher für Pad-Beats |
| Ardour | Quellcode frei | Clip-Launcher | [nanoKONTROL2-Map](https://manual.ardour.org/using-control-surfaces/generic-midi/midi-binding-maps), Clips [nicht per MIDI-Learn](https://discourse.ardour.org/t/midi-learn-in-cue-grid/108634) | zu umständlich |
| Waveform Free | frei | [Clip-Launcher als Pro-Funktion beschrieben](https://musicradar.com/news/tracktion-announces-waveform-pro-13) | – | Funktion fehlt vermutlich |
| LMMS, Hydrogen | frei | nur Patterns | – | in Homebrew seit 1.9.2026 gesperrt (Gatekeeper) |

## Nachteile von Bespoke

- Modulare Oberfläche, anfangs ungewohnt.
- Letzte Version vom Dezember 2024.
- Startet nicht, wenn die eingestellte Abtastrate nicht zum Ausgang passt (etwa Bluetooth-Kopfhörer mit 44,1 kHz). `start.command` legt den Ausgang deshalb fest.

## Offen

Ob beim Kauf von MPK oder nanoKONTROL2 eine Live-Lite-Lizenz dabei war. Das zeigt nur das jeweilige Akai- oder Korg-Konto.

## Ausgelesene Geräteeinstellungen

- MPK mini 3, Programm „MPC“: Tasten Kanal 1, Pads Kanal 10 (Bank A Note 36–43, Bank B 44–51), Regler CC 70–77.
- nanoKONTROL2: CC-Modus, LED-Modus ursprünglich „intern“, am 22.12.2026 auf „extern“ gestellt, damit Bespoke die LEDs steuert ([Korg MIDI Implementation](https://www.korg.com/us/support/download/manual/0/159/2710/)).
