# macOS development preview

This is a port of the MIT-licensed Numark Orbit Editor, not a finished release.
It uses python-rtmidi (CoreMIDI) on macOS and retains the Windows backend.
The extra wheel flag observed on some hardware is retained on preset round trips.

## Build on an Apple Silicon Mac
Use a native Python with Tk 8.6 or newer (for Homebrew Python 3.11, install
python-tk@3.11 if needed). Run:

    ./build-macos.sh

The script installs dependencies in a project-only virtual environment,
runs regression tests, builds a windowed app, verifies its signature and
creates dist/Orbit-Editor-Mac.zip. It does not install into Applications.
The Apple Silicon application has been built and hardware-tested with an Orbit:
connection, pad colors, preset saving, and sequencer playback.

To test read-only before editing:
    .build-venv/bin/python -m orbit_editor ports
    .build-venv/bin/python -m orbit_editor read

Keep your existing SysEx backup outside the repository. Use an enabled IAC
bus for routing sequencer MIDI into a DAW, not the Orbit's own output.
Test mapping changes and sequencer restoration before using this preview live.


## Drum kits
The macOS sequencer can play WAV one-shots without a DAW. Place your
authorized samples under assets/XTRAGOODDRUMS/XTRAGOODDRUMS Kit 01
(and further numbered kit folders), with eight numbered WAV files per kit.
For example: XTRAGOODDRUMS 01 - 01 Kick.wav. Use Kick, Snare or Clap,
Hat, Hat 2, Perc and 808 labels for General MIDI mapping. Notes 48–55
select the eight files in filename order. Build again, select a kit under
Notes to, select Internal clock, add steps and press Play. Audio uses the
Mac's default output. Without samples the app still builds and supports MIDI.
The XTRAGOODDRUMS samples are supplied by XTRAGOODLABS.

On macOS, Open and Save use a nonmodal path-entry panel to avoid native
dialog freezes.

The Dark/Light button switches both pages immediately and remembers your choice.

## Drum workstation
Select a kit under Notes to. Each track's Sound selector assigns one of that
kit's eight WAVs; the adjacent play button auditions it, even with the
sequencer stopped. The slider controls track volume independently of step
velocity. Live pads mode, while the sequencer is active, plays tracks on pads
1–4 and the kit's eight sounds on pads 5–12, without editing steps.
Switch Live pads off to return to step editing.
Save/Load pattern uses JSON including the kit, notes, steps, velocities,
volumes, swing and tempo. Stop the sequencer before loading or importing.
Import kit copies exactly eight PCM WAV files from a folder into
~/Orbit Editor/Drum Kits; the source files are untouched.
