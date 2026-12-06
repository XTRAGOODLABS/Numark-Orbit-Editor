#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3.11}"
"$PYTHON" -c 'import tkinter; print("Tk available:", tkinter.TkVersion)'
"$PYTHON" -m venv .build-venv
.build-venv/bin/python -m pip install -r requirements-macos.txt pyinstaller
.build-venv/bin/python -m unittest discover -s tests -v
mkdir -p assets
swiftc -module-cache-path "$PWD/.swift-cache" -O native/DrumPlayer.swift -o assets/DrumPlayer
DRUM_ARGS=()
if [[ -d assets/XTRAGOODDRUMS ]]; then
    DRUM_ARGS+=(--add-data "assets/XTRAGOODDRUMS:assets/XTRAGOODDRUMS")
fi
.build-venv/bin/python -m PyInstaller --noconfirm --clean --windowed --name "Orbit Editor Mac" --osx-bundle-identifier com.xtragoodlabs.orbiteditor --collect-all customtkinter --hidden-import rtmidi ${DRUM_ARGS[@]+"${DRUM_ARGS[@]}"} --add-binary "assets/DrumPlayer:assets" main.py
codesign --verify --deep --strict "dist/Orbit Editor Mac.app"
ditto -c -k --keepParent "dist/Orbit Editor Mac.app" "dist/Orbit-Editor-Mac.zip"
