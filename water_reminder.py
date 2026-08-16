import tkinter as tk

import json
import os
from datetime import date, timedelta

import pystray
from PIL import Image, ImageDraw

APP_DIR = os.path.join(os.path.expanduser("~"), r"water-reminder")
DATA_FILE = os.path.join(APP_DIR, "data.json")
print("DATA_FILE path:", DATA_FILE)

DEFAULT_DATA = {
    "daily_goal_glasses": 8,
    "history": {},              # {"2026-08-16": total_glasses_float}
    "current_streak": 0,
    "best_streak": 0,
    "last_streak_date": None,
    "dnd_start_hour": 23,   # 11 PM
    "dnd_end_hour": 7,      # 7 AM
}

AMOUNT_TO_GLASSES = {"sip": 0.25, "half glass": 0.5, "full glass": 1.0}


def load_data():
    os.makedirs(APP_DIR, exist_ok=True)
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                saved = json.load(f)
            return {**DEFAULT_DATA, **saved}
        except (json.JSONDecodeError, OSError):
            pass
    return dict(DEFAULT_DATA)


def save_data():
    os.makedirs(APP_DIR, exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


data = load_data()
today_str = str(date.today())
data["history"].setdefault(today_str, 0)

root = tk.Tk()
root.withdraw()   # hide the main window — we don't need it visible

def log_and_close(popup, amount):
    global today_str
    today_str = str(date.today())   # in case app's been open across midnight
    data["history"][today_str] = data["history"].get(today_str, 0) + AMOUNT_TO_GLASSES[amount]

    if data["history"][today_str] >= data["daily_goal_glasses"]:
        mark_goal_hit_today()

    save_data()
    print(f"Logged: {amount} | Today total: {data['history'][today_str]} glasses")
    popup.destroy()

def snooze_popup(popup):
    popup.destroy()
    root.after(5 * 60 * 1000, show_popup)   # come back in 5 minutes

from datetime import datetime

def is_dnd_active():
    now_hour = datetime.now().hour
    start, end = data["dnd_start_hour"], data["dnd_end_hour"]
    if start < end:
        return start <= now_hour < end
    else:
        # DND window wraps past midnight, e.g. 23 -> 7
        return now_hour >= start or now_hour < end

def mark_goal_hit_today():
    if data["last_streak_date"] == today_str:
        return  # already counted today, don't double-increment
    yesterday_str = str(date.today() - timedelta(days=1))
    if data["last_streak_date"] == yesterday_str:
        data["current_streak"] += 1
    else:
        data["current_streak"] = 1
    data["last_streak_date"] = today_str
    data["best_streak"] = max(data["best_streak"], data["current_streak"])

def draw_water_drop_mascot(canvas, cx, cy, size=40):
    r = size
    # Teardrop body: a point at top, rounded bottom — smooth=True curves it into a drop shape
    points = [
        cx, cy - r * 1.5,          # tip (top point)
        cx + r * 0.9, cy - r * 0.2,
        cx + r, cy + r * 0.6,
        cx, cy + r,                # bottom point
        cx - r, cy + r * 0.6,
        cx - r * 0.9, cy - r * 0.2,
    ]
    canvas.create_polygon(points, smooth=True, fill="#64B5F6", outline="#1565C0", width=2)

    # A lighter highlight blob (gives it a "shiny" look)
    canvas.create_oval(cx - r*0.35, cy - r*0.1, cx - r*0.05, cy + r*0.25,
                        fill="#BBDEFB", outline="")

    # Eyes
    eye_y = cy + r * 0.15
    canvas.create_oval(cx - r*0.35, eye_y - 4, cx - r*0.35 + 8, eye_y + 4, fill="black")
    canvas.create_oval(cx + r*0.15, eye_y - 4, cx + r*0.15 + 8, eye_y + 4, fill="black")

    # Blush cheeks
    canvas.create_oval(cx - r*0.55, eye_y + 6, cx - r*0.55 + 10, eye_y + 12, fill="#FFAB91", outline="")
    canvas.create_oval(cx + r*0.35, eye_y + 6, cx + r*0.35 + 10, eye_y + 12, fill="#FFAB91", outline="")

    # Smile
    canvas.create_arc(cx - r*0.2, eye_y + 6, cx + r*0.2, eye_y + 20,
                       start=200, extent=140, style="arc", outline="black", width=2)

def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=20, **kwargs):
    points = [
        x1+radius, y1, x2-radius, y1, x2, y1, x2, y1+radius,
        x2, y2-radius, x2, y2, x2-radius, y2, x1+radius, y2,
        x1, y2, x1, y2-radius, x1, y1+radius, x1, y1,
    ]
    canvas.create_polygon(points, smooth=True, **kwargs)

def fade_in(window, alpha=0.0):
    if alpha < 1.0:
        alpha += 0.1
        window.attributes("-alpha", alpha)
        window.after(20, lambda: fade_in(window, alpha))

def show_popup():
    popup = tk.Toplevel(root)
    popup.overrideredirect(True)
    popup.attributes("-topmost", True)
    popup.attributes("-alpha", 0.0)

    width, height = 340, 160
    screen_w = popup.winfo_screenwidth()
    screen_h = popup.winfo_screenheight()
    x = screen_w - width - 20
    y = screen_h - height - 60
    popup.geometry(f"{width}x{height}+{x}+{y}")

    canvas = tk.Canvas(popup, width=width, height=height, highlightthickness=0, bg="white")
    canvas.pack(fill="both", expand=True)
    draw_rounded_rect(canvas, 0, 0, width, height, radius=20, fill="#1976D2")
    draw_water_drop_mascot(canvas, cx=55, cy=55, size=32)

    #label = tk.Label(popup, text="Time to drink water 💧", font=("Segoe UI", 12))
    #label.pack(expand=True)

    label = tk.Label(canvas, text=" Time to drink water", font=("Segoe UI", 13, "bold"),
                      bg="#1976D2", fg="white")
    canvas.create_window(width // 2 + 25, 35, window=label)

    btn_frame = tk.Frame(canvas, bg="#1976D2")
    canvas.create_window(width // 2 + 25, 100, window=btn_frame)

    def styled_button(parent, text, bg, command):
       return tk.Button(parent, text=text, width=7, bg=bg, fg="white",
                      relief="flat", font=("Segoe UI", 9, "bold"), command=command)

    styled_button(btn_frame, "Sip", "#42A5F5", lambda: log_and_close(popup, "sip")).pack(side="left", padx=3)
    styled_button(btn_frame, "Half", "#1E88E5", lambda: log_and_close(popup, "half glass")).pack(side="left", padx=3)
    styled_button(btn_frame, "Full", "#1565C0", lambda: log_and_close(popup, "full glass")).pack(side="left", padx=3)
    styled_button(btn_frame, "Snooze", "#90A4AE", lambda: snooze_popup(popup)).pack(side="left", padx=3)

    fade_in(popup)
    popup.after(15000, popup.destroy)

import threading
import time

def reminder_loop():
    while True:
        time.sleep(45*60)
        if not is_dnd_active():
            root.after(0, show_popup)

t = threading.Thread(target=reminder_loop, daemon=True)
t.start()

def make_tray_icon_image():
    img = Image.new("RGB", (64, 64), "white")
    d = ImageDraw.Draw(img)
    d.ellipse((16, 8, 48, 56), fill="#2196F3")
    return img


def on_tray_log_now(icon, item):
    root.after(0, show_popup)


def on_tray_quit(icon, item):
    icon.stop()
    root.after(0, root.destroy)


def run_tray_icon():
    menu = pystray.Menu(
        pystray.MenuItem("Log water now", on_tray_log_now),
        pystray.MenuItem("Quit", on_tray_quit),
    )
    icon = pystray.Icon("water_reminder", make_tray_icon_image(), "Water Reminder", menu)
    icon.run()


tray_thread = threading.Thread(target=run_tray_icon, daemon=True)
tray_thread.start()

root.mainloop()