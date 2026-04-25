"""Microphone recording helpers using sounddevice + soundfile."""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np


class AudioRecorder:
    def __init__(self, sample_rate: int = 44100, channels: int = 1) -> None:
        self.sample_rate = sample_rate
        self.channels = channels
        self._stream = None
        self._frames: list[np.ndarray] = []
        self._recording = False
        self._device = None

    @property
    def is_recording(self) -> bool:
        return self._recording

    def start(self) -> tuple[bool, str | None]:
        if self._recording:
            return False, "Recording is already in progress."

        try:
            import sounddevice as sd  # type: ignore
        except Exception as exc:
            return False, f"Recording dependency missing: {exc}"

        self._frames.clear()

        def callback(indata, frames, time_info, status):
            del frames, time_info
            if status:
                # Keep recording even if warnings happen.
                pass
            self._frames.append(indata.copy())

        try:
            self._stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                device=self._device,
                callback=callback,
            )
            self._stream.start()
            self._recording = True
            return True, None
        except Exception as exc:
            return False, f"Unable to start recording: {exc}"

    def set_input_device(self, device_index: int | None) -> None:
        self._device = device_index

    def list_input_devices(self) -> tuple[list[tuple[int, str]], str | None]:
        try:
            import sounddevice as sd  # type: ignore

            devices = sd.query_devices()
            results: list[tuple[int, str]] = []
            for i, dev in enumerate(devices):
                max_in = int(dev.get("max_input_channels", 0))
                if max_in > 0:
                    name = str(dev.get("name", f"Input Device {i}"))
                    hostapi_idx = dev.get("hostapi")
                    hostapi_name = ""
                    try:
                        if hostapi_idx is not None:
                            hostapis = sd.query_hostapis()
                            hostapi_name = str(hostapis[int(hostapi_idx)].get("name", ""))
                    except Exception:
                        hostapi_name = ""
                    label = f"{name} ({max_in} ch){' - ' + hostapi_name if hostapi_name else ''}"
                    results.append((i, label))

            return results, None
        except Exception as exc:
            return [], f"Unable to enumerate input devices: {exc}"

    def stop_and_save(self, output_dir: str | Path, name_prefix: str = "recording") -> tuple[bool, str | None, str | None]:
        if not self._recording:
            return False, None, "No active recording to stop."

        try:
            import soundfile as sf  # type: ignore
        except Exception as exc:
            return False, None, f"Recording dependency missing: {exc}"

        try:
            assert self._stream is not None
            self._stream.stop()
            self._stream.close()
            self._stream = None
            self._recording = False

            if not self._frames:
                return False, None, "No audio was captured."

            audio = np.concatenate(self._frames, axis=0)
            out_dir = Path(output_dir)
            out_dir.mkdir(parents=True, exist_ok=True)
            timestamp = int(time.time())
            out_path = out_dir / f"{name_prefix}_{timestamp}.wav"
            sf.write(str(out_path), audio, self.sample_rate)
            return True, str(out_path.resolve()), None
        except Exception as exc:
            self._recording = False
            return False, None, f"Unable to save recording: {exc}"
