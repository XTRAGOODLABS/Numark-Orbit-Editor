"""Local one-shot kits and macOS audio output."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1])) / "assets"
KITS = ROOT / "XTRAGOODDRUMS"
CUSTOM = Path.home() / "Orbit Editor" / "Drum Kits"

def folders():
    if sys.platform != "darwin":
        return {}
    result = {p.name: p for p in sorted(KITS.glob("XTRAGOODDRUMS Kit *")) if p.is_dir()}
    result.update({"Custom: " + p.name: p for p in sorted(CUSTOM.glob("*")) if p.is_dir() and not p.name.startswith(".")})
    return result

def names():
    return list(folders())

def files(name):
    folder = folders().get(name)
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".wav") if folder else []

def labels(name):
    return [p.stem.split(" - ", 1)[-1] for p in files(name)]

def note_index(name, note):
    if 48 <= note <= 55:
        return note - 48
    target = {35:"kick",36:"kick",37:"perc",38:"snare",39:"clap",40:"snare",42:"hat",44:"hat 2",46:"hat 2",45:"perc",41:"808"}.get(note)
    ls = [s[3:].lower() for s in labels(name)]
    idx = next((i for i, s in enumerate(ls) if s == target or (target == "808" and s.startswith("808"))), None)
    if idx is None and target == "snare":
        idx = next((i for i,s in enumerate(ls) if s == "clap"), None)
    # Custom folders have arbitrary filenames; use classic track order as fallback.
    if idx is None and name.startswith("Custom: "):
        idx = {36:0,38:1,42:2,46:3}.get(note)
    return idx

def import_kit(path):
    source = Path(path).expanduser()
    if not source.is_dir():
        raise ValueError("Enter the path of a folder containing exactly eight WAV files.")
    wavs = sorted(p for p in source.iterdir() if p.is_file() and p.suffix.lower() == ".wav")
    if len(wavs) != 8:
        raise ValueError("A kit must contain exactly eight WAV files.")
    for p in wavs:
        try:
            with wave.open(str(p)) as w:
                if w.getnframes() == 0:
                    raise ValueError("Empty sample: " + p.name)
        except (wave.Error, EOFError) as e:
            raise ValueError("Unsupported PCM WAV: " + p.name) from e
    CUSTOM.mkdir(parents=True, exist_ok=True)
    dest = CUSTOM / source.name
    if dest.exists():
        raise ValueError("A custom kit with that name already exists.")
    with tempfile.TemporaryDirectory(dir=CUSTOM, prefix=".import-") as tmp:
        stage = Path(tmp) / "kit"
        stage.mkdir()
        for i, p in enumerate(wavs, 1):
            shutil.copyfile(p, stage / f"{i:02d} {p.stem}.wav")
        stage.rename(dest)
    return "Custom: " + dest.name

class DrumPort:
    def __init__(self, name):
        self.name = name
        self.note_map = {n: note_index(name, n) for n in list(range(35, 56))}
        if len(files(name)) != 8:
            raise OSError("Kit must contain eight samples")
        self.proc = subprocess.Popen([str(ROOT / "DrumPlayer"), str(folders()[name])], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, text=True, bufsize=1)
    def send_short(self, status, note=0, velocity=0):
        if status & 0xf0 != 0x90 or not velocity:
            return
        index = self.note_map.get(note)
        if index is None:
            return
        try:
            self.proc.stdin.write(f"{index} {velocity}\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError):
            pass
    def close(self):
        if self.proc.stdin: self.proc.stdin.close()
        try: self.proc.wait(timeout=1)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
