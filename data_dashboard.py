# -*- coding: utf-8 -*-
import os
import shutil
from pathlib import Path
from datetime import datetime
from collections import Counter
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading
import math

# ─── NEON CYBERPUNK PALETTE ─────────────────────────────────────────────────
BG_DEEP    = "#070b14"   # near-black blue
BG_PANEL   = "#0d1525"   # dark navy panel
BG_CARD    = "#111d35"   # card background
BORDER     = "#1a2f55"   # subtle border
NEON_CYAN  = "#00f5ff"   # primary neon
NEON_PINK  = "#ff2d78"   # accent neon
NEON_GREEN = "#00ff9d"   # success neon
NEON_GOLD  = "#ffd700"   # highlight
TEXT_MAIN  = "#e0f0ff"   # main text
TEXT_DIM   = "#4a6a8a"   # dimmed text
TEXT_MID   = "#8ab0d0"   # mid text
GLOW_CYAN  = "#003040"   # glow bg
# ────────────────────────────────────────────────────────────────────────────


class GlowButton(tk.Canvas):
    """Custom neon glow button."""
    def __init__(self, parent, text, command=None, color=NEON_CYAN,
                 width=160, height=38, **kwargs):
        super().__init__(parent, width=width, height=height,
                         bg=BG_PANEL, highlightthickness=0, **kwargs)
        self.command  = command
        self.color    = color
        self.txt      = text
        self.w        = width
        self.h        = height
        self._draw(False)
        self.bind("<Enter>",    lambda e: self._draw(True))
        self.bind("<Leave>",    lambda e: self._draw(False))
        self.bind("<Button-1>", self._click)

    def _draw(self, hover):
        self.delete("all")
        glow = self.color if hover else self._dim(self.color, 0.3)
        fill = self._dim(self.color, 0.12) if hover else self._dim(self.color, 0.05)
        # outer glow rect
        if hover:
            for i in range(4, 0, -1):
                self.create_rectangle(i, i, self.w-i, self.h-i,
                                      outline=self._dim(self.color, 0.15*i),
                                      width=1)
        self.create_rectangle(2, 2, self.w-2, self.h-2,
                              outline=glow, fill=fill, width=1)
        # corner accents
        L = 10
        for x0,y0,dx,dy in [(2,2,L,0),(2,2,0,L),(self.w-2,2,-L,0),(self.w-2,2,0,L),
                             (2,self.h-2,L,0),(2,self.h-2,0,-L),
                             (self.w-2,self.h-2,-L,0),(self.w-2,self.h-2,0,-L)]:
            self.create_line(x0,y0,x0+dx,y0+dy, fill=self.color, width=2)
        self.create_text(self.w//2, self.h//2, text=self.txt, fill=self.color,
                         font=("Courier New", 10, "bold"))

    def _dim(self, hex_color, factor):
        c = hex_color.lstrip('#')
        r,g,b = int(c[0:2],16), int(c[2:4],16), int(c[4:6],16)
        r = min(255, int(r*factor)); g = min(255, int(g*factor)); b = min(255, int(b*factor))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _click(self, e):
        if self.command:
            self.command()


class NeonEntry(tk.Frame):
    """Neon-bordered entry widget."""
    def __init__(self, parent, textvariable=None, width=55, **kwargs):
        super().__init__(parent, bg=BG_PANEL, **kwargs)
        self.canvas = tk.Canvas(self, width=width*8, height=32,
                                bg=BG_PANEL, highlightthickness=0)
        self.canvas.pack()
        self.entry = tk.Entry(self.canvas, textvariable=textvariable,
                              bg=BG_CARD, fg=NEON_CYAN,
                              insertbackground=NEON_CYAN,
                              font=("Courier New", 10),
                              relief="flat", bd=0,
                              width=width)
        self.canvas.create_window(4, 4, anchor="nw", window=self.entry,
                                  width=width*8-8, height=24)
        self.canvas.create_rectangle(0, 0, width*8-1, 31,
                                     outline=BORDER, fill=BG_CARD)
        self.canvas.create_line(0, 31, width*8, 31, fill=NEON_CYAN, width=1)


class AnimatedCanvas(tk.Canvas):
    """Animated background with floating particles."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=BG_DEEP, highlightthickness=0, **kwargs)
        self.particles = []
        self._init_particles()
        self._animate()

    def _init_particles(self):
        import random
        for _ in range(30):
            self.particles.append({
                'x': random.uniform(0, 1200),
                'y': random.uniform(0, 50),
                'speed': random.uniform(0.2, 0.8),
                'size': random.choice([1, 1, 2]),
                'color': random.choice([NEON_CYAN, NEON_PINK, NEON_GREEN, "#ffffff"]),
                'alpha': random.uniform(0.3, 1.0),
            })

    def _animate(self):
        self.delete("particle")
        for p in self.particles:
            p['x'] -= p['speed']
            if p['x'] < 0:
                p['x'] = 1200
            self.create_oval(p['x'], p['y'],
                             p['x']+p['size'], p['y']+p['size'],
                             fill=p['color'], outline="", tags="particle")
        self.after(40, self._animate)


class StatCard(tk.Frame):
    """Neon stat card widget."""
    def __init__(self, parent, label, value="--", color=NEON_CYAN, **kwargs):
        super().__init__(parent, bg=BG_CARD,
                         highlightbackground=BORDER,
                         highlightthickness=1, **kwargs)
        self.color = color
        # top accent bar
        tk.Frame(self, bg=color, height=2).pack(fill="x")
        tk.Label(self, text=label, bg=BG_CARD, fg=TEXT_DIM,
                 font=("Courier New", 8)).pack(pady=(8,2))
        self.val_lbl = tk.Label(self, text=value, bg=BG_CARD, fg=color,
                                font=("Courier New", 16, "bold"))
        self.val_lbl.pack(pady=(0,8))

    def update(self, value):
        self.val_lbl.config(text=value)


class ModernDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("⬡ NEXUS // Data Dashboard")
        self.root.geometry("1280x820")
        self.root.configure(bg=BG_DEEP)
        self.root.resizable(True, True)

        self.target_folder = str(Path.home() / "Downloads")
        self.stats = {
            'file_types': Counter(),
            'file_sizes': [],
            'organized_count': 0,
            'total_size': 0
        }

        self._build_ui()
        self._pulse_title()

    # ─── UI BUILD ────────────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_folder_bar()
        self._build_stat_cards()
        self._build_tabs()
        self._build_statusbar()

    def _build_header(self):
        hdr = AnimatedCanvas(self.root, height=70)
        hdr.pack(fill="x")

        # Logo / title drawn on canvas
        hdr.create_text(30, 35, text="⬡", fill=NEON_CYAN,
                        font=("Courier New", 22, "bold"), anchor="w")
        self.title_id = hdr.create_text(60, 28, text="NEXUS",
                        fill=NEON_CYAN,
                        font=("Courier New", 22, "bold"), anchor="w")
        hdr.create_text(60, 50, text="PERSONAL DATA DASHBOARD // v2.0",
                        fill=TEXT_DIM, font=("Courier New", 9), anchor="w")

        # Right side datetime
        self.clock_id = hdr.create_text(1250, 35, text="", fill=TEXT_MID,
                                        font=("Courier New", 10), anchor="e")
        self._tick_clock(hdr)

        # Separator line with glow effect
        hdr.create_line(0, 69, 1280, 69, fill=NEON_CYAN, width=1)
        hdr.create_line(0, 68, 1280, 68, fill=GLOW_CYAN, width=2)

        self._header_canvas = hdr

    def _tick_clock(self, canvas):
        now = datetime.now().strftime("%Y.%m.%d  %H:%M:%S")
        canvas.itemconfig(self.clock_id, text=now)
        self.root.after(1000, lambda: self._tick_clock(canvas))

    def _pulse_title(self):
        colors = [NEON_CYAN, "#00ccdd", "#0099aa", "#00ccdd", NEON_CYAN]
        self._pulse_idx = 0
        def _step():
            c = colors[self._pulse_idx % len(colors)]
            self._header_canvas.itemconfig(self.title_id, fill=c)
            self._pulse_idx += 1
            self.root.after(400, _step)
        _step()

    def _build_folder_bar(self):
        bar = tk.Frame(self.root, bg=BG_PANEL, pady=8)
        bar.pack(fill="x", padx=0)

        # Left bracket decoration
        tk.Label(bar, text="[ TARGET ]", bg=BG_PANEL, fg=NEON_PINK,
                 font=("Courier New", 9, "bold")).pack(side="left", padx=(16,8))

        self.folder_var = tk.StringVar(value=self.target_folder)
        entry_frame = tk.Frame(bar, bg=BG_PANEL)
        entry_frame.pack(side="left", padx=(0,10))
        ne = NeonEntry(entry_frame, textvariable=self.folder_var, width=50)
        ne.pack()

        GlowButton(bar, "◈  BROWSE", command=self.browse_folder,
                   color=NEON_GOLD, width=120, height=32).pack(side="left", padx=4)
        GlowButton(bar, "⌕  SCAN", command=self.scan_folder_thread,
                   color=NEON_CYAN, width=110, height=32).pack(side="left", padx=4)

        # Separator
        tk.Frame(bar, bg=BORDER, width=1, height=32).pack(side="left", padx=12)

        GlowButton(bar, "⚙  ORGANIZE", command=self.organize_files,
                   color=NEON_GREEN, width=130, height=32).pack(side="left", padx=4)
        GlowButton(bar, "⊞  REPORT", command=self.generate_report,
                   color=NEON_PINK, width=120, height=32).pack(side="left", padx=4)

        # Bottom border
        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")

    def _build_stat_cards(self):
        row = tk.Frame(self.root, bg=BG_DEEP)
        row.pack(fill="x", padx=16, pady=10)

        cards_data = [
            ("TOTAL FILES",   "─", NEON_CYAN),
            ("TOTAL SIZE",    "─", NEON_PINK),
            ("FILE TYPES",    "─", NEON_GREEN),
            ("AVG FILE SIZE", "─", NEON_GOLD),
            ("LARGEST FILE",  "─", "#aa88ff"),
        ]
        self.stat_cards = []
        for label, val, color in cards_data:
            c = StatCard(row, label, val, color)
            c.pack(side="left", fill="x", expand=True, padx=5)
            self.stat_cards.append(c)

    def _build_tabs(self):
        # Custom tab strip
        tab_strip = tk.Frame(self.root, bg=BG_DEEP)
        tab_strip.pack(fill="x", padx=16)

        self.tab_content = tk.Frame(self.root, bg=BG_PANEL,
                                    highlightbackground=BORDER,
                                    highlightthickness=1)
        self.tab_content.pack(fill="both", expand=True, padx=16, pady=(0,10))

        self._tab_frames = {}
        self._tab_buttons = {}

        tabs = [
            ("📈  VISUALIZATIONS", "viz"),
            ("🖥  LOG  /  OUTPUT",  "log"),
            ("📋  STATISTICS",      "stats"),
        ]

        for label, key in tabs:
            btn = tk.Label(tab_strip, text=label, bg=BG_DEEP, fg=TEXT_DIM,
                           font=("Courier New", 9, "bold"), padx=16, pady=6,
                           cursor="hand2")
            btn.pack(side="left")
            btn.bind("<Button-1>", lambda e, k=key: self._switch_tab(k))
            btn.bind("<Enter>", lambda e, b=btn: b.config(fg=NEON_CYAN))
            btn.bind("<Leave>", lambda e, b=btn, k_=key: b.config(
                fg=NEON_CYAN if self._active_tab==k_ else TEXT_DIM))
            self._tab_buttons[key] = btn

            frame = tk.Frame(self.tab_content, bg=BG_PANEL)
            self._tab_frames[key] = frame

        self._active_tab = None
        self._setup_viz_tab()
        self._setup_log_tab()
        self._setup_stats_tab()
        self._switch_tab("viz")

    def _switch_tab(self, key):
        self._active_tab = key
        for k, f in self._tab_frames.items():
            f.pack_forget()
        self._tab_frames[key].pack(fill="both", expand=True)
        for k, b in self._tab_buttons.items():
            b.config(fg=NEON_CYAN if k==key else TEXT_DIM)

    def _setup_viz_tab(self):
        frame = self._tab_frames["viz"]

        plt.rcParams.update({
            'text.color': TEXT_MAIN,
            'axes.labelcolor': TEXT_MID,
            'xtick.color': TEXT_DIM,
            'ytick.color': TEXT_DIM,
        })

        self.fig = Figure(figsize=(12, 5.5), facecolor=BG_PANEL)
        self.canvas_plot = FigureCanvasTkAgg(self.fig, master=frame)
        self.canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)
        self._draw_empty_chart()

    def _setup_log_tab(self):
        frame = self._tab_frames["log"]

        header = tk.Frame(frame, bg=BG_PANEL)
        header.pack(fill="x", padx=8, pady=(8,0))
        tk.Label(header, text="// OPERATION LOG", bg=BG_PANEL, fg=NEON_CYAN,
                 font=("Courier New", 9, "bold")).pack(side="left")
        GlowButton(header, "CLEAR", command=self._clear_log,
                   color=NEON_PINK, width=70, height=24).pack(side="right", padx=4)

        txt_frame = tk.Frame(frame, bg=BORDER)
        txt_frame.pack(fill="both", expand=True, padx=8, pady=8)

        self.log_text = tk.Text(txt_frame, bg=BG_DEEP, fg=NEON_GREEN,
                                font=("Courier New", 10),
                                insertbackground=NEON_CYAN,
                                relief="flat", bd=8,
                                selectbackground=GLOW_CYAN,
                                selectforeground=NEON_CYAN)
        scrollbar = tk.Scrollbar(txt_frame, bg=BG_CARD, troughcolor=BG_DEEP,
                                 activebackground=NEON_CYAN,
                                 command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.log_text.pack(fill="both", expand=True)

        self._log("NEXUS Dashboard initialized.")
        self._log(f"Default target: {self.target_folder}")

    def _setup_stats_tab(self):
        frame = self._tab_frames["stats"]

        tk.Label(frame, text="// ANALYSIS REPORT", bg=BG_PANEL, fg=NEON_CYAN,
                 font=("Courier New", 9, "bold")).pack(anchor="w", padx=12, pady=(8,4))

        txt_frame = tk.Frame(frame, bg=BORDER)
        txt_frame.pack(fill="both", expand=True, padx=8, pady=8)

        self.stats_text = tk.Text(txt_frame, bg=BG_DEEP, fg=TEXT_MAIN,
                                  font=("Courier New", 10),
                                  relief="flat", bd=8,
                                  selectbackground=GLOW_CYAN,
                                  selectforeground=NEON_CYAN)
        sb2 = tk.Scrollbar(txt_frame, bg=BG_CARD, troughcolor=BG_DEEP,
                            activebackground=NEON_CYAN,
                            command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=sb2.set)
        sb2.pack(side="right", fill="y")
        self.stats_text.pack(fill="both", expand=True)

        # configure tags for color coding
        self.stats_text.tag_config("cyan",   foreground=NEON_CYAN)
        self.stats_text.tag_config("pink",   foreground=NEON_PINK)
        self.stats_text.tag_config("green",  foreground=NEON_GREEN)
        self.stats_text.tag_config("gold",   foreground=NEON_GOLD)
        self.stats_text.tag_config("dim",    foreground=TEXT_DIM)

    def _build_statusbar(self):
        bar = tk.Frame(self.root, bg=BG_PANEL, height=26)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)

        tk.Label(bar, text=" ⬡ NEXUS", bg=BG_PANEL, fg=NEON_CYAN,
                 font=("Courier New", 8, "bold")).pack(side="left", padx=8)

        tk.Frame(bar, bg=BORDER, width=1).pack(side="left", fill="y", pady=4)

        self.status_var = tk.StringVar(value="READY")
        tk.Label(bar, textvariable=self.status_var, bg=BG_PANEL, fg=NEON_GREEN,
                 font=("Courier New", 8)).pack(side="left", padx=10)

        # right side
        tk.Label(bar, text="[ NEXUS DATA DASHBOARD ]", bg=BG_PANEL, fg=TEXT_DIM,
                 font=("Courier New", 8)).pack(side="right", padx=8)

    # ─── HELPERS ─────────────────────────────────────────────────────────────

    def _log(self, msg, level="INFO"):
        colors = {"INFO": NEON_GREEN, "WARN": NEON_GOLD, "ERR": NEON_PINK, "OK": NEON_CYAN}
        color = colors.get(level, NEON_GREEN)
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{ts}] ")
        self.log_text.insert(tk.END, f"[{level}] ", )
        self.log_text.insert(tk.END, f"{msg}\n")
        self.log_text.see(tk.END)

    def _clear_log(self):
        self.log_text.delete(1.0, tk.END)
        self._log("Log cleared.")

    def _draw_empty_chart(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor(BG_PANEL)
        ax.text(0.5, 0.55, "NO DATA",
                ha="center", va="center",
                fontsize=32, color=BORDER,
                fontfamily="Courier New", fontweight="bold",
                transform=ax.transAxes)
        ax.text(0.5, 0.42,
                "Select a folder and click  ⌕ SCAN  to analyze",
                ha="center", va="center",
                fontsize=11, color=TEXT_DIM,
                fontfamily="Courier New",
                transform=ax.transAxes)
        ax.axis("off")
        self.canvas_plot.draw()

    def _set_status(self, msg):
        self.status_var.set(msg)

    # ─── CORE ACTIONS ────────────────────────────────────────────────────────

    def browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.target_folder)
        if folder:
            self.target_folder = folder
            self.folder_var.set(folder)
            self._log(f"Target set: {folder}")

    def scan_folder_thread(self):
        threading.Thread(target=self.scan_folder, daemon=True).start()

    def scan_folder(self):
        self._set_status("SCANNING...")
        self._log("Starting folder scan...", "INFO")
        self.target_folder = self.folder_var.get()

        self.stats = {'file_types': Counter(), 'file_sizes': [],
                      'organized_count': 0, 'total_size': 0}

        if not os.path.exists(self.target_folder):
            self._log(f"Folder not found: {self.target_folder}", "ERR")
            self._set_status("ERROR")
            return

        try:
            for item in os.listdir(self.target_folder):
                ip = os.path.join(self.target_folder, item)
                if os.path.isfile(ip):
                    ext = Path(item).suffix.lower() or ".none"
                    self.stats['file_types'][ext] += 1
                    mb = os.path.getsize(ip) / (1024*1024)
                    self.stats['file_sizes'].append(mb)
                    self.stats['total_size'] += mb

            total = sum(self.stats['file_types'].values())
            self._log(f"Scan complete — {total} files found.", "OK")
            self.root.after(0, self.update_visualizations)
            self.root.after(0, self.update_stats_display)
            self.root.after(0, self._update_cards)
            self._set_status(f"OK — {total} FILES SCANNED")
        except Exception as e:
            self._log(str(e), "ERR")
            self._set_status("ERROR")

    def _update_cards(self):
        total = sum(self.stats['file_types'].values())
        total_gb = self.stats['total_size'] / 1024
        avg = self.stats['total_size'] / max(total, 1)
        largest = max(self.stats['file_sizes']) if self.stats['file_sizes'] else 0

        self.stat_cards[0].update(f"{total:,}")
        self.stat_cards[1].update(f"{total_gb:.2f} GB")
        self.stat_cards[2].update(str(len(self.stats['file_types'])))
        self.stat_cards[3].update(f"{avg:.1f} MB")
        self.stat_cards[4].update(f"{largest:.1f} MB")

    def update_visualizations(self):
        self.fig.clear()
        self.fig.patch.set_facecolor(BG_PANEL)

        if not self.stats['file_types']:
            self._draw_empty_chart()
            return

        gs = self.fig.add_gridspec(2, 2, hspace=0.45, wspace=0.35,
                                   left=0.07, right=0.97, top=0.93, bottom=0.1)

        neon_palette = [NEON_CYAN, NEON_PINK, NEON_GREEN, NEON_GOLD,
                        "#aa88ff", "#ff8800", "#00ffcc", "#ff66aa",
                        "#88ddff", "#ffcc00"]

        # ── Pie Chart ──
        ax1 = self.fig.add_subplot(gs[0, 0])
        ax1.set_facecolor(BG_CARD)
        labels  = list(self.stats['file_types'].keys())[:8]
        sizes   = [self.stats['file_types'][l] for l in labels]
        colors  = neon_palette[:len(labels)]
        wedges, texts, pcts = ax1.pie(
            sizes, labels=None, autopct='%1.0f%%',
            colors=colors, startangle=90,
            pctdistance=0.78,
            wedgeprops=dict(width=0.55, edgecolor=BG_PANEL, linewidth=2)
        )
        for p in pcts:
            p.set_color(BG_DEEP); p.set_fontsize(7); p.set_fontfamily("Courier New")
        ax1.legend(labels, loc="lower left", fontsize=7,
                   labelcolor=TEXT_MID, framealpha=0,
                   bbox_to_anchor=(-0.15, -0.15))
        ax1.set_title("FILE TYPE SHARE", color=NEON_CYAN,
                      fontsize=9, fontfamily="Courier New", pad=10)

        # ── Size Histogram ──
        ax2 = self.fig.add_subplot(gs[0, 1])
        ax2.set_facecolor(BG_CARD)
        sizes_data = [s for s in self.stats['file_sizes'] if s < 500]
        n, bins, patches = ax2.hist(sizes_data, bins=18,
                                    color=NEON_CYAN, edgecolor=BG_PANEL,
                                    alpha=0.85, linewidth=0.5)
        # gradient color
        for i, patch in enumerate(patches):
            ratio = i / max(len(patches)-1, 1)
            r = int(0 + ratio*255)
            g = int(245 - ratio*100)
            b = int(255 - ratio*255)
            patch.set_facecolor(f"#{r:02x}{g:02x}{b:02x}")
        ax2.set_xlabel("Size (MB)", color=TEXT_MID, fontsize=8, fontfamily="Courier New")
        ax2.set_ylabel("Count",    color=TEXT_MID, fontsize=8, fontfamily="Courier New")
        ax2.set_title("SIZE DISTRIBUTION", color=NEON_CYAN,
                      fontsize=9, fontfamily="Courier New", pad=10)
        ax2.set_facecolor(BG_CARD)
        ax2.spines[:].set_color(BORDER)
        ax2.grid(axis="y", color=BORDER, alpha=0.5, linestyle="--")

        # ── Horizontal Bar (top types) ──
        ax3 = self.fig.add_subplot(gs[1, :])
        ax3.set_facecolor(BG_CARD)
        top = self.stats['file_types'].most_common(12)
        types_list, counts_list = zip(*top) if top else ([], [])
        y_pos = range(len(types_list))
        bars = ax3.barh(y_pos, counts_list, color=neon_palette[:len(types_list)],
                        height=0.6, edgecolor=BG_PANEL, linewidth=0.5)
        ax3.set_yticks(list(y_pos))
        ax3.set_yticklabels(types_list, color=TEXT_MID,
                            fontsize=8, fontfamily="Courier New")
        ax3.set_xlabel("File Count", color=TEXT_MID, fontsize=8, fontfamily="Courier New")
        ax3.set_title("TOP FILE TYPES", color=NEON_CYAN,
                      fontsize=9, fontfamily="Courier New", pad=10)
        ax3.invert_yaxis()
        ax3.spines[:].set_color(BORDER)
        ax3.grid(axis="x", color=BORDER, alpha=0.5, linestyle="--")
        for bar, count in zip(bars, counts_list):
            ax3.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                     str(int(count)), va="center", ha="left",
                     color=TEXT_MAIN, fontsize=7, fontfamily="Courier New")

        self.canvas_plot.draw()

    def update_stats_display(self):
        self.stats_text.delete(1.0, tk.END)
        total = sum(self.stats['file_types'].values())
        total_gb = self.stats['total_size'] / 1024

        def w(text, tag=None):
            if tag:
                self.stats_text.insert(tk.END, text, tag)
            else:
                self.stats_text.insert(tk.END, text)

        w("="*60 + "\n", "cyan")
        w("  NEXUS // FOLDER ANALYSIS REPORT\n", "cyan")
        w("="*60 + "\n", "cyan")
        w(f"\n  TARGET  : ", "dim"); w(f"{self.target_folder}\n")
        w(f"  SCANNED : ", "dim"); w(f"{datetime.now().strftime('%Y-%m-%d  %H:%M:%S')}\n\n")
        w("="*60 + "\n", "pink")
        w("  SUMMARY\n", "pink")
        w("="*60 + "\n", "pink")
        w(f"\n  Total Files     : ", "dim"); w(f"{total:,}\n", "green")
        w(f"  Total Size      : ", "dim"); w(f"{total_gb:.3f} GB  ({self.stats['total_size']:.1f} MB)\n", "green")
        w(f"  Unique Types    : ", "dim"); w(f"{len(self.stats['file_types'])}\n", "green")
        avg = self.stats['total_size'] / max(total, 1)
        w(f"  Avg File Size   : ", "dim"); w(f"{avg:.2f} MB\n", "gold")
        if self.stats['file_sizes']:
            w(f"  Largest         : ", "dim"); w(f"{max(self.stats['file_sizes']):.2f} MB\n", "gold")
            w(f"  Smallest        : ", "dim"); w(f"{min(self.stats['file_sizes']):.4f} MB\n", "gold")

        w(f"\n{'='*60}\n", "cyan")
        w("  FILE TYPE BREAKDOWN\n", "cyan")
        w(f"{'='*60}\n\n", "cyan")

        for ext, count in self.stats['file_types'].most_common():
            pct = (count / total * 100) if total > 0 else 0
            bar_len = int(pct / 2)
            bar = "#" * bar_len + "." * (50 - bar_len)
            w(f"  {ext:18s} ", "dim")
            w(f"{count:5,}  ", "green")
            w(f"({pct:4.1f}%)  ", "gold")
            w(f"{bar[:30]}\n", "cyan")

    def organize_files(self):
        if not messagebox.askyesno("⚠ Confirm", "Move files into categorized subfolders?"):
            return

        self._switch_tab("log")
        self._log("Starting file organization...", "INFO")

        categories = {
            'Images':      ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
            'Documents':   ['.pdf', '.doc', '.docx', '.txt', '.xlsx', '.pptx', '.odt'],
            'Videos':      ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv'],
            'Audio':       ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
            'Archives':    ['.zip', '.rar', '.7z', '.tar', '.gz'],
            'Code':        ['.py', '.js', '.html', '.css', '.java', '.cpp', '.c', '.json'],
            'Executables': ['.exe', '.msi', '.dmg', '.app', '.deb']
        }

        organized = 0
        for item in os.listdir(self.target_folder):
            ip = os.path.join(self.target_folder, item)
            if os.path.isfile(ip):
                ext = Path(item).suffix.lower()
                cat = next((c for c, exts in categories.items() if ext in exts), "Others")
                cat_folder = os.path.join(self.target_folder, f"_{cat}")
                os.makedirs(cat_folder, exist_ok=True)
                try:
                    dest = os.path.join(cat_folder, item)
                    if os.path.exists(dest):
                        stem = Path(item).stem; sfx = Path(item).suffix; n = 1
                        while os.path.exists(dest):
                            dest = os.path.join(cat_folder, f"{stem}_{n}{sfx}"); n += 1
                    shutil.move(ip, dest)
                    organized += 1
                    self._log(f"MOVED  {item}  >>  _{cat}", "OK")
                    self.root.update()
                except Exception as e:
                    self._log(f"FAILED {item}: {e}", "ERR")

        self._log(f"Done. {organized} files organized.", "OK")
        self._set_status(f"OK — {organized} FILES ORGANIZED")
        messagebox.showinfo("Done", f"Organized {organized} files successfully!")
        self.scan_folder()

    def generate_report(self):
        if not self.stats['file_types']:
            messagebox.showwarning("⚠", "Scan a folder first.")
            return

        path = os.path.join(self.target_folder,
                            f"NEXUS_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        try:
            total = sum(self.stats['file_types'].values())
            with open(path, 'w', encoding='utf-8') as f:
                f.write("="*70 + "\n")
                f.write("  NEXUS // FOLDER ANALYSIS REPORT\n")
                f.write("="*70 + "\n\n")
                f.write(f"Generated : {datetime.now()}\n")
                f.write(f"Folder    : {self.target_folder}\n\n")
                f.write(f"Total Files : {total:,}\n")
                f.write(f"Total Size  : {self.stats['total_size']/1024:.3f} GB\n\n")
                f.write("FILE TYPE BREAKDOWN\n" + "-"*40 + "\n")
                for ext, count in self.stats['file_types'].most_common():
                    pct = (count/total*100) if total else 0
                    f.write(f"  {ext:20s}  {count:6,}  ({pct:.1f}%)\n")
            self._log(f"Report saved: {path}", "OK")
            messagebox.showinfo("Saved", f"Report saved:\n{path}")
        except Exception as e:
            self._log(str(e), "ERR")
            messagebox.showerror("Error", str(e))


def main():
    root = tk.Tk()
    app = ModernDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()