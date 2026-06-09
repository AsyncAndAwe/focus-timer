import time
import sys
import os
import json
from datetime import datetime, date

LOG_FILE = os.path.join(os.path.dirname(__file__), "sessions.json")

COLORS = {
    "red":    "\033[91m",
    "green":  "\033[92m",
    "yellow": "\033[93m",
    "blue":   "\033[94m",
    "cyan":   "\033[96m",
    "bold":   "\033[1m",
    "reset":  "\033[0m",
}

def c(color, text):
    return f"{COLORS.get(color, '')}{text}{COLORS['reset']}"

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def progress_bar(elapsed, total, width=40):
    filled = int(width * elapsed / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = int(100 * elapsed / total)
    return f"[{bar}] {pct}%"

def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            return json.load(f)
    return []

def save_session(session):
    log = load_log()
    log.append(session)
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

def show_stats():
    log = load_log()
    if not log:
        print(c("yellow", "No sessions logged yet."))
        return
    today = str(date.today())
    today_sessions = [s for s in log if s.get("date") == today]
    total_focus = sum(s["focus_minutes"] for s in log)
    today_focus = sum(s["focus_minutes"] for s in today_sessions)
    print(c("bold", "\n  ── Session History ──"))
    print(f"  Today:  {c('cyan', str(today_focus))} min across {c('cyan', str(len(today_sessions)))} session(s)")
    print(f"  All-time: {c('green', str(total_focus))} min across {c('green', str(len(log)))} session(s)")
    if log:
        print(c("bold", "\n  Recent accomplishments:"))
        for s in log[-5:][::-1]:
            note = s.get("note") or "(none)"
            print(f"  {c('yellow', s['date'])} [{s['focus_minutes']}m] — {note}")

def run_phase(label, duration_sec, color):
    start = time.time()
    try:
        while True:
            elapsed = time.time() - start
            remaining = duration_sec - elapsed
            if remaining <= 0:
                break
            clear()
            print()
            print(c("bold", f"  {label}"))
            print()
            print(f"  {c(color, progress_bar(elapsed, duration_sec))}")
            print()
            print(f"  {c('bold', fmt_time(remaining))} remaining")
            print()
            print(c("yellow", "  [Ctrl+C to pause/quit]"))
            time.sleep(0.5)
    except KeyboardInterrupt:
        clear()
        print(c("yellow", "\n  Paused. Press Enter to continue, or type 'q' to quit."))
        choice = input("  > ").strip().lower()
        if choice == "q":
            return False
        return run_phase(label, max(0, duration_sec - (time.time() - start)), color)
    return True

def notify(message):
    # Terminal bell sequence (works cross-platform)
    for _ in range(3):
        sys.stdout.write("\a")
        sys.stdout.flush()
        time.sleep(0.2)
    print(c("green", f"\n  ✓ {message}"))

def main():
    clear()
    print()
    print(c("bold", "  ┌─────────────────────────────┐"))
    print(c("bold", "  │      🍅  Focus Timer         │"))
    print(c("bold", "  └─────────────────────────────┘"))
    print()
    print("  Commands:")
    print(f"  {c('cyan', 's')} — start a session")
    print(f"  {c('cyan', 'h')} — view history")
    print(f"  {c('cyan', 'q')} — quit")
    print()

    while True:
        choice = input("  > ").strip().lower()

        if choice == "q":
            print(c("green", "\n  See you next focus session!\n"))
            break

        elif choice == "h":
            show_stats()
            print()

        elif choice == "s":
            print()
            print(f"  Focus duration in minutes? {c('yellow', '[default: 25]')}")
            raw = input("  > ").strip()
            focus_min = int(raw) if raw.isdigit() else 25

            print(f"  Short break duration in minutes? {c('yellow', '[default: 5]')}")
            raw = input("  > ").strip()
            break_min = int(raw) if raw.isdigit() else 5

            print()
            print(c("cyan", f"  Starting {focus_min}-min focus session. Go!"))
            time.sleep(1)

            ok = run_phase("🎯  FOCUS", focus_min * 60, "green")
            if not ok:
                print(c("yellow", "\n  Session cancelled.\n"))
                continue

            notify("Focus complete! Time for a break.")
            time.sleep(1)

            ok = run_phase("☕  BREAK", break_min * 60, "blue")
            if not ok:
                pass  # break cancelled is fine

            notify("Break over!")

            # Log the session
            clear()
            print()
            print(c("bold", "  Session complete!"))
            print(f"  {c('green', str(focus_min))} minutes of focus logged.")
            print()
            print("  What did you accomplish? (Enter to skip)")
            note = input("  > ").strip()

            save_session({
                "date": str(date.today()),
                "time": datetime.now().strftime("%H:%M"),
                "focus_minutes": focus_min,
                "break_minutes": break_min,
                "note": note or None,
            })

            print()
            print(c("green", "  Saved. Great work!"))
            print()
            show_stats()
            print()

        else:
            print(c("yellow", "  Type 's' to start, 'h' for history, 'q' to quit."))
