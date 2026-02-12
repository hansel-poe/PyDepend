import os
import threading
import tkinter as tk
from tkinter import scrolledtext

from PyDepend.src.ui.main import run_source

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class PyDependGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PyDepend")
        self.root.geometry("1200x700")

        # Top bar
        top_frame = tk.Frame(root)
        top_frame.pack(fill=tk.X, padx=8, pady=(8, 4))

        self.run_btn = tk.Button(
            top_frame, text="Run", command=self._on_run,
            font=("Helvetica", 13, "bold"), padx=16, pady=4,
        )
        self.run_btn.pack(side=tk.LEFT)

        self.status_label = tk.Label(
            top_frame, text="", font=("Helvetica", 12),
        )
        self.status_label.pack(side=tk.LEFT, padx=12)

        # Paned window for editor + output
        pane = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashwidth=6)
        pane.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        # Left: editor
        left_frame = tk.Frame(pane)
        tk.Label(left_frame, text="Input", font=("Helvetica", 12, "bold")).pack(anchor=tk.W)
        self.editor = scrolledtext.ScrolledText(
            left_frame, wrap=tk.NONE, font=("Courier", 13),
            undo=True,
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        pane.add(left_frame, stretch="always")

        # Right: output
        right_frame = tk.Frame(pane)
        tk.Label(right_frame, text="Output", font=("Helvetica", 12, "bold")).pack(anchor=tk.W)
        self.output = scrolledtext.ScrolledText(
            right_frame, wrap=tk.NONE, font=("Courier", 13),
            state=tk.DISABLED,
        )
        self.output.pack(fill=tk.BOTH, expand=True)
        pane.add(right_frame, stretch="always")

        # Load default example
        self._load_example()

        # Keyboard shortcut
        self.root.bind("<Command-Return>", lambda e: self._on_run())
        self.root.bind("<Control-Return>", lambda e: self._on_run())

    def _load_example(self):
        example_path = os.path.join(PROJECT_ROOT, "input.pydep")
        if os.path.exists(example_path):
            with open(example_path, "r", encoding="utf-8") as f:
                self.editor.insert("1.0", f.read())

    def _set_output(self, text: str):
        self.output.config(state=tk.NORMAL)
        self.output.delete("1.0", tk.END)
        self.output.insert("1.0", text)
        self.output.config(state=tk.DISABLED)

    def _on_run(self):
        source = self.editor.get("1.0", tk.END).strip()
        if not source:
            self._set_output("No input to run.")
            return

        self.run_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Running...")
        self._set_output("")

        def worker():
            try:
                result = run_source(source)
            except Exception as e:
                result = f"Error:\n{e}"
            self.root.after(0, lambda: self._finish_run(result))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_run(self, result: str):
        self._set_output(result)
        self.run_btn.config(state=tk.NORMAL)
        self.status_label.config(text="")


def main():
    root = tk.Tk()
    PyDependGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
