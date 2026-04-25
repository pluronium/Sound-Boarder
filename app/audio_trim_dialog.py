"""Dialog for visualizing and trimming an audio file before adding to board."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class WaveformWidget(QWidget):
    def __init__(self, samples: np.ndarray, parent=None) -> None:
        super().__init__(parent)
        self.samples = samples.astype(np.float32) if samples.size else np.array([], dtype=np.float32)
        self.setMinimumHeight(140)

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt naming)
        del event
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("#151515"))

        if self.samples.size == 0:
            painter.setPen(QColor("#aaaaaa"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No waveform data")
            return

        width = max(1, self.width())
        height = self.height()
        center_y = height // 2

        # Downsample to width so drawing stays fast.
        idx = np.linspace(0, self.samples.size - 1, num=width, dtype=np.int32)
        sampled = np.abs(self.samples[idx])
        max_amp = float(np.max(sampled)) if sampled.size else 1.0
        if max_amp <= 0:
            max_amp = 1.0
        normalized = sampled / max_amp

        pen = QPen(QColor("#4FC3F7"))
        painter.setPen(pen)
        for x, amp in enumerate(normalized):
            line_half = int((height * 0.45) * float(amp))
            painter.drawLine(x, center_y - line_half, x, center_y + line_half)


class AudioTrimDialog(QDialog):
    def __init__(self, source_file: str, parent=None) -> None:
        super().__init__(parent)
        self.source_file = source_file
        self.audio_data = np.array([], dtype=np.float32)
        self.sample_rate = 44100
        self.samples = np.array([], dtype=np.float32)
        self.duration_ms = 0
        self._output_file: str | None = None

        self.setWindowTitle("Visual Trim Audio")
        self.resize(850, 380)

        ok, error = self._load_audio()
        if not ok:
            QMessageBox.critical(self, "Audio Trim", error or "Unable to load audio")
            self.reject()
            return

        self._build_ui()
        self._sync_labels()

    @property
    def output_file(self) -> str | None:
        return self._output_file

    def _load_audio(self) -> tuple[bool, str | None]:
        try:
            import soundfile as sf  # type: ignore
        except Exception as exc:
            return False, f"Missing dependency 'soundfile': {exc}"

        source = Path(self.source_file)

        def read_with_soundfile(path: Path) -> tuple[bool, np.ndarray | None, int | None, str | None]:
            try:
                data, sr = sf.read(str(path), dtype="float32", always_2d=False)
                arr = np.asarray(data, dtype=np.float32)
                if arr.ndim > 1:
                    arr = arr.mean(axis=1)
                return True, arr, int(sr), None
            except Exception as exc:
                return False, None, None, str(exc)

        ok, data, sr, error = read_with_soundfile(source)
        if not ok and source.suffix.lower() == ".mp3":
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                return False, (
                    "Could not decode MP3. FFmpeg is required for MP3 trimming. "
                    "Install FFmpeg and ensure 'ffmpeg' is available in PATH."
                )

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                temp_wav = Path(tmp.name)

            try:
                cmd = [
                    ffmpeg,
                    "-y",
                    "-i",
                    str(source),
                    "-vn",
                    "-acodec",
                    "pcm_s16le",
                    "-ac",
                    "1",
                    "-ar",
                    "44100",
                    str(temp_wav),
                ]
                proc = subprocess.run(cmd, capture_output=True, text=True)
                if proc.returncode != 0:
                    return False, f"FFmpeg failed to decode MP3: {proc.stderr.strip() or proc.stdout.strip()}"

                ok, data, sr, error = read_with_soundfile(temp_wav)
                if not ok:
                    return False, f"Failed to read decoded MP3 WAV data: {error}"
            finally:
                try:
                    temp_wav.unlink(missing_ok=True)
                except Exception:
                    pass

        if not ok or data is None or sr is None:
            return False, (
                "Failed to decode audio for trimming. "
                f"Details: {error or 'Unknown decode error'}"
            )

        self.audio_data = data
        self.sample_rate = sr
        self.samples = data
        self.duration_ms = int((len(self.audio_data) / float(self.sample_rate)) * 1000)
        return True, None

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)

        file_label = QLabel(f"File: {Path(self.source_file).name}")
        root.addWidget(file_label)

        self.waveform = WaveformWidget(self.samples)
        root.addWidget(self.waveform)

        self.selection_label = QLabel("")
        root.addWidget(self.selection_label)

        self.start_slider = QSlider(Qt.Orientation.Horizontal)
        self.end_slider = QSlider(Qt.Orientation.Horizontal)
        self.start_slider.setRange(0, max(0, self.duration_ms))
        self.end_slider.setRange(0, max(0, self.duration_ms))
        self.end_slider.setValue(self.duration_ms)

        self.start_slider.valueChanged.connect(self._on_start_changed)
        self.end_slider.valueChanged.connect(self._on_end_changed)

        root.addWidget(QLabel("Trim Start"))
        root.addWidget(self.start_slider)
        root.addWidget(QLabel("Trim End"))
        root.addWidget(self.end_slider)

        btn_row = QHBoxLayout()
        self.cancel_btn = QPushButton("Cancel")
        self.apply_btn = QPushButton("Trim and Use")
        self.cancel_btn.clicked.connect(self.reject)
        self.apply_btn.clicked.connect(self._apply_trim)
        btn_row.addStretch(1)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addWidget(self.apply_btn)
        root.addLayout(btn_row)

    def _on_start_changed(self, value: int) -> None:
        if value >= self.end_slider.value():
            self.end_slider.setValue(min(self.duration_ms, value + 1))
        self._sync_labels()

    def _on_end_changed(self, value: int) -> None:
        if value <= self.start_slider.value():
            self.start_slider.setValue(max(0, value - 1))
        self._sync_labels()

    def _sync_labels(self) -> None:
        start_ms = self.start_slider.value() if hasattr(self, "start_slider") else 0
        end_ms = self.end_slider.value() if hasattr(self, "end_slider") else self.duration_ms
        duration_ms = max(0, end_ms - start_ms)
        self.selection_label.setText(
            f"Selected range: {start_ms / 1000:.2f}s → {end_ms / 1000:.2f}s "
            f"(length: {duration_ms / 1000:.2f}s)"
        )

    def _apply_trim(self) -> None:
        if self.audio_data.size == 0:
            QMessageBox.warning(self, "Trim", "Audio is not loaded.")
            return

        start_ms = self.start_slider.value()
        end_ms = self.end_slider.value()
        if end_ms <= start_ms:
            QMessageBox.warning(self, "Trim", "Trim end must be greater than trim start.")
            return

        try:
            import soundfile as sf  # type: ignore

            from .settings import UPLOADED_SOUNDS_DIR

            UPLOADED_SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
            src = Path(self.source_file)
            start_idx = max(0, int((start_ms / 1000.0) * self.sample_rate))
            end_idx = min(len(self.audio_data), int((end_ms / 1000.0) * self.sample_rate))
            trimmed = self.audio_data[start_idx:end_idx]
            if trimmed.size == 0:
                QMessageBox.warning(self, "Trim", "Selected trim range has no audio samples.")
                return

            # Export to WAV for consistent handling.
            out_name = f"{src.stem}_trim_{start_ms}_{end_ms}.wav"
            out_path = UPLOADED_SOUNDS_DIR / out_name
            sf.write(str(out_path), trimmed, self.sample_rate)
            self._output_file = str(out_path.resolve())
            self.accept()
        except Exception as exc:
            QMessageBox.critical(self, "Trim", f"Failed to export trimmed audio: {exc}")
