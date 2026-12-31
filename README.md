<div align="center">
  <img src="frontend/logo.png" alt="ErgoScribo logo" width="180">
  <h1>ErgoScribo</h1>
  <p>A self-hosted, open-source editor for writing rap lyrics, with real-time syllable and rhyme analysis in <strong>Spanish and English</strong>.</p>
  <img src="screenshot.png" alt="ErgoScribo screenshot" width="720">
<br><br>
</div>

> I'm not a Developer — just someone with basic coding notions that let me make small tweaks. ErgoScribo was born from a personal need: after trying several online tools that either didn't work the way I needed or were missing features (especially for Spanish), I decided to build my own. I made it for myself first, but I believe more people can benefit from it, so I'm sharing it for free.
>
> **AI was used intensively throughout the development of this project.**
>
> Any feedback is more than welcome — I'll do my best to keep improving it for everyone who needs it.

## Features

- **Live analysis**: syllable count per line and colour-coded highlighting of consonant and assonant rhymes.
- **Rhyme suggestions**: consonant rhymes from the built-in dictionaries for the word under the cursor (Spanish and English).
- **Literary devices**: automatic detection (alliteration, anaphora, epiphora, anadiplosis, simile, hyperbole, antithesis, onomatopoeia, personification, rhetorical question) with a side panel; click a device to jump to its line.
- **BPM and bars**: tap tempo, time signature selector (4/8/16) and a visual bar timeline synced to the instrumental.
- **Instrumental player**: local playback (play/pause, rewind 30 s, repeat, seek bar).
- **Notebook**: organise lyrics in folders and subfolders as Markdown files — create, open, rename, drag-and-drop to move, import `.md` and export the whole tree as a `.zip`.
- **Grammar suggestions**: clickable spelling and accent suggestions in Spanish and English.
- **Export**: Markdown, PDF, TXT and DOCX (no external libraries).
- **Interface**: Spanish and English (UK), with independent analysis engines per language.
- **Docker**: image `ghcr.io/rodra13/ergoscribo:latest`, port `1313`.

## Install (Docker, prebuilt image)

```bash
mkdir ergoscribo && cd ergoscribo
wget https://raw.githubusercontent.com/rodra13/ergoscribo/main/docker-compose.yml
docker compose up -d
```

Open http://localhost:1313

The `docker-compose.yml` in this repo points to the prebuilt image and exposes port **1313**. Songs are saved to the `./data` directory on the host.

```yaml
services:
  ergoscribo:
    image: ghcr.io/rodra13/ergoscribo:latest
    container_name: ergoscribo
    ports:
      - "1313:1313"
    environment:
      - TZ=${TZ:-America/New_York}
      - ERGOSCRIBO_DATA=/data
    volumes:
      - ./data:/data
    restart: unless-stopped
```

Set your timezone via `TZ` (default: `America/New_York`).

## Run from source (development)

```bash
docker compose -f docker-compose.dev.yml up --build
```

Open http://localhost:1313

## Development (without Docker)

```bash
cd app
pip install -r requirements.txt
ERGOSCRIBO_DATA=./data uvicorn main:app --reload --port 1313
```

Open http://127.0.0.1:1313

## Project structure

```text
ergoscribo/
├── app/
│   ├── main.py
│   ├── ergoscribo_silabas_rimas.py   # Spanish syllables & rhymes
│   ├── ergoscribo_analisis.py        # Spanish line/stanza analysis
│   ├── ergoscribo_figuras.py         # Spanish literary devices
│   ├── ergoscribo_ingles.py          # English engine (syllables, rhymes, devices)
│   ├── palabras.txt                  # Spanish rhyme dictionary
│   ├── palabras_en.txt               # English rhyme dictionary
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   ├── export.js
│   ├── style.css
│   ├── icono.png
│   └── logo.png
├── .github/workflows/docker-publish.yml
├── Dockerfile
├── docker-compose.yml        # prebuilt image (for users)
├── docker-compose.dev.yml    # build from source (for development)
└── README.md
```

## Licence

MIT — see [LICENSE](LICENSE).

<div align="center">
  <a href="https://www.buymeacoffee.com/rodra13" target="_blank" title="buymeacoffee">
    <img src="https://iili.io/JIYMmUN.gif" alt="buymeacoffee-animated-badge" style="width: 160px;">
  </a>
  <p>If you like this project, I would appreciate some caffeine support!</p>
</div>
