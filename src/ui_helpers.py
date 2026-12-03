from pathlib import Path
import tkinter as tk
from tkinter import messagebox
from config import BASE_DIR, DEFAULT_IMAGE_PATH


def show_info(title: str, message: str) -> None:
    messagebox.showinfo(title, message)


def show_error(title: str, message: str) -> None:
    messagebox.showerror(title, message)


def load_photo(image_rel_path: str, max_w: int = 120, max_h: int = 120) -> tk.PhotoImage | None:
    candidate = BASE_DIR / image_rel_path if image_rel_path else DEFAULT_IMAGE_PATH
    target = candidate if candidate.exists() else DEFAULT_IMAGE_PATH
    if not target.exists():
        return None
    try:
        img = tk.PhotoImage(file=str(target))
        w, h = img.width(), img.height()
        scale = max(1, (w + max_w - 1) // max_w, (h + max_h - 1) // max_h)
        if scale > 1:
            img = img.subsample(scale, scale)
        return img
    except tk.TclError:
        return None