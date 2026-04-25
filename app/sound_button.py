"""Reusable UI widget for a single sound item button."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QIcon, QPixmap
from PySide6.QtWidgets import QMenu, QPushButton

from .styles import sound_button_stylesheet


class SoundButton(QPushButton):
    def __init__(
        self,
        sound_item: dict,
        on_play: Callable[[dict], None],
        on_rename_sound: Callable[[dict], None],
        on_rename_label: Callable[[dict], None],
        on_change_color: Callable[[dict], None],
        on_change_image: Callable[[dict], None],
        on_replace_audio: Callable[[dict], None],
        on_delete: Callable[[dict], None],
    ) -> None:
        super().__init__(sound_item.get("button_label") or sound_item.get("name") or "Sound")
        self.sound_item = sound_item
        self.on_play = on_play
        self.on_rename_sound = on_rename_sound
        self.on_rename_label = on_rename_label
        self.on_change_color = on_change_color
        self.on_change_image = on_change_image
        self.on_replace_audio = on_replace_audio
        self.on_delete = on_delete

        self.setMinimumSize(160, 120)
        self.setCursor(Qt.PointingHandCursor)
        self.clicked.connect(lambda: self.on_play(self.sound_item))
        self.refresh_view()

    def refresh_view(self) -> None:
        self.setText(self.sound_item.get("button_label") or self.sound_item.get("name") or "Sound")
        color = self.sound_item.get("button_color", "#3a7bd5")
        self.setStyleSheet(sound_button_stylesheet(color))
        self._apply_icon(self.sound_item.get("image_path"))

    def _apply_icon(self, image_path: str | None) -> None:
        if not image_path:
            self.setIcon(QIcon())
            self.setIconSize(self.iconSize())
            return

        img = Path(image_path)
        if not img.exists():
            self.setIcon(QIcon())
            return

        pixmap = QPixmap(str(img))
        if pixmap.isNull():
            self.setIcon(QIcon())
            return
        self.setIcon(QIcon(pixmap))
        self.setIconSize(self.size() * 0.45)

    def contextMenuEvent(self, event) -> None:  # noqa: N802 (Qt API naming)
        menu = QMenu(self)

        play_action = QAction("Play", self)
        rename_sound_action = QAction("Rename Sound", self)
        rename_label_action = QAction("Rename Button Label", self)
        color_action = QAction("Change Button Color", self)
        image_action = QAction("Upload/Change Image", self)
        replace_audio_action = QAction("Replace Audio File", self)
        delete_action = QAction("Delete Sound", self)

        play_action.triggered.connect(lambda: self.on_play(self.sound_item))
        rename_sound_action.triggered.connect(lambda: self.on_rename_sound(self.sound_item))
        rename_label_action.triggered.connect(lambda: self.on_rename_label(self.sound_item))
        color_action.triggered.connect(lambda: self.on_change_color(self.sound_item))
        image_action.triggered.connect(lambda: self.on_change_image(self.sound_item))
        replace_audio_action.triggered.connect(lambda: self.on_replace_audio(self.sound_item))
        delete_action.triggered.connect(lambda: self.on_delete(self.sound_item))

        menu.addAction(play_action)
        menu.addSeparator()
        menu.addAction(rename_sound_action)
        menu.addAction(rename_label_action)
        menu.addAction(color_action)
        menu.addAction(image_action)
        menu.addAction(replace_audio_action)
        menu.addSeparator()
        menu.addAction(delete_action)
        menu.exec(event.globalPos())
