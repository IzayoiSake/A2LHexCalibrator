"""共享轴 MAP 编辑器：轴为只读物理值，表值沿用会话校验与撤销。"""
import tkinter as tk
from tkinter import ttk, messagebox

from ..backend.services.editing import EditService


def open_matrix(app, selected):
    p = selected.parameter
    nx, ny = p.dimensions
    groups = {name: [] for name in (*p.axis_refs, p.name)}
    for entry in app.session.entries:
        if entry.parameter.name in groups:
            groups[entry.parameter.name].append(entry)
    win = tk.Toplevel(app)
    win.withdraw()
    win.transient(app)
    win.title(f"{p.name} · {nx} × {ny}")
    win.columnconfigure(0, weight=1)
    win.rowconfigure(1, weight=1)
    ttk.Label(win, text=app.tr("matrix.axes", x=p.axis_refs[0], y=p.axis_refs[1])).grid(row=0, sticky="w")
    canvas = tk.Canvas(win, highlightthickness=0)
    canvas.grid(row=1, column=0, sticky="nsew")
    for direction, row, col, sticky in (("horizontal", 2, 0, "ew"), ("vertical", 1, 1, "ns")):
        horizontal = direction == "horizontal"
        bar = ttk.Scrollbar(win, orient=direction, command=canvas.xview if horizontal else canvas.yview)
        bar.grid(row=row, column=col, sticky=sticky)
        canvas.configure(**{("xscrollcommand" if horizontal else "yscrollcommand"): bar.set})
    grid = ttk.Frame(canvas)
    canvas.create_window(0, 0, anchor="nw", window=grid)
    grid.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))
    cells = []
    active = None
    for axis, name in enumerate(p.axis_refs):
        for i, entry in enumerate(groups[name]):
            row, col = (i+1, 0) if axis == 0 else (0, i+1)
            ttk.Label(grid, text=f"[{i}] {entry.display()}").grid(row=row, column=col, sticky="ew")
    for x in range(nx):
        for y in range(ny):
            entry = groups[p.name][p.map_index(x,y)]
            initial = entry.display()
            box = ttk.Entry(grid, width=max(10, len(initial)+1))
            box.insert(0, initial)
            if entry.error or entry.original is None or p.readonly:
                box.state(["readonly"])
            box.grid(row=x+1, column=y+1, sticky="ew")
            cells.append((entry, box, initial))
            if entry is selected:
                active = box

    def commit():
        changes = []
        for entry, box, initial in cells:
            if box.get() != initial:
                try:
                    changes.append((entry, app.session.validate_value(entry, box.get())))
                except (ValueError, OverflowError) as exc:
                    messagebox.showerror(entry.name, str(exc), parent=win)
                    box.focus_set()
                    return
        EditService.apply(changes, app.history)
        win.destroy()
        app.refresh()

    footer = ttk.Frame(win)
    footer.grid(row=3, sticky="e")
    ttk.Button(footer, text=app.tr("common.cancel"), command=win.destroy).pack(side="left")
    ttk.Button(footer, text=app.tr("editing.confirm_change"), command=commit).pack(side="left")
    app.center_dialog(win, 0.9, 0.85)
    win.grab_set()
    app.install_edit_keys(win, commit, active)
    active.focus_set()
