# YNCharList

A desktop tool for combining and exporting Unicode character sets, built with PyQt5 and PyQt-Fluent-Widgets.

![Screenshot](screenshot.png)

![Screenshot (Windows)](screenshot-fluent.png)

## What it does

YNCharList manages a collection of character set files stored in a `sets/` directory. You can select any combination of sets, filter by Unicode range, control how duplicates are handled, choose a sort order, and save the result to a text file in several formats.

## Requirements

- Python 3.10 or later
- PyQt5
- PyQt-Fluent-Widgets

```
pip install PyQt5 pyqt-fluent-widgets
```

## Running

```
python main.py
```

On Windows, `win.py` is recommended instead. It uses PyQt-Fluent-Widgets for a native Windows 11 look with automatic theme and accent color detection.

```
python win.py
```

## Features

- Loads character sets from `.txt` files in the `sets/` directory (one character per line)
- Multi-select with checkboxes; drag-and-drop to reorder sets
- Search filter for the set list
- Unicode range filter with quick presets (All, 1-5K, 1-10K, ASCII)
- Duplicate handling modes: only common characters, unique, or all
- Sort modes: original order or Unicode code point order
- Output formats: one per line, comma-separated, space-separated, JSON array
- Live preview of the combined character list with character count
- Full-screen preview with pagination and search for large lists
- Copy preview to clipboard
- Output directory persisted between sessions
- Interface available in Turkish, English, French, Spanish, Italian and Russian
- Language preference saved between sessions

The `win.py` version additionally supports:

- Automatic Windows system theme detection (light / dark / auto)
- Theme preference saved between sessions
- Windows accent color applied automatically

## Set file format

Each set is a plain UTF-8 text file with one character per line. Place set files in the `sets/` directory, or use the Add Set button to import them.

## Notes

- The `win.py` file uses PyQt-Fluent-Widgets for a modern Windows 11 look.
- The `main.py` file is a plain PyQt5 fallback with no external widget dependencies beyond PyQt5 itself.
