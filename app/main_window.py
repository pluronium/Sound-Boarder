"""Main application window and sound board interactions."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QColorDialog,
    QDialog,
    QFileDialog,
    QGridLayout,
    QInputDialog,
    QListWidget,
    QListWidgetItem,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from .audio_player import AudioPlayer
from .audio_recorder import AudioRecorder
from .audio_trim_dialog import AudioTrimDialog
from .settings import BACKGROUNDS_DIR, BUTTON_IMAGES_DIR, RECORDED_SOUNDS_DIR, UPLOADED_SOUNDS_DIR, ensure_directories
from .sound_button import SoundButton
from .storage import (
    copy_into,
    create_sound_item,
    default_config,
    list_named_boards,
    load_named_board,
    load_config,
    save_config,
    save_named_board,
    to_absolute,
    to_project_relative,
)
from .styles import board_stylesheet


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        ensure_directories()

        self.setWindowTitle("Pluronium Sound Boarder")
        self.resize(1100, 760)

        self.player = AudioPlayer()
        self.recorder = AudioRecorder()
        self.config = load_config()
        self.buttons_by_id: dict[str, SoundButton] = {}

        self._build_ui()
        self._refresh_grid()
        self._apply_board_style()

    def _build_ui(self) -> None:
        toolbar = QToolBar("Main Toolbar", self)
        self.addToolBar(toolbar)

        add_btn = QPushButton("Add Sound")
        record_btn = QPushButton("Record Sound")
        customize_btn = QPushButton("Customize Board")
        save_btn = QPushButton("Save")
        save_profile_btn = QPushButton("Save Board As")
        load_profile_btn = QPushButton("Load Board")
        wipe_btn = QPushButton("Wipe Board")

        add_btn.clicked.connect(self.add_sound)
        record_btn.clicked.connect(self.record_sound_flow)
        customize_btn.clicked.connect(self.customize_board)
        save_btn.clicked.connect(self.save_board)
        save_profile_btn.clicked.connect(self.save_board_profile)
        load_profile_btn.clicked.connect(self.load_board_profile)
        wipe_btn.clicked.connect(self.wipe_board)

        toolbar.addWidget(add_btn)
        toolbar.addWidget(record_btn)
        toolbar.addWidget(customize_btn)
        toolbar.addWidget(save_btn)
        toolbar.addWidget(save_profile_btn)
        toolbar.addWidget(load_profile_btn)
        toolbar.addWidget(wipe_btn)

        root = QWidget()
        root_layout = QVBoxLayout(root)

        self.info_label = QLabel("Ready")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        root_layout.addWidget(self.info_label)

        self.board_area = QWidget()
        self.board_area.setObjectName("boardArea")
        self.grid = QGridLayout(self.board_area)
        self.grid.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.board_area)
        root_layout.addWidget(scroll)

        self.setCentralWidget(root)

    def _apply_board_style(self) -> None:
        self.board_area.setStyleSheet(
            board_stylesheet(
                self.config.get("background_color", "#1f1f1f"),
                to_absolute(self.config.get("background_image")),
            )
        )

    def _refresh_grid(self) -> None:
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item is None:
                continue
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self.buttons_by_id.clear()

        sounds = self.config.get("sounds", [])
        columns = 3
        for index, sound in enumerate(sounds):
            row = index // columns
            col = index % columns
            btn = SoundButton(
                sound_item=sound,
                on_play=self.play_sound,
                on_rename_sound=self.rename_sound,
                on_rename_label=self.rename_button_label,
                on_change_color=self.change_button_color,
                on_change_image=self.change_button_image,
                on_replace_audio=self.replace_audio_file,
                on_delete=self.delete_sound,
            )
            self.buttons_by_id[sound.get("id", f"idx_{index}")] = btn
            self.grid.addWidget(btn, row, col)

    def _find_sound(self, sound_id: str) -> dict | None:
        for sound in self.config.get("sounds", []):
            if sound.get("id") == sound_id:
                return sound
        return None

    def save_board(self) -> None:
        save_config(self.config)
        self.info_label.setText("Saved board configuration")

    def add_sound(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Audio File",
            "",
            "Audio Files (*.mp3 *.wav)",
        )
        if not file_path:
            return

        selected_path = file_path
        ask_trim = QMessageBox.question(
            self,
            "Trim Audio",
            "Would you like to visualize and trim this audio before adding it?",
        )
        if ask_trim == QMessageBox.StandardButton.Yes:
            trim_dialog = AudioTrimDialog(file_path, self)
            if trim_dialog.exec() != QDialog.DialogCode.Accepted:
                return
            if not trim_dialog.output_file:
                QMessageBox.warning(self, "Trim Audio", "No trimmed audio was produced.")
                return
            selected_path = trim_dialog.output_file

        try:
            copied = copy_into(selected_path, UPLOADED_SOUNDS_DIR)
        except Exception as exc:
            QMessageBox.critical(self, "Add Sound", f"Failed to copy audio file: {exc}")
            return

        # Use original file label by default without prompting.
        sound_name = Path(selected_path).stem
        button_label = sound_name

        item = create_sound_item(
            name=sound_name.strip(),
            button_label=button_label.strip(),
            file_path=to_project_relative(copied) or copied,
        )
        self.config.setdefault("sounds", []).append(item)
        self.save_board()
        self._refresh_grid()
        self.info_label.setText(f"Added sound: {item['name']}")

    def play_sound(self, sound_item: dict) -> None:
        file_path = to_absolute(sound_item.get("file_path"))
        if not file_path:
            QMessageBox.warning(self, "Play", "This sound has no file path.")
            return

        ok, error = self.player.play(file_path, float(sound_item.get("volume", 1.0)))
        if not ok:
            QMessageBox.warning(self, "Playback Error", error or "Unknown playback error")
            return
        self.info_label.setText(f"Playing: {sound_item.get('name', 'Unknown')}")

    def rename_sound(self, sound_item: dict) -> None:
        new_name, ok = QInputDialog.getText(
            self,
            "Rename Sound",
            "Enter new sound name:",
            text=sound_item.get("name", ""),
        )
        if not ok or not new_name.strip():
            return
        sound_item["name"] = new_name.strip()
        self.save_board()
        self._refresh_grid()

    def rename_button_label(self, sound_item: dict) -> None:
        new_label, ok = QInputDialog.getText(
            self,
            "Rename Button Label",
            "Enter new button label:",
            text=sound_item.get("button_label", ""),
        )
        if not ok or not new_label.strip():
            return
        sound_item["button_label"] = new_label.strip()
        self.save_board()
        self._refresh_grid()

    def change_button_color(self, sound_item: dict) -> None:
        selected = QColorDialog.getColor(parent=self)
        if not selected.isValid():
            return
        sound_item["button_color"] = selected.name()
        self.save_board()
        self._refresh_grid()

    def change_button_image(self, sound_item: dict) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Button Image",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp)",
        )
        if not file_path:
            return

        try:
            copied = copy_into(file_path, BUTTON_IMAGES_DIR)
            sound_item["image_path"] = to_project_relative(copied) or copied
            self.save_board()
            self._refresh_grid()
        except Exception as exc:
            QMessageBox.critical(self, "Image", f"Could not update button image: {exc}")

    def replace_audio_file(self, sound_item: dict) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Replace Audio File",
            "",
            "Audio Files (*.mp3 *.wav)",
        )
        if not file_path:
            return

        try:
            copied = copy_into(file_path, UPLOADED_SOUNDS_DIR)
            sound_item["file_path"] = to_project_relative(copied) or copied
            self.save_board()
            self.info_label.setText(f"Replaced audio for: {sound_item.get('name', 'sound')}")
        except Exception as exc:
            QMessageBox.critical(self, "Replace Audio", f"Failed to replace audio file: {exc}")

    def delete_sound(self, sound_item: dict) -> None:
        name = sound_item.get("name", "sound")
        confirm = QMessageBox.question(
            self,
            "Delete Sound",
            f"Delete '{name}' from the board?",
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        self.config["sounds"] = [
            s for s in self.config.get("sounds", []) if s.get("id") != sound_item.get("id")
        ]
        self.save_board()
        self._refresh_grid()
        self.info_label.setText(f"Deleted: {name}")

    def customize_board(self) -> None:
        selected = QColorDialog.getColor(parent=self)
        if selected.isValid():
            self.config["background_color"] = selected.name()

        set_bg_image = QMessageBox.question(
            self,
            "Board Background",
            "Do you want to select/update a board background image now?",
        )
        if set_bg_image == QMessageBox.StandardButton.Yes:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Select Board Background Image",
                "",
                "Image Files (*.png *.jpg *.jpeg *.bmp)",
            )
            if file_path:
                try:
                    copied = copy_into(file_path, BACKGROUNDS_DIR)
                    self.config["background_image"] = to_project_relative(copied) or copied
                except Exception as exc:
                    QMessageBox.critical(self, "Background", f"Failed to set background image: {exc}")

        self.save_board()
        self._apply_board_style()

    def record_sound_flow(self) -> None:
        if not self.recorder.is_recording:
            if not self._choose_recording_device():
                return
            ok, error = self.recorder.start()
            if not ok:
                QMessageBox.warning(self, "Record", error or "Unable to start recording")
                return
            self.info_label.setText("Recording... Click Record Sound again to stop.")
            return

        ok, saved_path, error = self.recorder.stop_and_save(RECORDED_SOUNDS_DIR)
        if not ok or not saved_path:
            QMessageBox.warning(self, "Record", error or "Unable to save recording")
            return

        # Use recorded filename stem as default name/label without prompting.
        name = Path(saved_path).stem
        label = name

        item = create_sound_item(
            name=name.strip(),
            button_label=label.strip(),
            file_path=to_project_relative(saved_path) or saved_path,
        )
        self.config.setdefault("sounds", []).append(item)
        self.save_board()
        self._refresh_grid()
        self.info_label.setText(f"Recorded new sound: {item['name']}")

    def _choose_recording_device(self) -> bool:
        devices, error = self.recorder.list_input_devices()
        if error:
            QMessageBox.warning(self, "Recording Device", error)
            return False

        if not devices:
            QMessageBox.warning(self, "Recording Device", "No input recording devices were found.")
            return False

        dialog = QDialog(self)
        dialog.setWindowTitle("Select Recording Device")
        dialog.resize(560, 320)

        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Choose the input device to record from:"))

        list_widget = QListWidget(dialog)
        for idx, label in devices:
            item = QListWidgetItem(f"[{idx}] {label}")
            item.setData(Qt.ItemDataRole.UserRole, idx)
            list_widget.addItem(item)

        if list_widget.count() > 0:
            list_widget.setCurrentRow(0)
        layout.addWidget(list_widget)

        btn_row = QVBoxLayout()
        use_default_btn = QPushButton("Use System Default")
        confirm_btn = QPushButton("Use Selected Device")
        cancel_btn = QPushButton("Cancel")
        btn_row.addWidget(use_default_btn)
        btn_row.addWidget(confirm_btn)
        btn_row.addWidget(cancel_btn)
        layout.addLayout(btn_row)

        def choose_default() -> None:
            self.recorder.set_input_device(None)
            dialog.accept()

        def choose_selected() -> None:
            current = list_widget.currentItem()
            if current is None:
                QMessageBox.warning(dialog, "Recording Device", "Please select a device first.")
                return
            idx = current.data(Qt.ItemDataRole.UserRole)
            self.recorder.set_input_device(int(idx) if idx is not None else None)
            dialog.accept()

        use_default_btn.clicked.connect(choose_default)
        confirm_btn.clicked.connect(choose_selected)
        cancel_btn.clicked.connect(dialog.reject)

        return dialog.exec() == QDialog.DialogCode.Accepted

    def wipe_board(self) -> None:
        confirm = QMessageBox.question(
            self,
            "Wipe Board",
            "This will clear all sounds and reset board style for the current config. Continue?",
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        self.config = default_config()
        self.save_board()
        self._refresh_grid()
        self._apply_board_style()
        self.info_label.setText("Board configuration wiped")

    def save_board_profile(self) -> None:
        suggested = self.config.get("board_name", "My Sound Board")
        board_name, ok = QInputDialog.getText(
            self,
            "Save Board As",
            "Board profile name:",
            text=suggested,
        )
        if not ok or not board_name.strip():
            return

        self.config["board_name"] = board_name.strip()
        ok_save, path, error = save_named_board(self.config, board_name.strip())
        if not ok_save:
            QMessageBox.warning(self, "Save Board", error or "Unable to save board profile")
            return

        self.save_board()
        self.info_label.setText(f"Saved board profile: {board_name.strip()} ({path})")

    def load_board_profile(self) -> None:
        boards = list_named_boards()
        if not boards:
            QMessageBox.information(self, "Load Board", "No saved board profiles found.")
            return

        board_name, ok = QInputDialog.getItem(
            self,
            "Load Board",
            "Select board profile:",
            boards,
            0,
            False,
        )
        if not ok or not board_name:
            return

        ok_load, data, error = load_named_board(board_name)
        if not ok_load or data is None:
            QMessageBox.warning(self, "Load Board", error or "Unable to load board profile")
            return

        self.config = data
        self.save_board()
        self._refresh_grid()
        self._apply_board_style()
        self.info_label.setText(f"Loaded board profile: {board_name}")
