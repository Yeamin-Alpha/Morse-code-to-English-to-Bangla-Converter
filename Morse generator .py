import tkinter as tk
from tkinter import ttk, messagebox
import threading
import winsound

FREQ = 800  # Hz (tone frequency)

MORSE_CODE = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
    'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
    'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
    'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
    'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--', 'Z': '--..',
    '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....',
    '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    '.': '.-.-.-', ',': '--..--', '?': '..--..', '/': '-..-.',
    '=': '-...-', ':': '---...', ';': '-.-.-.', "'": '.----.',
    '-': '-....-', '(': '-.--.', ')': '-.--.-', '"': '.-..-.',
    '!': '-.-.--', '&': '.-...',
}
REV_MORSE = {v: k for k, v in MORSE_CODE.items()}


def dit_ms_from_wpm(wpm: int) -> int:
    return int(1200 / max(1, wpm))


def sleep_ms(ms: int, stop_event: threading.Event):
    chunk = 20
    left = ms
    while left > 0 and not stop_event.is_set():
        winsound.Sleep(min(chunk, left))
        left -= chunk


class CWPlayer(threading.Thread):
    def __init__(self, pattern: str, wpm: int, farnsworth: int, repeats: int, stop_event: threading.Event):
        super().__init__(daemon=True)
        self.pattern = pattern
        self.wpm = wpm
        self.farnsworth = farnsworth
        self.repeats = repeats
        self.stop_event = stop_event

    def run(self):
        dit = dit_ms_from_wpm(self.wpm)
        dah = 3 * dit

        gap_dit = dit_ms_from_wpm(self.farnsworth) if self.farnsworth > self.wpm else dit

        intra_symbol_gap = dit
        inter_char_gap = 3 * gap_dit
        inter_word_gap = 7 * gap_dit

        for _ in range(self.repeats):
            if self.stop_event.is_set():
                return

            for token in self.pattern.split(" "):
                if self.stop_event.is_set():
                    return

                if token == "/":
                    sleep_ms(inter_word_gap, self.stop_event)
                    continue

                for i, sym in enumerate(token):
                    if self.stop_event.is_set():
                        return

                    if sym == '.':
                        winsound.Beep(FREQ, dit)
                    elif sym == '-':
                        winsound.Beep(FREQ, dah)

                    if i != len(token) - 1:
                        sleep_ms(intra_symbol_gap, self.stop_event)

                sleep_ms(inter_char_gap, self.stop_event)

            sleep_ms(max(200, 2 * inter_word_gap), self.stop_event)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CW Generator (Morse)")
        self.minsize(760, 520)
        try:
            self.iconbitmap("mylogo.ico")
        except Exception:
            pass



        self.stop_event = threading.Event()
        self.player = None

        self._build_ui()

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self, padding=(14, 12))
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        ttk.Label(header, text="CW Generator (Morse)", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text="Text ↔ Morse conversion + CW audio play/stop",
            font=("Segoe UI", 10)
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        body = ttk.Frame(self, padding=(14, 10))
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(2, weight=1)

        left = ttk.LabelFrame(body, text="Input", padding=(12, 10))
        left.grid(row=0, column=0, rowspan=3, sticky="nsew", padx=(0, 10))
        left.columnconfigure(0, weight=1)

        ttk.Label(left, text="Enter text:").grid(row=0, column=0, sticky="w")
        self.text_in = tk.Text(left, height=6, wrap="word")
        self.text_in.grid(row=1, column=0, sticky="ew", pady=(6, 10))
        self.text_in.insert("1.0", "HELLO WORLD")

        ttk.Label(left, text="Enter Morse (space between letters, use / between words):").grid(row=2, column=0, sticky="w")
        self.morse_in = tk.Text(left, height=6, wrap="word")
        self.morse_in.grid(row=3, column=0, sticky="ew", pady=(6, 10))
        self.morse_in.insert("1.0", ".... . .-.. .-.. --- / .-- --- .-. .-.. -..")

        btns = ttk.Frame(left)
        btns.grid(row=4, column=0, sticky="ew")
        btns.columnconfigure((0, 1, 2, 3), weight=1)

        ttk.Button(btns, text="Text → Morse", command=self.text_to_morse).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(btns, text="Morse → Text", command=self.morse_to_text).grid(row=0, column=1, sticky="ew", padx=6)
        ttk.Button(btns, text="Clear", command=self.clear_inputs).grid(row=0, column=2, sticky="ew", padx=6)
        ttk.Button(btns, text="Copy Output", command=self.copy_output).grid(row=0, column=3, sticky="ew", padx=(6, 0))

        controls = ttk.LabelFrame(body, text="Audio Settings", padding=(12, 10))
        controls.grid(row=0, column=1, sticky="ew")
        controls.columnconfigure(1, weight=1)

        self.wpm = tk.IntVar(value=20)
        self.farnsworth = tk.IntVar(value=20)
        self.repeats = tk.IntVar(value=1)

        ttk.Label(controls, text="Speed (WPM):").grid(row=0, column=0, sticky="w")
        wpm_scale = ttk.Scale(controls, from_=5, to=40, command=lambda v: self.wpm.set(int(float(v))))
        wpm_scale.set(self.wpm.get())
        wpm_scale.grid(row=0, column=1, sticky="ew", padx=(10, 10))
        ttk.Label(controls, textvariable=self.wpm, width=4).grid(row=0, column=2, sticky="e")

        ttk.Label(controls, text="Farnsworth (gaps) WPM:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        fs_scale = ttk.Scale(controls, from_=5, to=40, command=lambda v: self.farnsworth.set(int(float(v))))
        fs_scale.set(self.farnsworth.get())
        fs_scale.grid(row=1, column=1, sticky="ew", padx=(10, 10), pady=(8, 0))
        ttk.Label(controls, textvariable=self.farnsworth, width=4).grid(row=1, column=2, sticky="e", pady=(8, 0))

        ttk.Label(controls, text="Repeats:").grid(row=2, column=0, sticky="w", pady=(8, 0))
        rep = ttk.Spinbox(controls, from_=1, to=10, textvariable=self.repeats, width=5)
        rep.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=(8, 0))

        playrow = ttk.Frame(controls)
        playrow.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(12, 0))
        playrow.columnconfigure((0, 1), weight=1)

        ttk.Button(playrow, text="▶ Play Output", command=self.play_output).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(playrow, text="■ Stop", command=self.stop_audio).grid(row=0, column=1, sticky="ew", padx=(6, 0))

        out_frame = ttk.LabelFrame(body, text="Output", padding=(12, 10))
        out_frame.grid(row=1, column=1, sticky="nsew")
        out_frame.columnconfigure(0, weight=1)
        out_frame.rowconfigure(0, weight=1)

        self.output = tk.Text(out_frame, wrap="word")
        self.output.grid(row=0, column=0, sticky="nsew")
        self.output.insert("1.0", "Your Morse/Text output will appear here…")
        self.output.configure(state="disabled")

        tips = ttk.LabelFrame(body, text="Tips", padding=(12, 10))
        tips.grid(row=2, column=1, sticky="nsew")
        tips.columnconfigure(0, weight=1)

        ttk.Label(
            tips,
            text="• Use spaces between Morse letters, and '/' between words.\n"
                 "• 'Play Output' plays Morse from the Output box.\n"
                 "• Stop works instantly (event-based stop).",
            justify="left"
        ).grid(row=0, column=0, sticky="w")

    def set_output(self, text: str):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def clear_inputs(self):
        self.text_in.delete("1.0", "end")
        self.morse_in.delete("1.0", "end")

    def copy_output(self):
        val = self.output.get("1.0", "end").strip()
        if not val:
            return
        self.clipboard_clear()
        self.clipboard_append(val)
        messagebox.showinfo("Copied", "Output copied to clipboard.")

    def text_to_morse(self):
        raw = self.text_in.get("1.0", "end").strip()
        if not raw:
            messagebox.showwarning("No input", "Please enter some text.")
            return

        parts = []
        for ch in raw.upper():
            if ch == " ":
                parts.append("/")
            elif ch in MORSE_CODE:
                parts.append(MORSE_CODE[ch])

        self.set_output(" ".join(parts))

    def morse_to_text(self):
        raw = self.morse_in.get("1.0", "end").strip()
        if not raw:
            messagebox.showwarning("No input", "Please enter Morse code.")
            return

        tokens = raw.replace("\n", " ").split()
        out = []
        for t in tokens:
            if t == "/":
                out.append(" ")
            else:
                out.append(REV_MORSE.get(t, "�"))
        self.set_output("".join(out).replace("  ", " ").strip())

    def stop_audio(self):
        self.stop_event.set()
        self.player = None

    def play_output(self):
        out = self.output.get("1.0", "end").strip()
        if not out:
            return

        if set(out) <= set(".- /"):
            pattern = " ".join(out.split())
        else:
            parts = []
            for ch in out.upper():
                if ch == " ":
                    parts.append("/")
                elif ch in MORSE_CODE:
                    parts.append(MORSE_CODE[ch])
            pattern = " ".join(parts)

        if not pattern:
            messagebox.showwarning("Cannot play", "No valid Morse to play.")
            return

        self.stop_audio()
        self.stop_event = threading.Event()

        self.player = CWPlayer(
            pattern=pattern,
            wpm=self.wpm.get(),
            farnsworth=self.farnsworth.get(),
            repeats=self.repeats.get(),
            stop_event=self.stop_event
        )
        self.player.start()


if __name__ == "__main__":
    app = App()
    try:
        ttk.Style().theme_use("vista")
    except Exception:
        pass
    app.mainloop()
