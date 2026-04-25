# Development Plan: Lightweight Python Sound Board Standalone App

## Goal

Build a simple standalone desktop sound board app in Python where users can:

- Upload MP3 files.
- Play sounds by pressing buttons.
- Rename sounds and button labels.
- Record audio directly into the app and save it as a playable sound.
- Customize button colors, board colors, background colors, and images.
- Add images/icons for individual sounds.
- Save the sound board layout so it persists between sessions.
- Package the app as a standalone executable.

---

## 1. Recommended Tech Stack

### GUI Framework: PySide6

Use **PySide6** because it is modern, lightweight enough, visually customizable, and good for standalone desktop apps.

### Why PySide6?

- Cleaner UI than Tkinter.
- Supports buttons, images, layouts, dialogs, color pickers, drag-and-drop, and custom styling.
- Works well with PyInstaller for standalone `.exe` builds.
- Can use Qt stylesheets, which feel similar to CSS.

### Audio Playback

Use:

```python
pygame
```

or:

```python
sounddevice + soundfile
```

Recommended playback library: **pygame**.

For a simple sound board, `pygame.mixer` is good enough.

Pros:

- Easy MP3 playback.
- Low setup complexity.
- Can play multiple sounds.
- Simple API.

### Audio Recording

Use:

```python
sounddevice
soundfile
```

These allow recording from the user’s microphone and saving the recording as a `.wav` file.

You can later support MP3 conversion if needed, but for the MVP, saving recordings as `.wav` is simpler and more reliable.

### App Packaging

Use:

```python
pyinstaller
```

To create a standalone executable.

---

## 2. MVP Feature Set

The first version should be intentionally simple.

### Sound Management

Users can:

- Add/upload an MP3 or WAV file.
- Rename the sound.
- Rename the button label.
- Delete a sound.
- Play the sound by clicking its button.

### Recording

Users can:

- Click “Record”.
- Speak/play audio into their microphone.
- Click “Stop”.
- Name the recording.
- Save it as a new sound button.

### Customization

Users can:

- Change each button’s color.
- Change the overall board background color.
- Upload a background image.
- Upload an image/icon for each sound button.

### Persistence

The app should save:

- Sound names.
- Button labels.
- File paths.
- Button colors.
- Button image paths.
- Board background color.
- Board background image.
- Sound board layout.

Use a local JSON file for this.

Example:

```json
{
  "board_name": "My Sound Board",
  "background_color": "#1f1f1f",
  "background_image": "assets/backgrounds/bg1.png",
  "sounds": [
    {
      "id": "sound_001",
      "name": "Airhorn",
      "button_label": "AIRHORN",
      "file_path": "sounds/airhorn.mp3",
      "button_color": "#ffcc00",
      "image_path": "assets/images/airhorn.png"
    }
  ]
}
```

---

## 3. Suggested Project Structure

```text
soundboard_app/
│
├── main.py
├── requirements.txt
├── README.md
│
├── app/
│   ├── __init__.py
│   ├── main_window.py
│   ├── sound_button.py
│   ├── audio_player.py
│   ├── audio_recorder.py
│   ├── storage.py
│   ├── settings.py
│   └── styles.py
│
├── data/
│   └── board_config.json
│
├── sounds/
│   ├── uploaded/
│   └── recorded/
│
├── assets/
│   ├── icons/
│   ├── button_images/
│   └── backgrounds/
│
└── build/
```

---

## 4. Core App Architecture

## Main Components

### `main.py`

Starts the app.

Responsibilities:

- Initialize the PySide6 app.
- Load the main window.
- Start the event loop.

---

### `main_window.py`

Controls the main user interface.

Responsibilities:

- Display the sound board grid.
- Add new sound buttons.
- Open customization dialogs.
- Open recording controls.
- Load saved sounds from JSON.
- Save layout changes.

---

### `sound_button.py`

Represents each individual sound button.

Responsibilities:

- Show button label.
- Display image/icon if one is added.
- Play sound when clicked.
- Open edit menu on right-click.
- Allow button color/image changes.

---

### `audio_player.py`

Handles playback.

Responsibilities:

- Load a sound file.
- Play sound.
- Stop sound.
- Set volume.
- Handle playback errors.

---

### `audio_recorder.py`

Handles microphone recording.

Responsibilities:

- Start recording.
- Stop recording.
- Save recording to file.
- Return new file path to app.

---

### `storage.py`

Handles saving and loading app data.

Responsibilities:

- Read `board_config.json`.
- Write updates to `board_config.json`.
- Copy uploaded MP3s into the app’s local `sounds/uploaded/` folder.
- Save recorded sounds into `sounds/recorded/`.

---

### `styles.py`

Handles visual styling.

Responsibilities:

- Generate PySide6 stylesheets.
- Apply board colors.
- Apply button colors.
- Apply background images.

---

## 5. User Interface Layout

## Main Window

The app should have a simple layout:

```text
------------------------------------------------
| File | Add Sound | Record | Customize Board |
------------------------------------------------
|                                              |
|        [ Sound 1 ] [ Sound 2 ] [ Sound 3 ]   |
|        [ Sound 4 ] [ Sound 5 ] [ Sound 6 ]   |
|        [ Sound 7 ] [ Sound 8 ] [ Sound 9 ]   |
|                                              |
------------------------------------------------
```

## Main Controls

### Top Toolbar

Buttons:

- **Add Sound**
- **Record Sound**
- **Customize Board**
- **Save**
- **Settings**

### Sound Button Grid

Each sound is represented as a button.

Each button can show:

- Label text
- Optional image
- Custom color

### Right-Click Menu on Sound Button

Options:

- Play
- Rename sound
- Rename button
- Change button color
- Upload/change image
- Replace audio file
- Delete sound

---

## 6. Important UX Decisions

## Keep It Lightweight

Avoid overbuilding the first version.

Do not include:

- Cloud sync
- Accounts/login
- Advanced audio editing
- Multi-track editing
- Timeline editing
- Complex themes
- Database server

Use:

- Local files
- JSON storage
- Simple folder structure
- Single-window GUI

## Make Sound Buttons Large

This is a sound board, so buttons should be large and easy to click.

Recommended button size:

```text
160px wide x 120px tall
```

## Use a Grid Layout

The board should automatically arrange sounds in a grid.

Example:

- 3 columns by default
- Auto-wrap as sounds are added
- Later version can support drag-and-drop ordering

---

## 7. Data Model

Each sound should be stored as an object.

```python
SoundItem = {
    "id": str,
    "name": str,
    "button_label": str,
    "file_path": str,
    "button_color": str,
    "image_path": str | None,
    "volume": float
}
```

The board itself should have settings.

```python
BoardConfig = {
    "board_name": str,
    "background_color": str,
    "background_image": str | None,
    "sounds": list[SoundItem]
}
```

---

## 8. Development Phases

## Phase 1: Basic Sound Board MVP

### Objective

Create a working app that can upload and play sounds.

### Build

- Create PySide6 main window.
- Add toolbar.
- Add “Add Sound” button.
- Let user upload MP3/WAV.
- Copy uploaded file into app folder.
- Create a button for the sound.
- Play sound when button is clicked.
- Save sound metadata to JSON.
- Load saved sounds when app opens.

### Deliverable

A working local sound board with persistent buttons.

---

## Phase 2: Rename and Delete Sounds

### Objective

Let users manage their sounds.

### Build

- Add right-click menu to each sound button.
- Add rename sound option.
- Add rename button label option.
- Add delete sound option.
- Update JSON after changes.

### Deliverable

Users can add, rename, and remove sounds.

---

## Phase 3: Recording Feature

### Objective

Let users record directly into the app.

### Build

- Add “Record Sound” toolbar button.
- Open a small recording dialog.
- Add Start Recording button.
- Add Stop Recording button.
- Save recording as `.wav`.
- Ask user to name the recording.
- Add recording as a new sound button.
- Save to JSON.

### Deliverable

Users can record audio and immediately turn it into a sound board button.

---

## Phase 4: Color Customization

### Objective

Let users personalize the board.

### Build

- Add board background color picker.
- Add button color picker.
- Save board color to JSON.
- Save each button color to JSON.
- Apply colors on app launch.

### Deliverable

User can customize the app visually.

---

## Phase 5: Images and Backgrounds

### Objective

Support button images and board background images.

### Build

- Allow image upload for each sound button.
- Allow background image upload for the whole board.
- Copy images into local assets folder.
- Show images on buttons.
- Save image paths to JSON.
- Apply images on launch.

### Deliverable

Each sound can have a custom image, and the board can have a background image.

---

## Phase 6: Standalone Packaging

### Objective

Turn the app into a standalone executable.

### Build

Use PyInstaller:

```bash
pyinstaller --onefile --windowed main.py
```

For a folder-based build that works better with assets:

```bash
pyinstaller --windowed main.py
```

Recommended first packaging approach:

```bash
pyinstaller --windowed --name "Pluronium Sound Boarder" main.py
```

### Deliverable

A standalone desktop app that can be opened without running Python manually.

---

## 9. Recommended Python Libraries

Create a `requirements.txt` file:

```txt
PySide6
pygame
sounddevice
soundfile
numpy
```

Optional later:

```txt
pydub
```

Use `pydub` only if you want to convert recorded `.wav` files into `.mp3`.

---

## 10. MVP Timeline

## Day 1: App Shell

- Create project structure.
- Build PySide6 main window.
- Add toolbar.
- Add empty sound grid.
- Create JSON load/save system.

## Day 2: Upload and Playback

- Add MP3/WAV upload.
- Copy files into local sounds folder.
- Create playable sound buttons.
- Save sounds to config.
- Load existing sounds on startup.

## Day 3: Editing

- Add right-click menu.
- Rename sound.
- Rename button label.
- Delete sound.
- Add button color picker.

## Day 4: Recording

- Add recording dialog.
- Record microphone input.
- Save recordings.
- Add recorded sound as button.

## Day 5: Images and Backgrounds

- Add button images.
- Add board background image.
- Add board background color.
- Polish layout.

## Day 6: Packaging

- Package with PyInstaller.
- Test on clean machine.
- Fix asset path issues.
- Create release folder.

---

## 11. MVP App Behavior

## Adding a Sound

1. User clicks **Add Sound**.
2. File dialog opens.
3. User selects MP3 or WAV.
4. App copies file to local folder.
5. User enters sound name and button label.
6. New button appears on board.
7. Config saves automatically.

## Playing a Sound

1. User clicks a sound button.
2. App plays the audio.
3. Button gives visual feedback while playing.

## Recording a Sound

1. User clicks **Record Sound**.
2. Recording dialog opens.
3. User clicks **Start Recording**.
4. User clicks **Stop Recording**.
5. App saves file.
6. User names the recording.
7. New sound button appears.

## Customizing a Sound

1. User right-clicks a sound button.
2. User selects customization option.
3. App updates button.
4. Config saves automatically.

---

## 12. Nice-to-Have Features for Version 2

Once the MVP works, add:

- Drag-and-drop button reordering.
- Multiple sound boards.
- Hotkeys for each sound.
- Volume slider per sound.
- Global volume control.
- Stop all sounds button.
- Loop sound option.
- Fade in/out option.
- Search sounds.
- Categories/folders.
- Export/import sound board packs.
- Animated button effects.
- Dark/light themes.
- Recent sounds list.
- MIDI controller support.
- Stream Deck support.

---

## 13. Key Technical Risks

## MP3 Playback Issues

Some systems may have codec issues. `pygame` usually handles MP3, but WAV is safer.

Recommendation:

- Support both MP3 and WAV.
- Save recordings as WAV.
- Allow uploaded MP3s.

## PyInstaller Asset Paths

When packaged, file paths can break.

Solution:

- Use a helper function to determine the app data directory.
- Store user-uploaded files outside the bundled executable.
- Use a local writable folder such as:

```text
Documents/Pluronium Sound Boarder/
```

or:

```text
AppData/Local/Pluronium Sound Boarder/
```

## Recording Device Issues

Some users may have multiple microphones.

MVP:

- Use the system default input device.

Version 2:

- Add microphone selection.

---

## 14. Recommended MVP Build Strategy

Start with this order:

1. Build the GUI shell.
2. Add upload sound.
3. Add playback.
4. Add save/load JSON.
5. Add rename/delete.
6. Add recording.
7. Add colors.
8. Add images.
9. Package as executable.

Do not start with themes, images, drag-and-drop, or hotkeys. Get the core sound board working first.

---

## 15. Final MVP Definition

The MVP is complete when:

- The app opens as a standalone desktop GUI.
- The user can upload an MP3 or WAV.
- The uploaded sound becomes a button.
- Clicking the button plays the sound.
- The user can rename the sound and button.
- The user can record from their microphone.
- The recording becomes a new sound button.
- The user can change button colors.
- The user can change the board background color.
- The user can upload images for sound buttons.
- The user can upload a board background image.
- The app remembers everything after closing and reopening.
