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
The executable has not been built or hardware-tested in the restricted
development session.

To test read-only before editing:
    .build-venv/bin/python -m orbit_editor ports
    .build-venv/bin/python -m orbit_editor read

Keep your existing SysEx backup outside the repository. Use an enabled IAC
bus for routing sequencer MIDI into a DAW, not the Orbit's own output.
Test mapping changes and sequencer restoration before using this preview live.
