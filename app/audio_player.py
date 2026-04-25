"""Audio playback wrapper for sound board buttons."""

from __future__ import annotations

from pathlib import Path


class AudioPlayer:
    def __init__(self) -> None:
        self._ready = False
        self._error: str | None = None
        self._current_channel = None

    def stop(self) -> tuple[bool, str | None]:
        if not self._ensure_ready():
            return False, self._error

        try:
            import pygame  # type: ignore

            pygame.mixer.stop()
            self._current_channel = None
            return True, None
        except Exception as exc:
            return False, f"Failed to stop playback: {exc}"

    def _ensure_ready(self) -> bool:
        if self._ready:
            return True
        try:
            import pygame  # type: ignore

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._ready = True
            self._error = None
            return True
        except Exception as exc:
            self._error = f"Playback initialization failed: {exc}"
            return False

    def play(self, file_path: str, volume: float = 1.0) -> tuple[bool, str | None]:
        if not Path(file_path).exists():
            return False, "Audio file not found."

        if not self._ensure_ready():
            return False, self._error

        try:
            import pygame  # type: ignore

            # Ensure only one sound plays at a time.
            pygame.mixer.stop()
            sound = pygame.mixer.Sound(file_path)
            sound.set_volume(max(0.0, min(1.0, volume)))
            self._current_channel = sound.play()
            return True, None
        except Exception as exc:
            return False, f"Playback failed: {exc}"
