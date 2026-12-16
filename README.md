# TinyASR Studio

Offline desktop speech-to-text built on [tinyasr](https://github.com/dkaraush/tinyasr)
(Python + PySide6, native Rust engine through `ctypes`). Persian, English and ~40 more languages.

## Features
- **Live transcription** from the microphone: final text in black, provisional text in gray, level meter, find, copy
- **File transcription**: drag & drop audio/video (via ffmpeg), live progress, speed far above real time
- **Export** SRT, WebVTT, TXT, JSON (word-level timestamps)
- **Dictation mode**: types recognized text into the focused app (optional `pynput`)
- **Language control**: all languages (auto), or lock to one
- **Optional paragraph model**, beam width, thread count
- **History** of every recording / file, auto-saved
- **Model manager**: models are downloaded on first use from the tinyasr repo
- RTL/LTR text direction per paragraph (Persian displays correctly)

## Setup
**Windows (automatic):** double-click `start.bat`. On the first run it installs Git, the C++ Build Tools,
Rust and ffmpeg via winget, installs the Python packages, builds the engine and starts the app
(10-20 minutes once, then it starts instantly). Needs Python 3.10+ in PATH and accepts the UAC prompts.

**Manual (any OS):**
```bash
# 1. Build the native engine (needs git, Rust >= 1.85, a C linker; ~30 s)
python build_engine.py

# 2. Python deps (ffmpeg on PATH is recommended for non-WAV files)
pip install -r requirements.txt

# 3. Run
python run.py
```
Pick a model in the top bar (`en-fa` for Persian + English) and press **Load**
(the first time it downloads ~30 MB), then use the **Live** or **File** tab.

## Layout
```
studio/engine.py     ctypes binding (tinyasr.h): Models, Session (live), FileJob
studio/workers.py    QThreads: model loading, mic streaming, file jobs
studio/textutil.py   words -> text / SRT / VTT / JSON
studio/app.py        the Qt GUI
build_engine.py      builds libtinyasr (.so/.dll/.dylib) into ./engine
```

## Make it your own app (standalone .exe)
Edit `studio/brand.py` (name, data folder, icon path) and drop your icon in `assets/icon.ico`, then:
```bash
python build_exe.py --bundle en-fa --name MyVoice      # single exe, Persian+English model inside, works offline
python build_exe.py --onedir ...                       # folder build (faster startup)
```
The result is in `dist/`. The exe contains the engine (`tinyasr.dll`) and, with `--bundle`, the models;
no Python, Rust or internet is needed on the machine where you run it.
Bundled/shipped models are looked up in: the user models folder, `models/` next to the exe, then inside the exe.

## Packaging (old note)
`pip install pyinstaller && pyinstaller run.py --name TinyASRStudio --windowed --add-data "engine:engine"`
(on Windows use `engine;engine`).

## License
tinyasr and its models are GPL-3.0-or-later. If you distribute this app with them,
you must release the app's source under a compatible license. This project is offered under GPL-3.0-or-later.
