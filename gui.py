"""
Red-Black Tree — Tkinter GUI
CSE227: Data Structures II - Assignment 3
Alexandria University - Spring 2026
"""

import tkinter as tk
from tkinter import filedialog, messagebox, font as tkfont
import math

# ── RBT core (reused as-is) ──────────────────
from red_black_tree import RedBlackTree, RED, BLACK, inorder_collect

# ── Easter egg 🥚  (see _show_about) ─────────


# ══════════════════════════════════════════════
#  Colour palette & design tokens
# ══════════════════════════════════════════════
BG_DARK           = "#0f1117"
BG_CARD           = "#1a1d27"
BG_INPUT          = "#252836"
BORDER_SUBTLE     = "#2d3044"
ACCENT_BLUE       = "#6c8cff"
ACCENT_BLUE_HOVER = "#8fa8ff"
ACCENT_GREEN      = "#4ade80"
ACCENT_RED        = "#f87171"
ACCENT_AMBER      = "#fbbf24"
TEXT_PRIMARY       = "#e8eaed"
TEXT_SECONDARY     = "#9ca3af"
TEXT_MUTED         = "#6b7280"

# RBT node colours for the visualizer
NODE_RED           = "#dc2626"
NODE_RED_RING      = "#fca5a5"
NODE_BLACK         = "#1e293b"
NODE_BLACK_RING    = "#94a3b8"
NODE_TEXT           = "#ffffff"

FONT_FAMILY  = "Segoe UI"
FONT_MONO    = "Consolas"


# ══════════════════════════════════════════════
#  Main Application
# ══════════════════════════════════════════════
class DictionaryApp(tk.Tk):
    """Tkinter GUI wrapper around the Red-Black Tree dictionary."""

    def __init__(self):
        super().__init__()

        self.title("RBT English Dictionary")
        self.configure(bg=BG_DARK)
        self.minsize(1100, 720)
        self.geometry("1280x800")

        # ── State ──
        self.rbt = RedBlackTree()
        self.dict_file = None          # currently loaded file path

        # ── Fonts ──
        self.fnt_title   = tkfont.Font(family=FONT_FAMILY, size=18, weight="bold")
        self.fnt_heading  = tkfont.Font(family=FONT_FAMILY, size=13, weight="bold")
        self.fnt_body     = tkfont.Font(family=FONT_FAMILY, size=11)
        self.fnt_body_b   = tkfont.Font(family=FONT_FAMILY, size=11, weight="bold")
        self.fnt_small    = tkfont.Font(family=FONT_FAMILY, size=9)
        self.fnt_mono     = tkfont.Font(family=FONT_MONO,   size=11)
        self.fnt_stat_val = tkfont.Font(family=FONT_MONO,   size=22, weight="bold")
        self.fnt_stat_lbl = tkfont.Font(family=FONT_FAMILY, size=9)
        self.fnt_node     = tkfont.Font(family=FONT_MONO,   size=8, weight="bold")

        self._build_ui()
        self._refresh_stats()

    # ──────────────────────────────────────────
    #  UI Construction
    # ──────────────────────────────────────────
    def _build_ui(self):
        # ── Title bar ──
        title_frame = tk.Frame(self, bg=BG_DARK)
        title_frame.pack(fill="x", padx=24, pady=(18, 6))

        tk.Label(
            title_frame, text="📖  RBT English Dictionary",
            font=self.fnt_title, fg=ACCENT_BLUE, bg=BG_DARK
        ).pack(side="left")

        about_btn = tk.Button(
            title_frame, text="ℹ  About", font=self.fnt_small,
            fg=TEXT_SECONDARY, bg=BG_CARD, activebackground=BG_INPUT,
            activeforeground=TEXT_PRIMARY, bd=0, padx=12, pady=4,
            cursor="hand2", command=self._show_about
        )
        about_btn.pack(side="right")

        # ── Main two-column layout ──
        main = tk.PanedWindow(
            self, orient="horizontal", bg=BG_DARK,
            sashwidth=4, sashrelief="flat"
        )
        main.pack(fill="both", expand=True, padx=20, pady=10)

        # LEFT panel  (controls + stats)
        left = tk.Frame(main, bg=BG_DARK, width=370)
        main.add(left, minsize=340, stretch="never")

        # RIGHT panel (tree visualizer)
        right = tk.Frame(main, bg=BG_DARK)
        main.add(right, stretch="always")

        self._build_left_panel(left)
        self._build_right_panel(right)

        # ── Status bar ──
        self.status_var = tk.StringVar(value="Ready — load a dictionary file to begin.")
        status = tk.Label(
            self, textvariable=self.status_var,
            font=self.fnt_small, fg=TEXT_MUTED, bg=BG_DARK,
            anchor="w", padx=28, pady=6
        )
        status.pack(fill="x", side="bottom")

    # ─── Left panel ──────────────────────────
    def _build_left_panel(self, parent):
        # ── Load Dictionary card ──
        self._card(parent, "📂  Load Dictionary", self._build_load_section)

        # ── Insert Word card ──
        self._card(parent, "➕  Insert Word", self._build_insert_section)

        # ── Look-up card ──
        self._card(parent, "🔍  Look-up a Word", self._build_lookup_section)

        # ── Stats panel ──
        self._card(parent, "📊  Live Statistics", self._build_stats_section)

    def _card(self, parent, title, build_fn):
        """Create a styled card container."""
        frame = tk.Frame(parent, bg=BG_CARD, highlightbackground=BORDER_SUBTLE,
                         highlightthickness=1, padx=16, pady=12)
        frame.pack(fill="x", pady=6)

        tk.Label(frame, text=title, font=self.fnt_heading,
                 fg=TEXT_PRIMARY, bg=BG_CARD, anchor="w").pack(fill="x", pady=(0, 8))

        build_fn(frame)

    # ── Load section ──
    def _build_load_section(self, parent):
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x")
        self._styled_button(row, "Choose File…", self._load_dictionary, ACCENT_BLUE)

    # ── Insert section ──
    def _build_insert_section(self, parent):
        self.insert_entry = self._styled_entry(parent, "Type a word…")
        self.insert_entry.bind("<Return>", lambda e: self._insert_word())
        btn_row = tk.Frame(parent, bg=BG_CARD)
        btn_row.pack(fill="x", pady=(6, 0))
        self._styled_button(btn_row, "Insert", self._insert_word, ACCENT_GREEN)

        self.insert_result = tk.Label(parent, text="", font=self.fnt_small,
                                      fg=TEXT_SECONDARY, bg=BG_CARD, anchor="w",
                                      wraplength=310, justify="left")
        self.insert_result.pack(fill="x", pady=(6, 0))

    # ── Lookup section ──
    def _build_lookup_section(self, parent):
        self.lookup_entry = self._styled_entry(parent, "Type a word…")
        self.lookup_entry.bind("<Return>", lambda e: self._lookup_word())
        btn_row = tk.Frame(parent, bg=BG_CARD)
        btn_row.pack(fill="x", pady=(6, 0))
        self._styled_button(btn_row, "Search", self._lookup_word, ACCENT_BLUE)

        self.lookup_result = tk.Label(parent, text="", font=self.fnt_body,
                                      fg=TEXT_SECONDARY, bg=BG_CARD, anchor="w",
                                      wraplength=310, justify="left")
        self.lookup_result.pack(fill="x", pady=(6, 0))

    # ── Stats section ──
    def _build_stats_section(self, parent):
        grid = tk.Frame(parent, bg=BG_CARD)
        grid.pack(fill="x")
        grid.columnconfigure((0, 1, 2), weight=1)

        self.stat_size   = self._stat_box(grid, "SIZE",         0)
        self.stat_height = self._stat_box(grid, "HEIGHT",       1)
        self.stat_bh     = self._stat_box(grid, "BLACK HEIGHT", 2)

    def _stat_box(self, parent, label, col):
        """Single stat tile."""
        f = tk.Frame(parent, bg=BG_INPUT, padx=8, pady=8)
        f.grid(row=0, column=col, padx=3, sticky="nsew")

        val = tk.Label(f, text="—", font=self.fnt_stat_val,
                       fg=ACCENT_BLUE, bg=BG_INPUT)
        val.pack()
        tk.Label(f, text=label, font=self.fnt_stat_lbl,
                 fg=TEXT_MUTED, bg=BG_INPUT).pack()
        return val

    # ─── Right panel (Tree Visualizer) ───────
    def _build_right_panel(self, parent):
        header = tk.Frame(parent, bg=BG_DARK)
        header.pack(fill="x", pady=(0, 6))
        tk.Label(header, text="🌳  Tree Visualizer", font=self.fnt_heading,
                 fg=TEXT_PRIMARY, bg=BG_DARK).pack(side="left")

        # Legend
        legend = tk.Frame(header, bg=BG_DARK)
        legend.pack(side="right")
        self._legend_dot(legend, NODE_RED,   "Red")
        self._legend_dot(legend, NODE_BLACK, "Black")

        canvas_frame = tk.Frame(parent, bg=BG_CARD,
                                highlightbackground=BORDER_SUBTLE,
                                highlightthickness=1)
        canvas_frame.pack(fill="both", expand=True)

        self.tree_canvas = tk.Canvas(canvas_frame, bg=BG_CARD,
                                     highlightthickness=0, cursor="hand2")
        self.tree_canvas.pack(fill="both", expand=True)

        # Scroll bindings for zoom
        self._zoom_scale = 1.0
        self.tree_canvas.bind("<MouseWheel>", self._on_zoom)
        # Pan support
        self.tree_canvas.bind("<ButtonPress-1>", self._pan_start)
        self.tree_canvas.bind("<B1-Motion>", self._pan_move)

        self.tree_canvas.bind("<Configure>", lambda e: self._draw_tree())

    def _legend_dot(self, parent, color, label):
        f = tk.Frame(parent, bg=BG_DARK)
        f.pack(side="left", padx=(12, 0))
        c = tk.Canvas(f, width=14, height=14, bg=BG_DARK, highlightthickness=0)
        c.pack(side="left", padx=(0, 4))
        c.create_oval(2, 2, 12, 12, fill=color, outline="")
        tk.Label(f, text=label, font=self.fnt_small, fg=TEXT_SECONDARY, bg=BG_DARK).pack(side="left")

    # ──────────────────────────────────────────
    #  Widget helpers
    # ──────────────────────────────────────────
    def _styled_entry(self, parent, placeholder=""):
        """Dark themed entry with placeholder."""
        var = tk.StringVar()
        e = tk.Entry(
            parent, textvariable=var, font=self.fnt_mono,
            bg=BG_INPUT, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY,
            relief="flat", bd=0, highlightthickness=1,
            highlightbackground=BORDER_SUBTLE,
            highlightcolor=ACCENT_BLUE
        )
        e.pack(fill="x", ipady=6)

        # Placeholder behaviour
        def _on_focus_in(ev):
            if var.get() == placeholder:
                e.delete(0, "end")
                e.config(fg=TEXT_PRIMARY)

        def _on_focus_out(ev):
            if not var.get().strip():
                e.insert(0, placeholder)
                e.config(fg=TEXT_MUTED)

        var.set(placeholder)
        e.config(fg=TEXT_MUTED)
        e.bind("<FocusIn>", _on_focus_in)
        e.bind("<FocusOut>", _on_focus_out)

        return e

    def _styled_button(self, parent, text, command, color=ACCENT_BLUE):
        b = tk.Button(
            parent, text=text, font=self.fnt_body_b,
            fg="#ffffff", bg=color, activebackground=color,
            activeforeground="#ffffff", bd=0, padx=18, pady=6,
            cursor="hand2", command=command, relief="flat"
        )
        b.pack(side="left")

        # hover effect
        lighter = self._lighten(color, 0.15)
        b.bind("<Enter>", lambda e: b.config(bg=lighter))
        b.bind("<Leave>", lambda e: b.config(bg=color))

        return b

    @staticmethod
    def _lighten(hex_color, factor):
        """Lighten a hex colour by factor (0-1)."""
        r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
        r = min(255, int(r + (255 - r) * factor))
        g = min(255, int(g + (255 - g) * factor))
        b = min(255, int(b + (255 - b) * factor))
        return f"#{r:02x}{g:02x}{b:02x}"

    # ──────────────────────────────────────────
    #  Actions
    # ──────────────────────────────────────────
    def _load_dictionary(self):
        path = filedialog.askopenfilename(
            title="Select dictionary file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not path:
            return

        self.rbt = RedBlackTree()          # fresh tree
        count = 0
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    word = line.strip().lower()
                    if word:
                        self.rbt.insert(word)
                        count += 1
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to read file:\n{exc}")
            return

        self.dict_file = path
        self.status_var.set(
            f"✅  Loaded {count} words from {path.split('/')[-1]}   |   "
            f"Size={self.rbt.get_size()}   Height={self.rbt.get_height()}   "
            f"BH={self.rbt.get_black_height()}"
        )
        self._refresh_stats()
        self._draw_tree()

    def _get_entry_text(self, entry):
        """Return cleaned entry text, ignoring placeholder."""
        text = entry.get().strip()
        if text in ("Type a word…", ""):
            return ""
        return text.lower()

    def _insert_word(self):
        word = self._get_entry_text(self.insert_entry)
        if not word:
            self.insert_result.config(text="⚠  Please enter a word.", fg=ACCENT_AMBER)
            return

        inserted = self.rbt.insert(word)
        if inserted:
            # Persist to file
            if self.dict_file:
                words = []
                inorder_collect(self.rbt.root, self.rbt.NIL, words)
                with open(self.dict_file, "w", encoding="utf-8") as f:
                    for w in words:
                        f.write(w + "\n")

            self.insert_result.config(
                text=(f'✅  "{word}" inserted   |   '
                      f'Size={self.rbt.get_size()}   '
                      f'Height={self.rbt.get_height()}   '
                      f'BH={self.rbt.get_black_height()}'),
                fg=ACCENT_GREEN
            )
            self._refresh_stats()
            self._draw_tree()
        else:
            self.insert_result.config(
                text="❌  ERROR: Word already in the dictionary!",
                fg=ACCENT_RED
            )

    def _lookup_word(self):
        word = self._get_entry_text(self.lookup_entry)
        if not word:
            self.lookup_result.config(text="⚠  Please enter a word.", fg=ACCENT_AMBER)
            return

        if self.rbt.search(word):
            self.lookup_result.config(
                text=f'✅  YES — "{word}" found in dictionary.',
                fg=ACCENT_GREEN
            )
        else:
            self.lookup_result.config(
                text=f'❌  NO — "{word}" not found.',
                fg=ACCENT_RED
            )

    def _refresh_stats(self):
        self.stat_size.config(text=str(self.rbt.get_size()))
        h = self.rbt.get_height()
        self.stat_height.config(text=str(h) if h >= 0 else "—")
        bh = self.rbt.get_black_height()
        self.stat_bh.config(text=str(bh) if bh > 0 else "—")

    def _show_about(self):
        import antigravity  # noqa: F401  — Easter egg 🥚
        messagebox.showinfo(
            "About",
            "RBT English Dictionary  v1.0\n\n"
            "CSE227 — Data Structures II\n"
            "Alexandria University — Spring 2026\n\n"
            "Built with Python & Tkinter 🐍\n"
            "Powered by antigravity ✨"
        )

    # ──────────────────────────────────────────
    #  Tree Visualizer
    # ──────────────────────────────────────────
    _BASE_NODE_R = 22        # base node circle radius (before zoom)
    _BASE_H_GAP  = 12        # base horizontal gap between nodes
    _BASE_V_GAP  = 58        # base vertical gap between levels

    def _draw_tree(self):
        c = self.tree_canvas
        c.delete("all")

        if self.rbt.root == self.rbt.NIL:
            cw = c.winfo_width()  or 800
            ch = c.winfo_height() or 500
            c.create_text(cw // 2, ch // 2,
                          text="Tree is empty.\nLoad a dictionary or insert words to visualize.",
                          font=self.fnt_body, fill=TEXT_MUTED, justify="center")
            return

        zoom = self._zoom_scale

        # Apply zoom to base dimensions
        r   = max(4, int(self._BASE_NODE_R * zoom))
        gap = max(2, int(self._BASE_H_GAP  * zoom))
        v_gap = max(12, int(self._BASE_V_GAP * zoom))

        # 1▸ Assign x-coordinates via in-order index
        positions = {}   # id(node) -> (x_index, depth, node)
        idx = [0]

        def assign(node, depth):
            if node == self.rbt.NIL:
                return
            assign(node.left, depth + 1)
            positions[id(node)] = (idx[0], depth, node)
            idx[0] += 1
            assign(node.right, depth + 1)

        assign(self.rbt.root, 0)

        if not positions:
            return

        n_nodes   = len(positions)
        max_depth = max(d for (_, d, _) in positions.values())

        # 2▸ Map indices to pixel coordinates
        cw = c.winfo_width()  or 800
        ch = c.winfo_height() or 500

        x_step = 2 * r + gap
        y_step = v_gap

        total_w = n_nodes * x_step
        total_h = (max_depth + 1) * y_step + 2 * r + 40

        # Centre the tree (use pan offset stored in canvas scroll)
        x_off = max(20, (cw - total_w) // 2)
        y_off = 30

        coords = {}   # id(node) -> (cx, cy)
        for nid, (xi, depth, node) in positions.items():
            cx = x_off + xi * x_step + x_step // 2
            cy = y_off + depth * y_step + r
            coords[nid] = (cx, cy)

        # 3▸ Draw edges first (behind nodes)
        def draw_edges(node):
            if node == self.rbt.NIL:
                return
            nid = id(node)
            if nid not in coords:
                return
            cx, cy = coords[nid]
            for child in (node.left, node.right):
                if child != self.rbt.NIL and id(child) in coords:
                    ccx, ccy = coords[id(child)]
                    c.create_line(cx, cy, ccx, ccy,
                                  fill=BORDER_SUBTLE,
                                  width=max(1, r // 10))
            draw_edges(node.left)
            draw_edges(node.right)

        draw_edges(self.rbt.root)

        # 4▸ Draw nodes with text that scales with zoom
        font_size = max(5, int(9 * zoom))

        for nid, (cx, cy) in coords.items():
            _, _, node = positions[nid]
            fill = NODE_RED if node.color == RED else NODE_BLACK
            ring = NODE_RED_RING if node.color == RED else NODE_BLACK_RING

            # Outer ring
            c.create_oval(cx - r - 2, cy - r - 2,
                          cx + r + 2, cy + r + 2,
                          fill=ring, outline="")
            # Inner fill
            c.create_oval(cx - r, cy - r,
                          cx + r, cy + r,
                          fill=fill, outline="")

            # Label — truncate only when *really* tiny
            label = str(node.data)
            max_chars = max(1, r // 4)
            if len(label) > max_chars:
                label = label[:max_chars - 1] + "…" if max_chars > 1 else label[0]

            c.create_text(cx, cy, text=label,
                          fill=NODE_TEXT,
                          font=(FONT_MONO, font_size, "bold"))

        # 5▸ Set scroll region so panning works beyond the visible area
        bbox = c.bbox("all")
        if bbox:
            pad = 60
            c.configure(scrollregion=(bbox[0] - pad, bbox[1] - pad,
                                      bbox[2] + pad, bbox[3] + pad))

    # ── Pan ───────────────────────────────────
    def _pan_start(self, event):
        self.tree_canvas.scan_mark(event.x, event.y)

    def _pan_move(self, event):
        self.tree_canvas.scan_dragto(event.x, event.y, gain=1)

    # ── Zoom (redraw approach) ────────────────
    def _on_zoom(self, event):
        factor = 1.15 if event.delta > 0 else 1 / 1.15
        new_zoom = self._zoom_scale * factor
        # Clamp between 0.15x and 5x
        new_zoom = max(0.15, min(5.0, new_zoom))
        if new_zoom != self._zoom_scale:
            self._zoom_scale = new_zoom
            self._draw_tree()


# ══════════════════════════════════════════════
#  Entry point
# ══════════════════════════════════════════════
if __name__ == "__main__":
    app = DictionaryApp()
    app.mainloop()
