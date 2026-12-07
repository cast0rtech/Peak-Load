"""Self-contained GUI installer for updating portable Spitzenlast on Windows."""
from __future__ import annotations

import subprocess
import sys
import threading
import zipfile
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


def resource_path(name: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / name


def app_is_running() -> bool:
    result = subprocess.run(
        ["tasklist", "/FI", "IMAGENAME eq Spitzenlast.exe", "/NH"],
        capture_output=True,
        text=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return "Spitzenlast.exe" in result.stdout


def resolve_install_dir(selected: str) -> Path | None:
    folder = Path(selected)
    candidates = (folder, folder / "Spitzenlast")
    for candidate in candidates:
        if (candidate / "Spitzenlast.exe").is_file() and (candidate / "_internal" / "dist" / "index.html").is_file():
            return candidate
    return None


class UpdateInstaller:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Spitzenlast – Update-Installer")
        self.root.geometry("580x260")
        self.root.resizable(False, False)
        self.root.configure(bg="#07111f")
        self.cancel = threading.Event()
        self.install_path = tk.StringVar()
        self.status = tk.StringVar(value="Wähle den Spitzenlast-Ordner auf diesem PC.")
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#07111f")
        style.configure("TLabel", background="#07111f", foreground="#e6f3ff", font=("Segoe UI", 10))
        style.configure("Title.TLabel", foreground="#00f0ff", font=("Segoe UI", 17, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 7))

        frame = ttk.Frame(self.root, padding=22)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="SPITZENLAST UPDATE", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Wählt die portable Installation aus. Die Daten bleiben erhalten.").pack(anchor="w", pady=(6, 14))
        row = ttk.Frame(frame)
        row.pack(fill="x")
        ttk.Entry(row, textvariable=self.install_path, state="readonly").pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Ordner wählen…", command=self.choose_folder).pack(side="left", padx=(8, 0))
        self.apply_button = ttk.Button(frame, text="Update installieren", command=self.begin_update)
        self.apply_button.pack(anchor="e", pady=(13, 8))
        ttk.Label(frame, textvariable=self.status, wraplength=530).pack(anchor="w", pady=(4, 0))
        ttk.Label(frame, text="Nur für portable Installationen mit Spitzenlast.exe und _internal-Ordner.", foreground="#7d93a8").pack(anchor="w", pady=(12, 0))

    def choose_folder(self) -> None:
        selected = filedialog.askdirectory(title="Spitzenlast-Installationsordner auswählen")
        if selected:
            self.install_path.set(selected)

    def begin_update(self) -> None:
        selected = self.install_path.get()
        if not selected:
            self.choose_folder()
            selected = self.install_path.get()
        if not selected:
            return
        app_dir = resolve_install_dir(selected)
        if app_dir is None:
            messagebox.showerror("Ordner nicht erkannt", "Wähle den Ordner mit Spitzenlast.exe und _internal\\dist\\index.html.")
            return
        self.apply_button.configure(state="disabled")
        threading.Thread(target=self.update_worker, args=(app_dir,), daemon=True).start()

    def set_status(self, value: str) -> None:
        self.root.after(0, self.status.set, value)

    def update_worker(self, app_dir: Path) -> None:
        try:
            while app_is_running():
                self.set_status("Spitzenlast läuft noch. Bitte schließe das App-Fenster; der Installer wartet darauf …")
                if self.cancel.wait(2):
                    return
            self.set_status("Installiere die Aktualisierung …")
            patch = resource_path("Spitzenlast-Patch.zip")
            destination = app_dir / "_internal" / "dist"
            with zipfile.ZipFile(patch) as archive:
                for member in archive.namelist():
                    parts = Path(member).parts
                    if len(parts) < 3 or parts[0] != "patch" or parts[1] != "dist":
                        continue
                    relative = Path(*parts[2:])
                    target = destination / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(member))
            subprocess.Popen([str(app_dir / "Spitzenlast.exe")], cwd=str(app_dir), creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
            self.root.after(0, lambda: messagebox.showinfo("Update abgeschlossen", "Die Oberfläche wurde aktualisiert und Spitzenlast neu gestartet."))
            self.root.after(100, self.root.destroy)
        except Exception as exc:
            self.set_status("Update fehlgeschlagen.")
            self.root.after(0, lambda error=str(exc): messagebox.showerror("Update fehlgeschlagen", f"{error}\n\nPrüfe die Schreibrechte für den Installationsordner. Falls nötig, starte den Installer als Administrator."))
            self.root.after(0, lambda: self.apply_button.configure(state="normal"))

    def run(self) -> None:
        def close() -> None:
            self.cancel.set()
            self.root.destroy()
        self.root.protocol("WM_DELETE_WINDOW", close)
        self.root.mainloop()


if __name__ == "__main__":
    UpdateInstaller().run()
