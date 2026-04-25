# Pluronium Sound Boarder (Python)

Desktop sound board app built from the provided development plan using **PySide6**.

## Features in this build

- Add MP3/WAV files as sound buttons
- Optional visual trim flow when adding audio (waveform + start/end range)
- Play sounds by clicking buttons
- Right-click per button to:
  - Play
  - Rename sound
  - Rename button label
  - Change button color
  - Upload/change button image
  - Replace audio file
  - Delete sound
- Record microphone audio (click **Record Sound** to start, click again to stop)
- Customize board background color and optional background image
- Save/load board state using local JSON persistence
- Save board profiles and load them later
- Wipe/reset current board configuration

## Setup

```bash
pip install -r requirements.txt
```

### Note for MP3 trimming

The trim dialog uses built-in decoding via `soundfile` and may require **FFmpeg** on your system for MP3 decode support.

## Run

```bash
python main.py
```

## Data locations

- `data/board_config.json`
- `sounds/uploaded/`
- `sounds/recorded/`
- `assets/button_images/`
- `assets/backgrounds/`

## Branding

- App icon/logo source: `pluronium.png`
