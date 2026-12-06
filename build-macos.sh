#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3.11}"
"$PYTHON" -c 'import tkinter; print("Tk available:", tkinter.TkVersion)'
"$PYTHON" -m venv .build-venv
.build-venv/bin/python -m pip install -r requirements-macos.txt pyinstaller
.build-venv/bin/python -m unittest discover -s tests -v
.build-venv/bin/python -m PyInstaller --noconfirm --clean --windowed --name "Orbit Editor Mac" --osx-bundle-identifier com.xtragoodlabs.orbiteditor --collect-all customtkinter --hidden-import rtmidi main.py
codesign --verify --deep --strict "dist/Orbit Editor Mac.app"
ditto -c -k --keepParent "dist/Orbit Editor Mac.app" "dist/Orbit-Editor-Mac.zip"
