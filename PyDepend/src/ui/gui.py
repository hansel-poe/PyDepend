import os
import threading
import tkinter as tk
from tkinter import scrolledtext, ttk

from PyDepend.src.ui.main import run_source

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

EXAMPLES = {
    "Basic Analysis": '''\
set ctx = env(python="3.11")
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
set r = analyze(ctx)
show r.ok
show r.conflicts
output(ctx)
outputTree(ctx)
''',
    "Conflict Detection": '''\
set ctx = env(python="3.11")
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
ctx += require("torch", "2.5")
set r = analyze(ctx)
show "ok: " + r.ok
show "conflicts: " + r.conflicts
if not r.ok {
    show "Conflicts detected!"
    resolve(ctx, r.conflicts)
    set r = analyze(ctx)
    show "after resolve ok: " + r.ok
}
output(ctx)
outputTree(ctx)
''',
    "Multi-Version Loop": '''\
set versions = ["3.10", "3.11", "3.12"]
for v in versions {
    set e = env(python=v)
    e += require("requests", ">=2.28")
    e += require("flask", ">=3.0")
    set r = analyze(e)
    if r.ok {
        show "Python " + v + ": ok"
        output(e)
        outputTree(e)
    } else {
        show "Python " + v + ": conflict"
    }
}
''',
    "Conditional Logic": '''\
set ctx = env(python="3.11")
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
set r = analyze(ctx)
if r.ok {
    show "All good!"
    if has(ctx, "numpy") {
        show "numpy version: " + version(ctx, "numpy")
    }
} else {
    show "Problems found"
    delete(ctx, r.conflicts)
}
output(ctx)
outputTree(ctx)
''',
    "Resolve Strategies": '''\
set ctx = env(python="3.11")
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
ctx += require("torch", "2.5")
set r = analyze(ctx)
show "before resolve: " + r.ok
if not r.ok {
    resolve(ctx, r.conflicts, "soft")
    set r = analyze(ctx)
    show "after soft resolve: " + r.ok
}
output(ctx)
outputTree(ctx)
''',
    "Delete Packages": '''\
set ctx = env(python="3.11")
ctx += require("numpy", ">=1.26")
ctx += require("pandas", ">=2.0")
ctx += require("requests", ">=2.28")
show "before delete:"
output(ctx)
delete(ctx, ["pandas", "requests"])
show "after delete:"
output(ctx)
outputTree(ctx)
''',
    "Complex Conflicts": '''\
set ctx = env(python="3.11")
ctx += require("numpy", "==1.21.0")
ctx += require("pandas", ">=2.0")
ctx += require("scipy", ">=1.12")
set r = analyze(ctx)
show "ok: " + r.ok
show "conflicts: " + r.conflicts
if not r.ok {
    resolve(ctx, r.conflicts)
    set r = analyze(ctx)
    show "resolved ok: " + r.ok
    if r.ok {
        show "Resolution successful"
    } else {
        show "Still conflicting, deleting remaining"
        delete(ctx, r.conflicts)
    }
}
output(ctx)
outputTree(ctx)
''',
    "Full Showcase": '''\
# PyDepend Full Showcase

#  1. Create environment and add packages 
# set statement + env() with string literal
set ctx = env(python="3.11")

# += statement + require() with string constraints
ctx += require("numpy", ">=1.26,<2.0")
ctx += require("pandas", ">=2.0")
ctx += require("requests", ">=2.28")

# set + analyze() — fetch from PyPI and detect conflicts
set r = analyze(ctx)

# show + string concatenation (+) + attribute refs (r.ok, r.conflicts)
show "=== Initial Analysis ==="
show "Status: " + r.ok
show "Conflicts: " + r.conflicts

# if/else branching on r.ok
if r.ok {
    show "All packages are compatible!"

    # Nested if — has() checks if package exists in env
    if has(ctx, "numpy") {
        show "numpy is present"

        # version() returns constraint list; = compares with set normalization
        if (version(ctx, "numpy") = ">=1.26,<2.0") {
            show "numpy constraints: >=1.26,<2.0 (confirmed)"
        } else {
            show "numpy constraints changed unexpectedly"
        }
    }

    # Parenthesized and-expression: (expr and expr)
    if (has(ctx, "pandas") and has(ctx, "requests")) {
        show "pandas and requests both present"
    }

    # not expression with has()
    if not has(ctx, "flask") {
        show "flask is not in this environment (as expected)"
    }

    # Output TOML and dependency tree for the healthy env
    output(ctx)
    outputTree(ctx)
} else {
    show "Unexpected conflict in initial setup"
}

#  2. Introduce a conflict and detect it 
show ""
show "=== Adding Conflicting Package ==="
ctx += require("torch", "2.5")
set r = analyze(ctx)
show "After adding torch==2.5: ok=" + r.ok

if not r.ok {
    show "Conflict detected! Packages involved: " + r.conflicts

    #  3. Soft resolve — relax constraints but keep packages 
    show ""
    show "=== Trying Soft Resolve ==="
    resolve(ctx, r.conflicts, "soft")
    set r = analyze(ctx)
    show "After soft resolve: ok=" + r.ok

    # Check what happened to the packages
    if (r.ok and has(ctx, "torch")) {
        show "Soft resolve worked — torch still present with relaxed constraints"
        output(ctx)
    } else {
        if not r.ok {
            show "Soft resolve was not enough, conflicts remain"
            show "Remaining conflicts: " + r.conflicts
        }
    }
}

#  4. Hard resolve on a fresh env 
show ""
show "=== Hard Resolve (fresh env) ==="
set ctx2 = env(python="3.11")
ctx2 += require("numpy", ">=1.26,<2.0")
ctx2 += require("pandas", ">=2.0")
ctx2 += require("torch", "2.5")
set r2 = analyze(ctx2)

if not r2.ok {
    show "Conflict in ctx2: " + r2.conflicts
    # Default resolve is "hard" — re-fetches and may remove packages
    resolve(ctx2, r2.conflicts)
    set r2 = analyze(ctx2)
    show "After hard resolve: ok=" + r2.ok

    # Three-way and: (not expr and expr and expr)
    if (r2.ok and has(ctx2, "numpy") and has(ctx2, "pandas")) {
        show "Hard resolve succeeded, numpy and pandas survived"
    } else {
        if (not r2.ok and has(ctx2, "numpy")) {
            show "Still conflicting but numpy present"
        } else {
            show "Some packages were removed during hard resolve"
        }
    }
}
output(ctx2)
outputTree(ctx2)

#  5. Delete specific packages 
show ""
show "=== Manual Delete ==="
# delete() with a list literal
delete(ctx2, ["torch"])
show "After deleting torch:"

if has(ctx2, "torch") {
    show "torch is still here (unexpected)"
} else {
    show "torch successfully removed"
}
output(ctx2)

#  6. For loop across Python versions 
# set + list literal
show ""
show "=== Multi-Version Compatibility Test ==="
set versions = ["3.10", "3.11", "3.12"]

# for loop + env(python=variable_ref) — variable ref for python version
for v in versions {
    set e = env(python=v)
    e += require("numpy", ">=1.26,<2.0")
    e += require("pandas", ">=2.0")
    set result = analyze(e)

    if result.ok {
        show "Python " + v + ": compatible"
        output(e)
        outputTree(e)
    } else {
        show "Python " + v + ": conflict — " + result.conflicts
        delete(e, result.conflicts)
        show "Python " + v + ": cleaned up via delete"
    }
}

# 7. Nested loop — test package versions across Python versions 
# require() with variable_ref for constraint
show ""
show "=== Package Version Matrix ==="
set pyVersions = ["3.11", "3.12"]
set constraints = [">=1.26,<2.0", ">=2.0"]

for pv in pyVersions {
    for c in constraints {
        set matrix = env(python=pv)
        matrix += require("numpy", c)
        set mr = analyze(matrix)

        if mr.ok {
            show "Python " + pv + " + numpy " + c + " = OK"
            output(matrix)
        } else {
            show "Python " + pv + " + numpy " + c + " = CONFLICT"
            resolve(matrix, mr.conflicts, "soft")
        }
    }
}

show ""
show "=== Showcase Complete ==="
''',
}


class PyDependGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PyDepend")
        self.root.geometry("1400x800")

        self._result = None  # cached run result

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

        # Example selector
        tk.Label(top_frame, text="Examples:", font=("Helvetica", 12)).pack(side=tk.LEFT, padx=(20, 4))
        self.example_var = tk.StringVar()
        self.example_combo = ttk.Combobox(
            top_frame, textvariable=self.example_var,
            values=list(EXAMPLES.keys()), state="readonly", width=22,
        )
        self.example_combo.pack(side=tk.LEFT)
        self.example_combo.bind("<<ComboboxSelected>>", self._on_example_selected)

        # Main paned window: left (input) + right (output panels)
        pane = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashwidth=6)
        pane.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        # Left: editor
        left_frame = tk.Frame(pane)
        tk.Label(left_frame, text="Input", font=("Helvetica", 12, "bold")).pack(anchor=tk.W)
        self.editor = scrolledtext.ScrolledText(
            left_frame, wrap=tk.NONE, font=("Courier", 13), undo=True,
        )
        self.editor.pack(fill=tk.BOTH, expand=True)
        pane.add(left_frame, stretch="always")

        # Right: stacked output panels
        right_frame = tk.Frame(pane)
        right_pane = tk.PanedWindow(right_frame, orient=tk.VERTICAL, sashwidth=4)
        right_pane.pack(fill=tk.BOTH, expand=True)

        # Debug panel
        debug_frame = tk.Frame(right_pane)
        tk.Label(debug_frame, text="Debug", font=("Helvetica", 11, "bold")).pack(anchor=tk.W)
        self.debug_text = scrolledtext.ScrolledText(
            debug_frame, wrap=tk.NONE, font=("Courier", 11), state=tk.DISABLED, height=8,
        )
        self.debug_text.pack(fill=tk.BOTH, expand=True)
        right_pane.add(debug_frame, stretch="always")

        # TOML panel with env selector
        toml_frame = tk.Frame(right_pane)
        toml_header = tk.Frame(toml_frame)
        toml_header.pack(fill=tk.X)
        tk.Label(toml_header, text="TOML Output", font=("Helvetica", 11, "bold")).pack(side=tk.LEFT)
        self.toml_env_var = tk.StringVar()
        self.toml_combo = ttk.Combobox(
            toml_header, textvariable=self.toml_env_var,
            state="readonly", width=30,
        )
        self.toml_combo.pack(side=tk.RIGHT, padx=4)
        self.toml_combo.bind("<<ComboboxSelected>>", self._on_toml_env_selected)
        self.toml_text = scrolledtext.ScrolledText(
            toml_frame, wrap=tk.NONE, font=("Courier", 11), state=tk.DISABLED, height=8,
        )
        self.toml_text.pack(fill=tk.BOTH, expand=True)
        right_pane.add(toml_frame, stretch="always")

        # Tree panel with env selector
        tree_frame = tk.Frame(right_pane)
        tree_header = tk.Frame(tree_frame)
        tree_header.pack(fill=tk.X)
        tk.Label(tree_header, text="Dep Tree", font=("Helvetica", 11, "bold")).pack(side=tk.LEFT)
        self.tree_env_var = tk.StringVar()
        self.tree_combo = ttk.Combobox(
            tree_header, textvariable=self.tree_env_var,
            state="readonly", width=30,
        )
        self.tree_combo.pack(side=tk.RIGHT, padx=4)
        self.tree_combo.bind("<<ComboboxSelected>>", self._on_tree_env_selected)
        self.tree_text = scrolledtext.ScrolledText(
            tree_frame, wrap=tk.NONE, font=("Courier", 11), state=tk.DISABLED, height=8,
        )
        self.tree_text.pack(fill=tk.BOTH, expand=True)
        right_pane.add(tree_frame, stretch="always")

        # Show panel
        show_frame = tk.Frame(right_pane)
        tk.Label(show_frame, text="Show", font=("Helvetica", 11, "bold")).pack(anchor=tk.W)
        self.show_text = scrolledtext.ScrolledText(
            show_frame, wrap=tk.NONE, font=("Courier", 11), state=tk.DISABLED, height=6,
        )
        self.show_text.pack(fill=tk.BOTH, expand=True)
        right_pane.add(show_frame, stretch="always")

        pane.add(right_frame, stretch="always")

        # Load default example
        self._load_example()

        # Keyboard shortcuts
        self.root.bind("<Command-Return>", lambda e: self._on_run())
        self.root.bind("<Control-Return>", lambda e: self._on_run())

    def _load_example(self):
        example_path = os.path.join(PROJECT_ROOT, "input.pydep")
        if os.path.exists(example_path):
            with open(example_path, "r", encoding="utf-8") as f:
                self.editor.insert("1.0", f.read())

    def _on_example_selected(self, event=None):
        name = self.example_var.get()
        if name in EXAMPLES:
            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", EXAMPLES[name])

    @staticmethod
    def _set_text(widget, text: str):
        widget.config(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text)
        widget.config(state=tk.DISABLED)

    def _on_run(self):
        source = self.editor.get("1.0", tk.END).strip()
        if not source:
            self._set_text(self.show_text, "No input to run.")
            return

        self.run_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Running...")
        for w in (self.debug_text, self.toml_text, self.tree_text, self.show_text):
            self._set_text(w, "")

        def worker():
            try:
                result = run_source(source)
            except Exception as e:
                result = {
                    "debug": f"Error:\n{e}",
                    "toml": [],
                    "tree": [],
                    "show": "",
                    "errors": [str(e)],
                }
            self.root.after(0, lambda: self._finish_run(result))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_run(self, result: dict):
        self._result = result

        # Debug panel
        self._set_text(self.debug_text, result["debug"])

        # Show panel
        self._set_text(self.show_text, result["show"])

        # TOML dropdown
        toml_labels = [label for label, _ in result["toml"]]
        self.toml_combo["values"] = toml_labels
        if toml_labels:
            self.toml_combo.current(0)
            self._on_toml_env_selected()
        else:
            self.toml_env_var.set("")
            self._set_text(self.toml_text, "(no TOML output)")

        # Tree dropdown
        tree_labels = [label for label, _ in result["tree"]]
        self.tree_combo["values"] = tree_labels
        if tree_labels:
            self.tree_combo.current(0)
            self._on_tree_env_selected()
        else:
            self.tree_env_var.set("")
            self._set_text(self.tree_text, "(no tree output)")

        self.run_btn.config(state=tk.NORMAL)
        errors = result.get("errors", [])
        if errors:
            self.status_label.config(text=f"{len(errors)} error(s)", fg="red")
        else:
            self.status_label.config(text="Done", fg="green")

    def _on_toml_env_selected(self, event=None):
        if self._result is None:
            return
        idx = self.toml_combo.current()
        if 0 <= idx < len(self._result["toml"]):
            _, toml_str = self._result["toml"][idx]
            self._set_text(self.toml_text, toml_str)

    def _on_tree_env_selected(self, event=None):
        if self._result is None:
            return
        idx = self.tree_combo.current()
        if 0 <= idx < len(self._result["tree"]):
            _, tree_str = self._result["tree"][idx]
            self._set_text(self.tree_text, tree_str)


def main():
    root = tk.Tk()
    PyDependGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
