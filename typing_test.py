
#!/usr/bin/env python3
"""
Typing Speed Test
-----------------
Terminal-based WPM test with live feedback, accuracy tracking,
and personal best persistence.
"""
 
import sys
import msvcrt
import time
import json
import random
import os
from pathlib import Path
 
# ── ANSI color codes ──────────────────────────────────────────────────────────
RESET   = "\033[0m"
BOLD    = "\033[1m"
DIM     = "\033[2m"
GREEN   = "\033[92m"
RED     = "\033[91m"
YELLOW  = "\033[93m"
CYAN    = "\033[96m"
WHITE   = "\033[97m"
BG_RED  = "\033[41m"
 
def clr(text, *codes):
    return "".join(codes) + text + RESET
 
# ── Word bank (no external files needed) ─────────────────────────────────────
SENTENCES = [
    "the quick brown fox jumps over the lazy dog",
    "pack my box with five dozen liquor jugs",
    "how vexingly quick daft zebras jump",
    "sphinx of black quartz judge my vow",
    "two driven jocks help fax my big quiz",
    "the five boxing wizards jump quickly",
    "bright copper kettles and warm woolen mittens",
    "she sells seashells by the seashore",
    "to be or not to be that is the question",
    "all that glitters is not gold",
    "a journey of a thousand miles begins with a single step",
    "the only way to do great work is to love what you do",
    "in the middle of every difficulty lies opportunity",
    "life is what happens when you are busy making other plans",
    "you miss one hundred percent of the shots you never take",
    "success is not final failure is not fatal it is the courage to continue",
    "the best time to plant a tree was twenty years ago the second best time is now",
    "simplicity is the ultimate sophistication",
    "well behaved women seldom make history",
    "be the change you wish to see in the world",
    "code is like humor when you have to explain it it is not that good",
    "first solve the problem then write the code",
    "experience is the name everyone gives to their mistakes",
    "the function of good software is to make the complex appear simple",
    "programs must be written for people to read and only incidentally for machines",
    "any fool can write code that a computer can understand",
    "walking on water and developing software from a specification are easy if both are frozen",
    "the most disastrous thing that you can ever learn is your first programming language",
    "software is a great combination between artistry and engineering",
    "the best error message is the one that never shows up",
]
 
PB_FILE = Path.home() / ".typing_test_pb.json"
 
# ── Personal best persistence ─────────────────────────────────────────────────
def load_pb() -> dict:
    if PB_FILE.exists():
        try:
            return json.loads(PB_FILE.read_text())
        except Exception:
            pass
    return {}
 
def save_pb(pb: dict):
    PB_FILE.write_text(json.dumps(pb, indent=2))
 
# ── Raw keypress reader ───────────────────────────────────────────────────────
import msvcrt

def read_char() -> str:
    """Read a single character on Windows."""
    ch = msvcrt.getch()

    # Special keys (arrows, function keys, etc.)
    if ch in (b'\x00', b'\xe0'):
        msvcrt.getch()
        return ""

    # ESC
    if ch == b'\x1b':
        return "\x1b"

    # Enter
    if ch == b'\r':
        return "\r"

    # Backspace
    if ch == b'\x08':
        return "\b"

    try:
        return ch.decode("utf-8")
    except UnicodeDecodeError:
        return ""
 
# ── Terminal helpers ──────────────────────────────────────────────────────────
def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()
 
def move_to_col(col: int):
    sys.stdout.write(f"\033[{col}G")
 
def hide_cursor():
    sys.stdout.write("\033[?25l")
 
def show_cursor():
    sys.stdout.write("\033[?25h")
 
def print_flush(*args, **kwargs):
    print(*args, **kwargs)
    sys.stdout.flush()
 
# ── Render the prompt line with color coding ──────────────────────────────────
def render_line(target: str, typed: str):
    """
    Renders:
      - correctly typed chars → green
      - incorrectly typed chars → red background
      - cursor position → white underscore
      - untyped chars → dim
    """
    out = []
    for i, ch in enumerate(target):
        if i < len(typed):
            if typed[i] == ch:
                out.append(clr(ch, GREEN))
            else:
                # Show what should be there, highlighted red
                out.append(clr(ch, BG_RED, WHITE, BOLD))
        elif i == len(typed):
            # Cursor position
            display = "▏" if ch == " " else ch
            out.append(clr(display, CYAN, BOLD))
        else:
            out.append(clr(ch, DIM))
    return "".join(out)
 
# ── Live WPM calculation ──────────────────────────────────────────────────────
def calc_wpm(chars_correct: int, elapsed: float) -> float:
    if elapsed < 0.5:
        return 0.0
    return (chars_correct / 5) / (elapsed / 60)
 
def calc_accuracy(typed: str, target: str) -> float:
    if not typed:
        return 100.0
    correct = sum(1 for a, b in zip(typed, target) if a == b)
    return (correct / len(typed)) * 100
 
# ── Header / footer renderers ─────────────────────────────────────────────────
def print_header(pb: dict):
    clear_screen()
    print_flush(clr("  ╔══════════════════════════════╗", CYAN))
    print_flush(clr("  ║    ⌨  TYPING SPEED TEST  ⌨   ║", CYAN, BOLD))
    print_flush(clr("  ╚══════════════════════════════╝", CYAN))
 
    if pb:
        wpm_str = f"{pb['wpm']:.1f} WPM"
        acc_str = f"{pb['accuracy']:.1f}%"
        pb_str = f"  Best: {clr(wpm_str, YELLOW, BOLD)}  |  Accuracy: {clr(acc_str, YELLOW)}  |  {pb['date']}"
    else:
        pb_str = f"  {clr('No personal best yet — set one now!', DIM)}"
    print_flush(pb_str)
    print_flush()
 
def print_footer(wpm: float, accuracy: float, elapsed: float):
    print_flush()
    bar_width = 20
    acc_filled = int(accuracy / 100 * bar_width)
    acc_bar = clr("█" * acc_filled, GREEN) + clr("░" * (bar_width - acc_filled), DIM)
 
    print_flush(f"  WPM      {clr(f'{wpm:6.1f}', CYAN, BOLD)}")
    print_flush(f"  Accuracy {clr(f'{accuracy:5.1f}%', CYAN, BOLD)}  [{acc_bar}]")
    print_flush(f"  Time     {clr(f'{elapsed:5.1f}s', DIM)}")
 
# ── Main test loop ────────────────────────────────────────────────────────────
def run_test(pb: dict) -> dict | None:
    """Run one typing test. Returns result dict or None if user quit."""
    target = random.choice(SENTENCES)
 
    print_header(pb)
    print_flush(f"  {clr('Type the sentence below. Press ESC to quit.', DIM)}")
    print_flush()
    print_flush(f"  {render_line(target, '')}")
    print_flush()
    print_flush(f"  {clr('[ Start typing when ready ]', DIM)}", end="", flush=True)
 
    typed = ""
    start_time = None
    errors_total = 0
 
    hide_cursor()
    try:
        while True:
            ch = read_char()
 
            # Quit
            if ch in ("\x1b", "\x03"):  # ESC or Ctrl-C
                show_cursor()
                return None
 
            # Start timer on first keypress
            if start_time is None and ch:
                start_time = time.time()
 
            # Backspace
            if ch in ("\x7f", "\b"):
                if typed:
                    typed = typed[:-1]
            elif ch == "\r" or ch == "\n":
                # Only accept Enter if test is complete
                if len(typed) >= len(target):
                    break
            elif ch and len(typed) < len(target):
                if ch != target[len(typed)]:
                    errors_total += 1
                typed += ch
 
                # Auto-complete when all chars typed correctly
                if typed == target:
                    break
 
            elapsed = (time.time() - start_time) if start_time else 0
            live_wpm = calc_wpm(
                sum(1 for a, b in zip(typed, target) if a == b),
                elapsed
            )
 
            # Re-render
            sys.stdout.write(f"\033[3A")   # move up 3 lines
            sys.stdout.write("\033[K")
            print_flush(f"  {render_line(target, typed)}")
            sys.stdout.write("\033[K")
            print_flush()
            sys.stdout.write("\033[K")
            if start_time:
                print_flush(
                    f"  WPM: {clr(f'{live_wpm:.0f}', CYAN, BOLD)}   "
                    f"Errors: {clr(str(errors_total), RED if errors_total else DIM)}   ",
                    end="", flush=True
                )
            else:
                print_flush(f"  {clr('[ Start typing when ready ]', DIM)}", end="", flush=True)
 
    finally:
        show_cursor()
 
    if start_time is None:
        return None
 
    elapsed = time.time() - start_time
    accuracy = calc_accuracy(typed, target)
    wpm = calc_wpm(sum(1 for a, b in zip(typed, target) if a == b), elapsed)
 
    return {"wpm": wpm, "accuracy": accuracy, "elapsed": elapsed, "errors": errors_total}
 
# ── Results screen ────────────────────────────────────────────────────────────
def show_results(result: dict, pb: dict) -> dict:
    wpm      = result["wpm"]
    accuracy = result["accuracy"]
    elapsed  = result["elapsed"]
 
    is_new_pb = (not pb) or (wpm > pb["wpm"])
 
    clear_screen()
    print_flush()
    print_flush(clr("  ╔══════════════════════════════╗", CYAN))
    print_flush(clr("  ║         RESULTS  📊           ║", CYAN, BOLD))
    print_flush(clr("  ╚══════════════════════════════╝", CYAN))
    print_flush()
 
    print_footer(wpm, accuracy, elapsed)
 
    if is_new_pb:
        print_flush()
        print_flush(clr("  🏆  NEW PERSONAL BEST!", YELLOW, BOLD))
        from datetime import datetime
        new_pb = {
            "wpm": round(wpm, 1),
            "accuracy": round(accuracy, 1),
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        save_pb(new_pb)
        return new_pb
    else:
        print_flush()
        pb_wpm_str = f"{pb['wpm']:.1f} WPM"
        diff = wpm - pb["wpm"]
        diff_str = f"{diff:+.1f}"
        diff_color = GREEN if wpm >= pb["wpm"] else RED
        print_flush(f"  Personal best: {clr(pb_wpm_str, YELLOW, BOLD)}  "
                    f"({clr(diff_str, diff_color)} this run)")
        return pb
 
# ── Entry point ───────────────────────────────────────────────────────────────
def main():
 
    pb = load_pb()
 
    while True:
        result = run_test(pb)
 
        if result is None:
            clear_screen()
            print_flush(clr("\n  Goodbye! Keep practicing. 🤙\n", CYAN))
            break
 
        pb = show_results(result, pb)
 
        print_flush()
        print_flush(clr("  [ R ] Retry   [ Q ] Quit", DIM), end="  ", flush=True)
 
        while True:
            ch = read_char().lower()
            if ch in ("r", "\r", "\n", " "):
                break
            if ch in ("q", "\x1b", "\x03"):
                clear_screen()
                print_flush(clr("\n  Goodbye! Keep practicing. 🤙\n", CYAN))
                sys.exit(0)
 
if __name__ == "__main__":
    main()