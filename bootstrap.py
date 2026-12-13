"""Set up the project environment and pinned speech assets. Safe to rerun."""

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
PYTHON = (
    ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
)
VOICE = Path.home() / ".cache/simple-explainer"
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
ALIGN = "https://huggingface.co/Xenova/wav2vec2-base-960h/resolve/main/"
FILES = [
    (
        ROOT / ".cache/align.onnx",
        ALIGN + "onnx/model_quantized.onnx",
        "cd5040c147381580ed73258143dd8e0c28e800a09e74ee42ee2b3e8cb4d760a3",
    ),
    (
        ROOT / ".cache/vocab.json",
        ALIGN + "vocab.json",
        "4178db26b3c7570f6a47f14ac6a1c7b32950b8c2800fb097287e53776934f1c5",
    ),
    (
        VOICE / "kokoro-v1.0.int8.onnx",
        BASE + "kokoro-v1.0.int8.onnx",
        "6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
    ),
    (
        VOICE / "voices-v1.0.bin",
        BASE + "voices-v1.0.bin",
        "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
    ),
]


def matches(file, expected):
    if not file.is_file():
        return False
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-weights",
        action="store_true",
        help="Set up tests and silent renders without speech downloads",
    )
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12):
        raise SystemExit("Use Python 3.12 for the pinned environment")
    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            raise SystemExit(f"Missing {exe} on PATH")
    if not PYTHON.is_file():
        subprocess.run([sys.executable, "-m", "venv", ROOT / ".venv"], check=True)
    command = (
        ["uv", "pip", "install", "--python", str(PYTHON)]
        if shutil.which("uv")
        else [str(PYTHON), "-m", "pip", "install"]
    )
    subprocess.run(
        [*command, "--only-binary=:all:", "-r", str(ROOT / "requirements.lock")],
        check=True,
    )
    for path, url, sha in [] if args.no_weights else FILES:
        if matches(path, sha):
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".partial")
        with urlopen(url, timeout=120) as r, part.open("wb") as w:
            shutil.copyfileobj(r, w)
        if not matches(part, sha):
            raise ValueError(f"Unexpected checksum for {path.name}")
        part.replace(path)
    doctor = [PYTHON, "-m", "studio", "doctor"]
    if args.no_weights:
        doctor.append("--core")
    subprocess.run(doctor, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
