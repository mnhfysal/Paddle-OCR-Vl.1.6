import sys
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
from paddleocr import PaddleOCR

# ─── GUI Setup ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("PaddleOCR VL 1.6 — Resume Analyzer")
root.geometry("820x680")
root.configure(bg="#1e1e2e")
root.resizable(True, True)

FONT_TITLE  = ("Segoe UI", 16, "bold")
FONT_LABEL  = ("Segoe UI", 11)
FONT_MONO   = ("Consolas", 10)
BG          = "#1e1e2e"
CARD        = "#2a2a3e"
ACCENT      = "#7c5cbf"
GREEN       = "#a6e3a1"
TEXT_FG     = "#cdd6f4"
MUTED       = "#6c7086"

# ─── State ───────────────────────────────────────────────────────────────────
selected_path = tk.StringVar(value="No image selected")
ocr_instance  = [None]   # box so we can mutate from thread

# ─── Header ──────────────────────────────────────────────────────────────────
hdr = tk.Frame(root, bg=ACCENT, height=58)
hdr.pack(fill="x")
tk.Label(hdr, text="🔍  PaddleOCR VL 1.6  —  Document / Image Analyzer",
         font=FONT_TITLE, bg=ACCENT, fg="white").pack(side="left", padx=18, pady=12)

# ─── File picker row ─────────────────────────────────────────────────────────
row = tk.Frame(root, bg=BG, pady=14)
row.pack(fill="x", padx=18)

tk.Label(row, text="Image File:", font=FONT_LABEL, bg=BG, fg=TEXT_FG).pack(side="left")

path_lbl = tk.Label(row, textvariable=selected_path, font=FONT_LABEL,
                    bg=CARD, fg=GREEN, relief="flat",
                    padx=10, width=60, anchor="w")
path_lbl.pack(side="left", padx=8)

def pick_file():
    path = filedialog.askopenfilename(
        title="Select an image",
        filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tiff *.webp"), ("All files", "*.*")]
    )
    if path:
        selected_path.set(path)

tk.Button(row, text="📂 Browse", font=FONT_LABEL,
          bg=ACCENT, fg="white", relief="flat", padx=10, pady=4,
          cursor="hand2", command=pick_file).pack(side="left", padx=4)

# ─── Run button & status ─────────────────────────────────────────────────────
ctrl = tk.Frame(root, bg=BG)
ctrl.pack(fill="x", padx=18, pady=(0, 8))

status_var = tk.StringVar(value="⏳ Ready — select an image and click Run OCR")
status_lbl = tk.Label(ctrl, textvariable=status_var, font=FONT_LABEL,
                      bg=BG, fg=MUTED, anchor="w")
status_lbl.pack(side="left")

# ─── Output area ─────────────────────────────────────────────────────────────
out_frame = tk.Frame(root, bg=BG)
out_frame.pack(fill="both", expand=True, padx=18, pady=(0, 4))

tk.Label(out_frame, text="Extracted Text", font=("Segoe UI", 11, "bold"),
         bg=BG, fg=TEXT_FG).pack(anchor="w", pady=(0, 4))

output_box = scrolledtext.ScrolledText(
    out_frame, wrap=tk.WORD, font=FONT_MONO,
    bg=CARD, fg=TEXT_FG, insertbackground=TEXT_FG,
    relief="flat", borderwidth=0, padx=12, pady=10
)
output_box.pack(fill="both", expand=True)

# Tag styles
output_box.tag_config("header",  foreground=ACCENT, font=("Segoe UI", 11, "bold"))
output_box.tag_config("text",    foreground=TEXT_FG)
output_box.tag_config("score",   foreground=MUTED)
output_box.tag_config("sep",     foreground="#45475a")
output_box.tag_config("success", foreground=GREEN, font=("Segoe UI", 10, "bold"))
output_box.tag_config("err",     foreground="#f38ba8")

def append(txt, tag="text"):
    output_box.configure(state="normal")
    output_box.insert(tk.END, txt, tag)
    output_box.see(tk.END)
    output_box.configure(state="disabled")

def clear_output():
    output_box.configure(state="normal")
    output_box.delete("1.0", tk.END)
    output_box.configure(state="disabled")

# ─── OCR worker ──────────────────────────────────────────────────────────────
def run_ocr_thread():
    path = selected_path.get()
    if not path or path == "No image selected":
        messagebox.showwarning("No Image", "Please select an image first.")
        return

    if not os.path.exists(path):
        messagebox.showerror("File Not Found", f"Cannot find:\n{path}")
        return

    clear_output()
    status_var.set("⚙️  Loading models (first run may take ~30 sec)…")
    run_btn.config(state="disabled")

    try:
        # Initialise OCR (cached after first run)
        if ocr_instance[0] is None:
            append("Initializing PaddleOCR VL 1.6…\n", "header")
            ocr_instance[0] = PaddleOCR(
                use_textline_orientation=True,
                lang="en",
                device="gpu"   # Change to 'cpu' if GPU issues
            )
            append("✅  Model ready!\n\n", "success")

        status_var.set(f"🔍  Analyzing: {os.path.basename(path)}…")
        append(f"Image : {path}\n", "score")
        append("─" * 80 + "\n", "sep")

        result = ocr_instance[0].predict(path)

        total = 0
        for res in result:
            if "rec_texts" in res and "rec_scores" in res:
                for text, score in zip(res["rec_texts"], res["rec_scores"]):
                    append(f"[{score:.3f}]  ", "score")
                    append(f"{text}\n", "text")
                    total += 1

        append("─" * 80 + "\n", "sep")
        append(f"✅  Done — {total} text line(s) detected.\n", "success")
        status_var.set(f"✅  Completed — {total} lines detected from {os.path.basename(path)}")

    except Exception as e:
        append(f"\n❌  Error: {e}\n", "err")
        status_var.set("❌  Error occurred — see output above.")

    finally:
        run_btn.config(state="normal")

def run_ocr():
    threading.Thread(target=run_ocr_thread, daemon=True).start()

# ─── Run button (defined after run_ocr so we can reference it in the worker) ──
run_btn = tk.Button(ctrl, text="▶  Run OCR", font=("Segoe UI", 11, "bold"),
                    bg=GREEN, fg="#1e1e2e", relief="flat",
                    padx=14, pady=5, cursor="hand2", command=run_ocr)
run_btn.pack(side="right")

# ─── Footer ──────────────────────────────────────────────────────────────────
tk.Label(root, text="PaddleOCR VL 1.6  •  GPU: NVIDIA RTX 3070  •  Python 3.11",
         font=("Segoe UI", 9), bg=BG, fg=MUTED).pack(pady=(2, 6))

root.mainloop()
