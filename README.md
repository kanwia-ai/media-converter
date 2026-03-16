# Media ConvertR

A local audio and video file converter with a Y2K-inspired browser UI. Drag and drop files, pick an output format, and download the result.

![Media ConvertR UI](screenshot.png)

## Features

- Drag-and-drop or click-to-browse file upload
- Audio conversion: MP3, M4A, WAV, FLAC, OGG, AAC, WMA
- Video conversion: MP4, MOV, AVI, MKV, WebM, GIF
- Format-specific encoding settings (e.g. high-quality VBR for MP3, Lanczos scaling for GIF)
- Auto-cleanup of uploaded and converted files after download

## Tech Stack

- Python / Flask backend
- Vanilla HTML/CSS/JS frontend
- ffmpeg for media conversion

## Setup

Requires Python 3 and [ffmpeg](https://formulae.brew.sh/formula/ffmpeg) installed (`brew install ffmpeg`).

```bash
cd media-converter
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```

Open http://localhost:5111 in your browser.

## License

MIT
