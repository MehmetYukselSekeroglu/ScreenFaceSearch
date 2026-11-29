# ScreenFaceSearch

[GitHub repository](https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch) · [Report an issue](https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch/issues) · [Turkish README](README.md) · [Setup guide (TR)](usage.md) · [Architecture (TR)](docs/ARCHITECTURE.md)

ScreenFaceSearch is an experimental local Python desktop application that compares faces in visible screen content with user-provided reference images. It displays similarity-based candidates, not verified identities. Use only authorized, consented test material.

## Features

- PyQt6 desktop GUI with a live preview and HUD.
- InsightFace `antelopev2` face detection and 512-dimensional embeddings.
- L2 normalization and FAISS exact inner-product similarity search.
- Multiple JPG/PNG reference images; the first detected face is used per image.
- Audio notifications and temporary result cards with a 400-second retention window.
- Manual image saving and deletion from the session list.

## Setup

Python 3.10 (64-bit) is the recommended baseline. Windows and Linux X11 are the intended environments; full GUI compatibility has not been tested during packaging. On Windows, Microsoft C++ Build Tools may be required; on Linux, compiler and Qt/X11 system dependencies may be required.

Clone the repository (or extract the ZIP and enter the project directory):

```bash
git clone https://github.com/MehmetYukselSekeroglu/ScreenFaceSearch.git
cd ScreenFaceSearch
python -m venv .venv
```

Linux:

```bash
.venv/bin/python -m pip install --upgrade pip setuptools wheel
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python screen_face_searcher.py
```

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe screen_face_searcher.py
```

The model weights are not included. Review the upstream model license and obtain the compatible official model files if needed. The GUI is in Turkish: **Hedef Ekle** (add reference), **BAŞLAT** (start), **DURDUR** (stop), **KAYDET** (save), and **SİL** (delete result). Add references before starting a session.

## Defaults and limitations

The default similarity threshold is 0.45, the global notification cooldown is 2 seconds, and temporary result cards expire after 400 seconds. Similarity scores are not calibrated probabilities. The application uses the first physical monitor and has no verified Wayland support. Saved captures contain the entire screen and are not automatically deleted. No measured accuracy or performance figures are available. The original application logic is unchanged; only the window title was rebranded.

## Licensing and privacy

No project or audio license was supplied with the original archive. See [LICENSE-NOTICE.md](LICENSE-NOTICE.md). InsightFace code and pretrained model licensing differ; see the [upstream license](https://github.com/deepinsight/insightface#license). Use consented reference images and authorized content only. Do not use this software for consequential identity decisions. See [privacy notes](docs/PRIVACY.md).
