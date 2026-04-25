"""Application settings and filesystem paths."""

from pathlib import Path

APP_NAME = "Pluronium Sound Boarder"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
BOARDS_DIR = DATA_DIR / "boards"
SOUNDS_DIR = PROJECT_ROOT / "sounds"
UPLOADED_SOUNDS_DIR = SOUNDS_DIR / "uploaded"
RECORDED_SOUNDS_DIR = SOUNDS_DIR / "recorded"
ASSETS_DIR = PROJECT_ROOT / "assets"
BUTTON_IMAGES_DIR = ASSETS_DIR / "button_images"
BACKGROUNDS_DIR = ASSETS_DIR / "backgrounds"
CONFIG_PATH = DATA_DIR / "board_config.json"


def ensure_directories() -> None:
    for path in (
        DATA_DIR,
        BOARDS_DIR,
        SOUNDS_DIR,
        UPLOADED_SOUNDS_DIR,
        RECORDED_SOUNDS_DIR,
        ASSETS_DIR,
        BUTTON_IMAGES_DIR,
        BACKGROUNDS_DIR,
    ):
        path.mkdir(parents=True, exist_ok=True)
