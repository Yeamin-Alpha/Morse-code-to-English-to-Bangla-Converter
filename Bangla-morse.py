import tkinter as tk
from tkinter import ttk
import winsound
import threading

# =============================
# CW timing (ms)
# =============================
DOT_DURATION = 100
DASH_DURATION = 300
FREQUENCY = 800

# =============================
# International Morse Code
# =============================
morse_code = {
    'A': '.-',    'B': '-...',  'C': '-.-.',  'D': '-..',   'E': '.',
    'F': '..-.',  'G': '--.',   'H': '....',  'I': '..',    'J': '.---',
    'K': '-.-',   'L': '.-..',  'M': '--',    'N': '-.',    'O': '---',
    'P': '.--.',  'Q': '--.-',  'R': '.-.',   'S': '...',   'T': '-',
    'U': '..-',   'V': '...-',  'W': '.--',   'X': '-..-',  'Y': '-.--',
    'Z': '--..',

    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',

    '.': '.-.-.-', ',': '--..--', '?': '..--..'
}
morse_to_char = {v: k for k, v in morse_code.items()}

# =============================
# Bangla → English (Simple Transliteration)
# =============================
bn_to_lat = {
    "অ":"A","আ":"A","ই":"I","ঈ":"I","উ":"U","ঊ":"U",
    "এ":"E","ঐ":"AI","ও":"O","ঔ":"AU",

    "ক":"K","খ":"KH","গ":"G","ঘ":"GH","ঙ":"NG",
    "চ":"C","ছ":"CH","জ":"J","ঝ":"JH","ঞ":"N",
    "ট":"T","ঠ":"TH","ড":"D","ঢ":"DH","ণ":"N",
    "ত":"T","থ":"TH","দ":"D","ধ":"DH","ন":"N",
    "প":"P","ফ":"F","ব":"B","ভ":"BH","ম":"M",
    "য":"Y","র":"R","ল":"L",
    "শ":"SH","ষ":"SH","স":"S","হ":"H",
    "ড়":"R","ঢ়":"RH","য়":"Y",

    "া":"A","ি":"I","ী":"I","ু":"U","ূ":"U",
    "ে":"E","ৈ":"AI","ো":"O","ৌ":"AU",
    "্":"",

    "ং":"NG","ঃ":"H","ঁ":"N",

    "০":"0","১":"1","২":"2","৩":"3","৪":"4",
    "৫":"5","৬":"6","৭":"7","৮":"8","৯":"9",

    " ":" ", "।":".", ",":",", "?":"?"
}

lat_to_bn = {
    "AI":"ঐ", "AU":"ঔ",
    "KH":"খ", "GH":"ঘ", "CH":"ছ", "JH":"ঝ",
    "TH":"থ", "DH":"ধ", "BH":"ভ", "SH":"শ",
    "NG":"ং", "RH":"ঢ়",

    "A":"অ", "E":"এ", "I":"ই", "O":"ও", "U":"উ",

    "B":"ব", "C":"চ", "D":"দ", "F":"ফ", "G":"গ",
    "H":"হ", "J":"জ", "K":"ক", "L":"ল", "M":"ম",
    "N":"ন", "P":"প", "Q":"ক", "R":"র", "S":"স",
    "T":"ত", "V":"ভ", "W":"ও", "X":"এক্স", "Y":"য", "Z":"জ",

    "0":"০","1":"১","2":"২","3":"৩","4":"৪","5":"৫","6":"৬","7":"৭","8":"৮","9":"৯",

    ".":"।", ",":",", "?":"?"
}

audio_thread = None

class StoppableThread(threading.Thread):
    def __init__(self, target):
        super().__init__(target=target, daemon=True)
        self._stop_event = threading.Event()

    def stop(self):
        self._stop_event.set()

    def stopped(self):
        return self._stop_event.is_set()

def bangla_to_English(text: str) -> str:
    return "".join(bn_to_lat.get(ch, ch) for ch in text)

def English_to_bangla(text: str) -> str:
    t = text.upper()
    i = 0
    out = []
    while i < len(t):
        if i + 2 <= len(t) and t[i:i+2] in lat_to_bn:
            out.append(lat_to_bn[t[i:i+2]])
            i += 2
            continue
        ch = t[i]
        out.append(" " if ch == " " else lat_to_bn.get(ch, ch))
        i += 1
    return "".join(out)

def stop_audio():
    global audio_thread
    if audio_thread:
        audio_thread.stop()
        audio_thread = None
    status_var.set("স্ট্যাটাস: অডিও বন্ধ")

def generate_cw():
    global audio_thread
    stop_audio()

    text = text_entry.get()
    speed = speed_scale.get()
    repeat = repeat_scale.get()

    English = bangla_to_English(text).upper()

    morse_tokens = []
    audio_symbols = []

    for ch in English:
        if ch == " ":
            morse_tokens.append("/")
            continue
        if ch in morse_code:
            code = morse_code[ch]
            morse_tokens.append(code)
            audio_symbols.append(code)

    morse_display = " ".join(morse_tokens)
    morse_out_entry.delete(0, tk.END)
    morse_out_entry.insert(0, morse_display)

    audio_string = "".join(audio_symbols)
    status_var.set("স্ট্যাটাস: প্লে হচ্ছে... (Stop চাপলে থামবে)")

    def play_audio():
        for _ in range(repeat):
            for s in audio_string:
                if audio_thread.stopped():
                    return
                if s == ".":
                    winsound.Beep(FREQUENCY, int(DOT_DURATION * speed))
                elif s == "-":
                    winsound.Beep(FREQUENCY, int(DASH_DURATION * speed))
        status_var.set("স্ট্যাটাস: শেষ")

    audio_thread = StoppableThread(target=play_audio)
    audio_thread.start()

def morse_to_bangla():
    morse_text = morse_in_entry.get().strip()
    if not morse_text:
        status_var.set("স্ট্যাটাস: মোর্স ইনপুট খালি")
        return

    tokens = morse_text.split()
    English_parts = []
    for tok in tokens:
        if tok in ("/", "|"):
            English_parts.append(" ")
        else:
            English_parts.append(morse_to_char.get(tok, ""))

    English = "".join(English_parts).strip()
    bangla = English_to_bangla(English)

    English_out_entry.delete(0, tk.END)
    English_out_entry.insert(0, English)

    bangla_out_entry.delete(0, tk.END)
    bangla_out_entry.insert(0, bangla)

    status_var.set("স্ট্যাটাস: কনভার্ট সম্পন্ন")

def clear_all():
    stop_audio()
    text_entry.delete(0, tk.END)
    morse_out_entry.delete(0, tk.END)
    morse_in_entry.delete(0, tk.END)
    English_out_entry.delete(0, tk.END)
    bangla_out_entry.delete(0, tk.END)
    status_var.set("স্ট্যাটাস: ক্লিয়ার করা হয়েছে")

def copy_widget(entry: tk.Entry):
    val = entry.get().strip()
    if not val:
        return
    root.clipboard_clear()
    root.clipboard_append(val)
    status_var.set("স্ট্যাটাস: কপি করা হয়েছে")

# =============================
# GUI (Improved Only)
# =============================
root = tk.Tk()
root.title("Bangla ↔ Morse CW Generator")
root.minsize(920, 560)

# ✅ Top-left icon (Windows .ico)
try:
    root.iconbitmap("cw_icon.ico")
except Exception:
    pass

# nicer ttk theme if available
try:
    ttk.Style().theme_use("vista")
except Exception:
    pass

root.columnconfigure(0, weight=1)
root.rowconfigure(1, weight=1)

# Header
header = ttk.Frame(root, padding=(14, 12))
header.grid(row=0, column=0, sticky="ew")
header.columnconfigure(0, weight=1)

ttk.Label(header, text="Bangla ↔ Morse CW Generator", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
ttk.Label(header, text="বাংলা/টেক্সট → মোর্স + CW | মোর্স → English → বাংলা", font=("Segoe UI", 10)).grid(
    row=1, column=0, sticky="w", pady=(4, 0)
)

# Main body (two columns)
main = ttk.Frame(root, padding=(14, 10))
main.grid(row=1, column=0, sticky="nsew")
main.columnconfigure(0, weight=1)
main.columnconfigure(1, weight=1)
main.rowconfigure(1, weight=1)

# Left group: Text/Bangla -> Morse
left = ttk.LabelFrame(main, text="বাংলা/টেক্সট → মোর্স (CW)", padding=(12, 10))
left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
left.columnconfigure(0, weight=1)

ttk.Label(left, text="বাংলা/টেক্সট লিখুন:").grid(row=0, column=0, sticky="w")
text_entry = ttk.Entry(left)
text_entry.grid(row=1, column=0, sticky="ew", pady=(6, 10))
text_entry.insert(0, "হ্যালো WORLD")

btn_row = ttk.Frame(left)
btn_row.grid(row=2, column=0, sticky="ew")
btn_row.columnconfigure((0, 1, 2, 3), weight=1)

ttk.Button(btn_row, text="Generate Morse + CW", command=generate_cw).grid(row=0, column=0, sticky="ew", padx=(0, 6))
ttk.Button(btn_row, text="Stop Audio", command=stop_audio).grid(row=0, column=1, sticky="ew", padx=6)
ttk.Button(btn_row, text="Clear All", command=clear_all).grid(row=0, column=2, sticky="ew", padx=6)

ttk.Label(left, text="Morse Output (letters spaced, words = '/'):").grid(row=3, column=0, sticky="w", pady=(12, 0))
morse_out_entry = ttk.Entry(left)
morse_out_entry.grid(row=4, column=0, sticky="ew", pady=(6, 6))

ttk.Button(left, text="Copy Morse Output", command=lambda: copy_widget(morse_out_entry)).grid(
    row=5, column=0, sticky="w", pady=(0, 6)
)

# Controls (speed/repeat) inside left
controls = ttk.LabelFrame(left, text="অডিও সেটিংস", padding=(10, 8))
controls.grid(row=6, column=0, sticky="ew", pady=(10, 0))
controls.columnconfigure(1, weight=1)

ttk.Label(controls, text="Speed:").grid(row=0, column=0, sticky="w")
speed_scale = ttk.Scale(controls, from_=0.5, to=2.0, orient="horizontal")
speed_scale.set(1.0)
speed_scale.grid(row=0, column=1, sticky="ew", padx=(10, 0))

ttk.Label(controls, text="Repeat:").grid(row=1, column=0, sticky="w", pady=(8, 0))
repeat_scale = ttk.Scale(controls, from_=1, to=10, orient="horizontal")
repeat_scale.set(1)
repeat_scale.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=(8, 0))

# Right group: Morse -> Bangla
right = ttk.LabelFrame(main, text="মোর্স → English → বাংলা", padding=(12, 10))
right.grid(row=0, column=1, sticky="nsew")
right.columnconfigure(0, weight=1)

ttk.Label(right, text="মোর্স লিখুন (স্পেস দিয়ে আলাদা, শব্দের মাঝে /):").grid(row=0, column=0, sticky="w")
morse_in_entry = ttk.Entry(right)
morse_in_entry.grid(row=1, column=0, sticky="ew", pady=(6, 10))

ttk.Button(right, text="Convert Morse → Bangla", command=morse_to_bangla).grid(row=2, column=0, sticky="w")

ttk.Label(right, text="English (decoded):").grid(row=3, column=0, sticky="w", pady=(12, 0))
English_out_entry = ttk.Entry(right)
English_out_entry.grid(row=4, column=0, sticky="ew", pady=(6, 6))
ttk.Button(right, text="Copy English", command=lambda: copy_widget(English_out_entry)).grid(row=5, column=0, sticky="w")

ttk.Label(right, text="বাংলা (approx):").grid(row=6, column=0, sticky="w", pady=(12, 0))
bangla_out_entry = ttk.Entry(right)
bangla_out_entry.grid(row=7, column=0, sticky="ew", pady=(6, 6))
ttk.Button(right, text="Copy বাংলা", command=lambda: copy_widget(bangla_out_entry)).grid(row=8, column=0, sticky="w")

# Status bar
status_var = tk.StringVar(value="স্ট্যাটাস: প্রস্তুত")
status = ttk.Label(root, textvariable=status_var, relief="sunken", anchor="w", padding=(10, 6))
status.grid(row=2, column=0, sticky="ew")

root.mainloop()
