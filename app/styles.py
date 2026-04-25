"""UI styling helpers for board and sound buttons."""

from pathlib import Path


def board_stylesheet(background_color: str, background_image: str | None) -> str:
    image_rule = ""
    if background_image:
        img = Path(background_image)
        if img.exists():
            image_rule = (
                f"background-image: url('{img.as_posix()}');"
                "background-position: center;"
                "background-repeat: no-repeat;"
            )

    return f"""
    #boardArea {{
        background-color: {background_color};
        {image_rule}
    }}
    """


def sound_button_stylesheet(button_color: str) -> str:
    return f"""
    QPushButton {{
        background-color: {button_color};
        border: 1px solid #111;
        border-radius: 8px;
        color: #ffffff;
        font-weight: bold;
        padding: 8px;
        text-align: center;
    }}
    QPushButton:hover {{
        border: 2px solid #ffffff;
    }}
    QPushButton:pressed {{
        opacity: 0.8;
    }}
    """
