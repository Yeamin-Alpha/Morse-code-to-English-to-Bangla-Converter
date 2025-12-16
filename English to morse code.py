# সফটওয়্যার নাম: CW (মোর্স) জেনারেটর
# লেখক: Luca Bocaletto
# বর্ণনা: টেক্সট থেকে মোর্স (CW) তৈরি/চালানো এবং মোর্স থেকে টেক্সট রূপান্তর

import tkinter as tk
from tkinter import ttk, messagebox
import winsound
import threading

# --- টোন/টাইমিং সেটিংস ---
FREQ = 800
DOT_DURATION = 100   # ডট (ms)
DASH_DURATION = 300  # ড্যাশ (ms)

morse_code = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
    'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
    'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
    'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
    'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--', 'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....',
    '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    ' ': ' ', ',': '--..--', '.': '.-.-.-', '?': '..--..',
}
reverse_morse = {v: k for k, v in morse_code.items()}

stop_event = threading.Event()
audio_thread = None


def safe_sleep(ms: int):
    """Stop বাটন কাজ করার জন্য ছোট ছোট অংশে sleep."""
    chunk = 20
    left = ms
    while left > 0 and not stop_event.is_set():
        winsound.Sleep(min(chunk, left))
        left -= chunk


def stop_audio():
    global audio_thread
    stop_event.set()
    audio_thread = None
    status_var.set("স্ট্যাটাস: বন্ধ করা হয়েছে")


def play_morse_audio(morse_tokens, speed: float, repetitions: int):
    """মোর্স টোকেন ('.-' ইত্যাদি এবং '/' শব্দ-ফাঁক) থেকে অডিও প্লে."""
    dot = int(DOT_DURATION * speed)
    dash = int(DASH_DURATION * speed)

    # গ্যাপ (সাধারণ গাইডলাইন)
    intra_gap = dot          # এক অক্ষরের ভিতরে ডট/ড্যাশের ফাঁক
    char_gap = 3 * dot       # অক্ষর-অক্ষরের ফাঁক
    word_gap = 7 * dot       # শব্দের ফাঁক

    for _ in range(repetitions):
        if stop_event.is_set():
            return

        for token in morse_tokens:
            if stop_event.is_set():
                return

            if token == "/":
                safe_sleep(word_gap)
                continue

            for i, sym in enumerate(token):
                if stop_event.is_set():
                    return

                if sym == '.':
                    winsound.Beep(FREQ, dot)
                elif sym == '-':
                    winsound.Beep(FREQ, dash)

                if i != len(token) - 1:
                    safe_sleep(intra_gap)

            safe_sleep(char_gap)

        safe_sleep(max(200, 2 * word_gap))


def text_to_morse():
    global audio_thread
    stop_event.clear()

    text = text_entry.get().strip()
    if not text:
        messagebox.showwarning("ইনপুট নেই", "অনুগ্রহ করে টেক্সট লিখুন।")
        return

    tokens = []
    for ch in text.upper():
        if ch in morse_code:
            if ch == " ":
                tokens.append("/")
            else:
                tokens.append(morse_code[ch])

    if not tokens:
        morse_out_var.set("(সমর্থিত অক্ষর পাওয়া যায়নি)")
        return

    morse_text = " ".join(tokens)
    morse_out_var.set(morse_text)
    status_var.set("স্ট্যাটাস: মোর্স তৈরি হয়েছে, অডিও প্লে হচ্ছে...")

    # আগের থ্রেড থামিয়ে নতুন চালু
    stop_audio()
    stop_event.clear()

    def run():
        play_morse_audio(tokens, speed_scale.get(), repetitions_scale.get())
        if not stop_event.is_set():
            status_var.set("স্ট্যাটাস: প্লে শেষ")

    audio_thread = threading.Thread(target=run, daemon=True)
    audio_thread.start()


def morse_to_text():
    stop_event.clear()

    raw = morse_entry.get().strip()
    if not raw:
        messagebox.showwarning("ইনপুট নেই", "অনুগ্রহ করে মোর্স কোড লিখুন।")
        return

    # '/' = শব্দ ফাঁক, বাকিগুলো স্পেস দিয়ে আলাদা করা
    parts = raw.replace("\n", " ").split()

    out = []
    for p in parts:
        if p == "/":
            out.append(" ")
        else:
            out.append(reverse_morse.get(p, "�"))

    text = "".join(out).replace("  ", " ").strip()
    text_out_var.set(text)
    status_var.set("স্ট্যাটাস: টেক্সট তৈরি হয়েছে")


def copy_morse():
    val = morse_out_var.get().strip()
    if not val:
        return
    root.clipboard_clear()
    root.clipboard_append(val)
    messagebox.showinfo("কপি", "মোর্স আউটপুট কপি করা হয়েছে।")


def copy_text():
    val = text_out_var.get().strip()
    if not val:
        return
    root.clipboard_clear()
    root.clipboard_append(val)
    messagebox.showinfo("কপি", "টেক্সট আউটপুট কপি করা হয়েছে।")


# ---------- GUI ----------
root = tk.Tk()
root.title("CW (মোর্স) জেনারেটর")

# ✅ Top-left icon/logo (Windows .ico recommended)
try:
    root.iconbitmap("cw_icon.ico")
except Exception:
    pass

# nicer theme if available
try:
    ttk.Style().theme_use("vista")
except Exception:
    pass

root.minsize(820, 540)
root.columnconfigure(0, weight=1)
root.rowconfigure(1, weight=1)

# Header
header = ttk.Frame(root, padding=(14, 12))
header.grid(row=0, column=0, sticky="ew")
header.columnconfigure(0, weight=1)

ttk.Label(header, text="CW (মোর্স) জেনারেটর", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
ttk.Label(header, text="টেক্সট ↔ মোর্স রূপান্তর এবং অডিও প্লে/স্টপ", font=("Segoe UI", 10)).grid(
    row=1, column=0, sticky="w", pady=(4, 0)
)

# Body
body = ttk.Frame(root, padding=(14, 10))
body.grid(row=1, column=0, sticky="nsew")
body.columnconfigure(0, weight=1)
body.columnconfigure(1, weight=1)
body.rowconfigure(1, weight=1)

# Left: Input
left = ttk.LabelFrame(body, text="ইনপুট", padding=(12, 10))
left.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 10))
left.columnconfigure(0, weight=1)

ttk.Label(left, text="টেক্সট লিখুন:").grid(row=0, column=0, sticky="w")
text_entry = ttk.Entry(left)
text_entry.grid(row=1, column=0, sticky="ew", pady=(6, 10))
text_entry.insert(0, "HELLO WORLD")

ttk.Label(left, text="মোর্স লিখুন (অক্ষরের মাঝে স্পেস, শব্দের মাঝে /):").grid(row=2, column=0, sticky="w")
morse_entry = ttk.Entry(left)
morse_entry.grid(row=3, column=0, sticky="ew", pady=(6, 10))
morse_entry.insert(0, ".... . .-.. .-.. --- / .-- --- .-. .-.. -..")

btns = ttk.Frame(left)
btns.grid(row=4, column=0, sticky="ew", pady=(2, 0))
btns.columnconfigure((0, 1, 2), weight=1)

ttk.Button(btns, text="টেক্সট → মোর্স", command=text_to_morse).grid(row=0, column=0, sticky="ew", padx=(0, 6))
ttk.Button(btns, text="মোর্স → টেক্সট", command=morse_to_text).grid(row=0, column=1, sticky="ew", padx=6)
ttk.Button(btns, text="■ অডিও বন্ধ", command=stop_audio).grid(row=0, column=2, sticky="ew", padx=(6, 0))

# Right top: Settings
settings = ttk.LabelFrame(body, text="অডিও সেটিংস", padding=(12, 10))
settings.grid(row=0, column=1, sticky="ew")
settings.columnconfigure(1, weight=1)

ttk.Label(settings, text="পুনরাবৃত্তি সংখ্যা:").grid(row=0, column=0, sticky="w")
repetitions_scale = ttk.Spinbox(settings, from_=1, to=10, width=6)
repetitions_scale.set(1)
repetitions_scale.grid(row=0, column=1, sticky="w", padx=(10, 0))

ttk.Label(settings, text="বিপের গতি (speed):").grid(row=1, column=0, sticky="w", pady=(10, 0))
speed_scale = ttk.Scale(settings, from_=0.1, to=2.0, orient="horizontal")
speed_scale.set(1.0)
speed_scale.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(10, 0))

# Right bottom: Output
out = ttk.LabelFrame(body, text="আউটপুট", padding=(12, 10))
out.grid(row=1, column=1, sticky="nsew")
out.columnconfigure(0, weight=1)
out.rowconfigure(3, weight=1)

morse_out_var = tk.StringVar(value="মোর্স আউটপুট এখানে দেখাবে…")
text_out_var = tk.StringVar(value="টেক্সট আউটপুট এখানে দেখাবে…")
status_var = tk.StringVar(value="স্ট্যাটাস: প্রস্তুত")

ttk.Label(out, text="মোর্স আউটপুট:").grid(row=0, column=0, sticky="w")
morse_out = ttk.Entry(out, textvariable=morse_out_var)
morse_out.grid(row=1, column=0, sticky="ew", pady=(6, 8))

copy_row = ttk.Frame(out)
copy_row.grid(row=2, column=0, sticky="ew")
copy_row.columnconfigure((0, 1), weight=1)

ttk.Button(copy_row, text="মোর্স কপি", command=copy_morse).grid(row=0, column=0, sticky="ew", padx=(0, 6))
ttk.Button(copy_row, text="টেক্সট কপি", command=copy_text).grid(row=0, column=1, sticky="ew", padx=(6, 0))

ttk.Label(out, text="টেক্সট আউটপুট:").grid(row=3, column=0, sticky="w", pady=(10, 0))
text_out = ttk.Entry(out, textvariable=text_out_var)
text_out.grid(row=4, column=0, sticky="ew", pady=(6, 8))

ttk.Label(out, textvariable=status_var).grid(row=5, column=0, sticky="w", pady=(6, 0))

# Make spinbox values accessible as int
def get_reps():
    try:
        return int(repetitions_scale.get())
    except:
        return 1

# patch: use get_reps in play
def text_to_morse_patched():
    global audio_thread
    stop_event.clear()

    text = text_entry.get().strip()
    if not text:
        messagebox.showwarning("ইনপুট নেই", "অনুগ্রহ করে টেক্সট লিখুন।")
        return

    tokens = []
    for ch in text.upper():
        if ch in morse_code:
            if ch == " ":
                tokens.append("/")
            else:
                tokens.append(morse_code[ch])

    if not tokens:
        morse_out_var.set("(সমর্থিত অক্ষর পাওয়া যায়নি)")
        return

    morse_out_var.set(" ".join(tokens))
    status_var.set("স্ট্যাটাস: মোর্স তৈরি হয়েছে, অডিও প্লে হচ্ছে...")

    stop_audio()
    stop_event.clear()

    def run():
        play_morse_audio(tokens, speed_scale.get(), get_reps())
        if not stop_event.is_set():
            status_var.set("স্ট্যাটাস: প্লে শেষ")

    audio_thread = threading.Thread(target=run, daemon=True)
    audio_thread.start()

# replace button command with patched version
for child in btns.winfo_children():
    if isinstance(child, ttk.Button) and child.cget("text") == "টেক্সট → মোর্স":
        child.configure(command=text_to_morse_patched)

root.mainloop()
