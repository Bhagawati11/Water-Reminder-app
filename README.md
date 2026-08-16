# 💧 Water Reminder

A lightweight desktop app that reminds you to drink water with a friendly
slide-in popup — not a generic OS notification. Runs quietly in your system
tray (Windows) / menu bar (Mac), tracks your daily intake, and keeps a streak
so you actually stay consistent.

![popup preview](docs/screenshot.png)

## Features

- 🎨 Custom slide-in popup with a hand-drawn mascot (no OS notification, built from scratch with Tkinter Canvas)
- 🥤 Quick-tap logging — Sip / Half glass / Full glass, no typing needed
- 😴 Snooze — push a reminder back 5 minutes instead of dismissing it
- 🌙 Do Not Disturb hours — no popups while you're asleep (default 11 PM–7 AM)
- 🔥 Streak tracking — consecutive days you hit your daily goal, plus your best streak ever
- 🖥️ System tray icon — log water or quit without opening a window
- 📁 All data stored locally as JSON — nothing leaves your machine

## Requirements

- Python 3.10+
- Windows or macOS (Linux should mostly work too, tray icon behavior may vary)

## Setup

```bash
git clone <your-repo-url>
cd water-reminder

python -m venv myenv

# Windows
myenv\Scripts\activate

# macOS / Linux
source myenv/bin/activate

pip install -r requirements.txt
python water_reminder.py
```

The app will start silently and appear as a tray/menu bar icon — a small
blue circle. Right-click it for options.

## Configuration

Open `water_reminder.py` and adjust the `DEFAULT_DATA` dictionary near the
top:

| Setting            | Meaning                                  | Default |
|---------------------|-------------------------------------------|---------|
| `daily_goal_glasses` | Glasses per day to keep your streak alive | `8`     |
| `dnd_start_hour`     | Hour (24h) Do Not Disturb begins          | `23`    |
| `dnd_end_hour`       | Hour (24h) Do Not Disturb ends            | `7`     |

The reminder interval is set in `reminder_loop()`:
```python
time.sleep(45 * 60)  # minutes * seconds
```

Your data (history, streaks) is saved to:
- **Windows:** `C:\Users\<you>\.water_reminder\data.json`
- **macOS:** `~/.water_reminder/data.json`

## Building a standalone app (no Python required to run it)

**Windows (.exe):**
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name WaterReminder water_reminder.py
```
The finished exe will be in `dist/WaterReminder.exe`.

**macOS (.app):**
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name WaterReminder water_reminder.py
```
The finished app will be in `dist/WaterReminder.app`.

> ⚠️ PyInstaller builds for the OS it runs on — you can't build a `.app` from
> Windows or an `.exe` from a Mac. Each person needs to run the build command
> on their own machine.

## Notes for Mac users

- The tray icon appears in the menu bar instead of the system tray — this is
  expected, `pystray` handles the platform difference automatically.
- Auto-start-on-login isn't wired up yet — on Windows you can drop a shortcut
  to the `.exe` in `shell:startup`; on Mac, add it under
  **System Settings → General → Login Items**.

## Project structure

```
water-reminder/
├── water_reminder.py     # the whole app
├── requirements.txt
└── README.md
```

## License

MIT — do whatever you want with it.
