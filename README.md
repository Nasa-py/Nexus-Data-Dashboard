<div align="center">

```
███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

**Personal Data Dashboard — Cyberpunk Edition**

[![Python](https://img.shields.io/badge/Python-3.x-00f5ff?style=for-the-badge&logo=python&logoColor=white&labelColor=070b14)](https://python.org)
[![Tkinter](https://img.shields.io/badge/Tkinter-GUI-ff2d78?style=for-the-badge&logoColor=white&labelColor=070b14)](https://docs.python.org/3/library/tkinter.html)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-Charts-00ff9d?style=for-the-badge&logoColor=white&labelColor=070b14)](https://matplotlib.org)
[![License](https://img.shields.io/badge/License-MIT-ffd700?style=for-the-badge&labelColor=070b14)](LICENSE)

*Visualize · Organize · Analyze — Your files, your way.*

</div>

---

## What is NEXUS?

NEXUS is a **cyberpunk-themed desktop dashboard** built entirely in Python. It lets you scan any folder on your system, visualize file statistics with neon-styled charts, auto-organize your files into categories, and export detailed analysis reports — all from a polished dark GUI with animated particle effects and glowing neon widgets.

No web server. No Electron. Just pure Python running fast on your machine.

---

## Features

| Feature | Description |
|---|---|
| **Folder Scanner** | Scans any directory in a background thread — counts file types, sizes, and totals without freezing the UI |
| **Neon Charts** | Live donut chart, gradient histogram, and horizontal bar chart rendered with Matplotlib |
| **Auto-Organizer** | One-click sorting into `_Images`, `_Documents`, `_Videos`, `_Audio`, `_Code`, `_Archives`, `_Executables`, `_Others` |
| **Live Stat Cards** | 5 neon cards showing total files, total size, unique types, average size, and largest file |
| **Operation Log** | Color-coded console with `[OK]` / `[WARN]` / `[ERR]` timestamps for every action |
| **Report Export** | Exports a `.txt` analysis report with per-type breakdowns and usage percentages |
| **Animated Header** | 30 floating neon particles drifting across the header canvas at 25fps |
| **Pulsing Title** | NEXUS title slowly pulses between shades of cyan via `root.after()` loop |
| **Live Clock** | Real-time timestamp ticking in the top-right corner of the header |

---

## Screenshots

## Screenshots

![NEXUS Dashboard](GUI.png)

---

## Project Structure

```
nexus-dashboard/
│
├── dashboard_cool.py      # Main application file
└── README.md              # You are here
```

---

## Custom Widgets

NEXUS doesn't use standard ttk widgets. Everything is custom-built:

```
GlowButton       Canvas-drawn button with corner brackets + hover glow effect
NeonEntry        Entry field with glowing cyan underline border
AnimatedCanvas   Header with 30 live floating neon particles
StatCard         Neon info card with colored accent bar + live value update
ModernDashboard  Main app class — wires all components together
```

---

## Installation

### 1. Clone the repo

```bash
git clone https://github.com/Nasa-py/nexus-dashboard.git
cd nexus-dashboard
```

### 2. Install dependencies

```bash
pip install matplotlib
```

> Tkinter comes bundled with Python on most systems. If it's missing:
> - **Windows** — reinstall Python and check "tcl/tk" during setup
> - **Linux** — run `sudo apt install python3-tk`
> - **macOS** — run `brew install python-tk`

### 3. Run it

```bash
python dashboard_cool.py
```

---

## Usage

```
1.  Launch the app
2.  Click  BROWSE  to pick any folder  (default: ~/Downloads)
3.  Click  SCAN    to analyze it
4.  View charts in the Visualizations tab
5.  Check live stats in the Statistics tab
6.  Click  ORGANIZE  to auto-sort files into subfolders
7.  Click  REPORT   to export a .txt analysis report
```

---

## File Categories (Auto-Organizer)

| Folder | Extensions |
|---|---|
| `_Images` | `.jpg` `.jpeg` `.png` `.gif` `.bmp` `.svg` `.webp` |
| `_Documents` | `.pdf` `.doc` `.docx` `.txt` `.xlsx` `.pptx` `.odt` |
| `_Videos` | `.mp4` `.avi` `.mkv` `.mov` `.wmv` `.flv` |
| `_Audio` | `.mp3` `.wav` `.flac` `.aac` `.ogg` `.m4a` |
| `_Archives` | `.zip` `.rar` `.7z` `.tar` `.gz` |
| `_Code` | `.py` `.js` `.html` `.css` `.java` `.cpp` `.c` `.json` |
| `_Executables` | `.exe` `.msi` `.dmg` `.app` `.deb` |
| `_Others` | everything else |

---

## Color Palette

```python
BG_DEEP    = "#070b14"   # near-black background
BG_PANEL   = "#0d1525"   # dark navy panels
NEON_CYAN  = "#00f5ff"   # primary neon  ■
NEON_PINK  = "#ff2d78"   # accent neon   ■
NEON_GREEN = "#00ff9d"   # success       ■
NEON_GOLD  = "#ffd700"   # highlight     ■
PURPLE     = "#aa88ff"   # extra accent  ■
```

---

## Requirements

```
Python     3.7+
matplotlib (pip install matplotlib)
tkinter    (bundled with Python)
os         (stdlib)
shutil     (stdlib)
pathlib    (stdlib)
threading  (stdlib)
collections(stdlib)
```

---

## Known Issues / Notes

- On **Windows**, the app must be saved and run with **UTF-8 encoding** — the file already has `# -*- coding: utf-8 -*-` at the top to handle this
- The **Auto-Organizer moves files permanently** — always confirm before running it on important folders
- Very large folders (10,000+ files) may take a few seconds to scan — the UI stays responsive thanks to threading
- Charts only render after a scan is completed

---

## Tech Stack

```
Language   Python 3.x
GUI        Tkinter  +  custom Canvas widgets
Charts     Matplotlib (FigureCanvasTkAgg embedded in Tkinter)
Threading  threading.Thread  (daemon=True for background scanning)
File I/O   os  shutil  pathlib  collections.Counter
Export     UTF-8 encoded .txt report
```

---

## How It Works (Flow)

```
  [Launch]  -->  [Select Folder]  -->  [Scan Thread]
                                            |
                              os.listdir() + Counter + sizes
                                            |
                                    [root.after(0, ...)]
                                            |
                              [Update Charts + Stat Cards]
                                            |
                          [Organize via shutil.move()]  OR
                          [Export UTF-8 .txt Report]
```

---

## Contributing

Pull requests are welcome! If you want to add features or improve the UI, feel free to fork and submit a PR.

```bash
git fork https://github.com/Nasa-py/nexus-dashboard.git
git checkout -b feature/your-feature
git commit -m "add: your feature"
git push origin feature/your-feature
```

---

## License

```
MIT License — free to use, modify, and distribute.
```

---

<div align="center">

Made with love by **Nasa.py**

*Built with Python · Powered by neon*

</div>
