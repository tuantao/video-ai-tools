"""
VideoAI launcher: one entry point that opens any of the tools in this folder.

Run:
    python main.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import tkinter as tk
from tkinter import messagebox, ttk

from gemini_full_video_editor import i18n
from gemini_full_video_editor.paths import APP_DIR, FROZEN, TOOL_FLAG, tool_command
from gemini_full_video_editor.ui_fit import scroll_body
from gemini_full_video_editor import ui_theme


ROOT = Path(__file__).resolve().parent

TOOLS = (
    (
        "Thư viện video (short, ngôn ngữ, đã đăng)",
        "Chọn thư mục: xem mọi video theo thư mục hoặc danh sách; video dài nào chưa có short, chưa có bản ES/EN, chưa up.",
        ROOT / "gemini_video_library.py",
    ),
    (
        "Cắt Short từ video dài",
        "Gemini đọc SRT của video dài, chọn các đoạn hay và xuất nhiều video short.",
        ROOT / "gemini_video_short_cutter.py",
    ),
    (
        "Full Video Editor (giọng mới)",
        "Dựng lại video gốc theo timeline giọng đọc mới, Gemini lên edit plan.",
        ROOT / "gemini_ai_full_video_editor.py",
    ),
    (
        "Tự lên kịch bản + TTS + dựng video",
        "Từ ý tưởng: Gemini viết kịch bản, tạo ảnh, TTS và dựng video hoàn chỉnh.",
        ROOT / "gemini_ttsforfree_video_tool.py",
    ),
    (
        "Sửa SRT bằng Gemini",
        "Dán SRT bị nhận sai chữ + văn bản mẫu/ngữ cảnh; Gemini sửa chữ, giữ nguyên timestamp.",
        ROOT / "gemini_srt_fixer.py",
    ),
    (
        "Dịch nhiều file SRT bằng Gemini",
        "Chọn ngôn ngữ, dịch batch song song, luân phiên Flash/Flash-Lite và rà xưng hô sau dịch.",
        ROOT / "gemini_srt_translation.py",
    ),
    (
        "Video → SRT + Title/Desc/Thumbnail",
        "Tải nhiều video, Gemini lấy SRT rồi viết title, description, prompt thumbnail; gắn nhạc nền hàng loạt.",
        ROOT / "gemini_video_meta.py",
    ),
    (
        "YouTube → Phân tích video bằng Gemini",
        "Tải title, description, thumbnail và số liệu kênh YouTube; nhờ Gemini phân tích và đề xuất cải thiện.",
        ROOT / "gemini_youtube_analysis.py",
    ),
    (
        "Ghép nhiều video thành video dài",
        "Từ SRT của nhiều short: Gemini viết kịch bản dài, TTS For Free đọc giọng mới, dựng 1 video và cắt khoảng lặng.",
        ROOT / "gemini_long_video.py",
    ),
    (
        "Video dài → Short viết lại kịch bản",
        "Gemini tìm ý tưởng short trong video dài, viết lại lời, TTS For Free đọc, dựng dọc 9:16 và cắt khoảng lặng.",
        ROOT / "gemini_long_to_short.py",
    ),
    (
        "Thêm giọng từ SRT vào video",
        "Tải nhiều video, dán SRT cho từng video; TTS For Free đọc SRT rồi ghép giọng vào video gốc.",
        ROOT / "gemini_srt_voiceover.py",
    ),
    (
        "Cắt khoảng lặng MP3 + MP4",
        "Nhiều cặp MP3+MP4 song song: rút ngắn chỗ ngừng dài giữa 2 câu, cắt MP4 y chang; xuất ngang hoặc dọc 9:16.",
        ROOT / "silence_trimmer.py",
    ),
    (
        "Render nhanh: che chữ, phụ đề, logo, thay âm thanh",
        "Kéo vùng làm mờ che chữ cũ, kéo vị trí phụ đề SRT, gắn logo, tắt tiếng gốc + ghép audio mới; nhiều video cùng bố cục.",
        ROOT / "quick_render.py",
    ),
    (
        "Đăng Facebook Fanpage (qua Zernio)",
        "Đăng Reel, video, ảnh, bài viết lên fanpage; đăng ngay hoặc lên lịch, Zernio tự đăng đúng giờ (tắt máy cũng được).",
        ROOT / "facebook_post.py",
    ),
    (
        "Tải video (Bilibili, YouTube...)",
        "Tải video/audio bằng yt-dlp. Cần: pip install PySide6 yt-dlp.",
        ROOT / "download_bilibili" / "main.py",
    ),
)

# One glyph per tool, shown on its launcher card (keyed by script stem).
TOOL_ICONS = {
    "gemini_video_library": "▦",
    "gemini_video_short_cutter": "✂",
    "gemini_ai_full_video_editor": "▶",
    "gemini_ttsforfree_video_tool": "✦",
    "gemini_srt_fixer": "Aa",
    "gemini_srt_translation": "文A",
    "gemini_video_meta": "☰",
    "gemini_youtube_analysis": "↗",
    "gemini_long_video": "≣",
    "gemini_long_to_short": "↧",
    "gemini_srt_voiceover": "♪",
    "silence_trimmer": "∿",
    "quick_render": "⚡",
    "facebook_post": "f",
    "main": "⇩",
}


class LauncherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        # Scrolls instead of cutting off tools on a small screen.
        self.body = scroll_body(root)
        self.status_var = tk.StringVar(value="Chọn một tool để mở.")
        self.language_var = tk.StringVar(value=i18n.LANGUAGES[i18n.current_language()])
        self.main: ttk.Frame | None = None
        self._build()

    def _build(self) -> None:
        """(Re)build the window, so switching language applies right away."""
        if self.main is not None:
            self.main.destroy()
        self.root.title("VideoAI — TaoF")
        self.root.geometry("1020x780")
        self.root.minsize(780, 560)
        main = self.main = ttk.Frame(self.body, padding=(22, 18))
        main.pack(fill="both", expand=True)

        header = ttk.Frame(main)
        header.pack(fill="x")
        logo = tk.Canvas(header, width=56, height=56, highlightthickness=0,
                         background=ui_theme.BG)
        logo.pack(side="left")
        logo.create_rectangle(2, 2, 54, 54, fill=ui_theme.CARD, outline=ui_theme.BORDER)
        # Equalizer bars, mint to violet, like a music visualizer.
        for index, (height, color) in enumerate(
            [(16, ui_theme.ACCENT), (30, "#3ddc97"), (40, "#5eead4"),
             (26, "#a78bfa"), (18, ui_theme.VIOLET)]
        ):
            x = 11 + index * 8
            logo.create_rectangle(x, 46 - height, x + 5, 46, fill=color, outline="")
        titles = ttk.Frame(header)
        titles.pack(side="left", padx=(14, 0))
        title_row = ttk.Frame(titles)
        title_row.pack(anchor="w")
        ttk.Label(title_row, text="VideoAI", style="Title.TLabel").pack(side="left")
        ttk.Label(title_row, text=" TaoF", style="Accent.TLabel").pack(side="left")
        ttk.Label(titles, text="Cắt Short · phụ đề · lồng tiếng · đăng hàng loạt",
                  style="Muted.TLabel").pack(anchor="w")

        language = ttk.Combobox(
            header, textvariable=self.language_var, values=list(i18n.LANGUAGES.values()),
            state="readonly", width=12,
        )
        toggle = ttk.Button(
            header,
            text="☀ Sáng" if ui_theme.current_mode() == "dark" else "☾ Tối",
            command=self._toggle_theme,
        )
        toggle.pack(side="right", padx=(10, 0))
        language.pack(side="right")
        language.bind("<<ComboboxSelected>>", lambda _e: self._change_language())
        ttk.Label(header, text="Ngôn ngữ / Language", style="Muted.TLabel").pack(
            side="right", padx=(0, 8))

        search_row = ttk.Frame(main)
        search_row.pack(fill="x", pady=(18, 6))
        ttk.Label(search_row, text="⌕", font=(ui_theme.FONT, 14),
                  foreground=ui_theme.ACCENT).pack(side="left", padx=(2, 8))
        self.search_var = tk.StringVar()
        search = ttk.Entry(search_row, textvariable=self.search_var)
        search.pack(side="left", fill="x", expand=True)
        search.bind("<KeyRelease>", lambda _e: self._render_cards())
        ttk.Label(main, text="Mỗi tool mở trong một cửa sổ riêng; có thể mở nhiều tool cùng lúc.",
                  style="Muted.TLabel").pack(anchor="w", pady=(0, 10))

        self.cards = ttk.Frame(main)
        self.cards.pack(fill="both", expand=True)
        self.cards.columnconfigure(0, weight=1, uniform="cards")
        self.cards.columnconfigure(1, weight=1, uniform="cards")
        self._render_cards()

        ttk.Separator(main).pack(fill="x", pady=(14, 8))
        ttk.Label(main, textvariable=self.status_var, style="Muted.TLabel").pack(anchor="w")

    def _render_cards(self) -> None:
        for child in self.cards.winfo_children():
            child.destroy()
        query = self.search_var.get().strip().lower()
        shown = [
            tool for tool in TOOLS
            if not query or query in tool[0].lower() or query in tool[1].lower()
        ]
        if not shown:
            ttk.Label(self.cards, text="Không có tool nào khớp.",
                      style="Muted.TLabel").grid(row=0, column=0, sticky="w", pady=12)
            return
        for index, (title, description, script) in enumerate(shown):
            row, column = divmod(index, 2)
            card = tk.Frame(self.cards, background=ui_theme.CARD, cursor="hand2",
                            highlightbackground=ui_theme.BORDER, highlightthickness=1)
            card.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)
            inner = tk.Frame(card, background=ui_theme.CARD)
            inner.pack(fill="both", expand=True, padx=16, pady=14)
            icon = tk.Label(inner, text=TOOL_ICONS.get(script.stem, "▶"),
                            background=ui_theme.CARD, foreground=ui_theme.ACCENT,
                            font=(ui_theme.FONT, 17, "bold"))
            icon.pack(side="left", anchor="n", padx=(0, 14))
            texts = tk.Frame(inner, background=ui_theme.CARD)
            texts.pack(side="left", fill="both", expand=True)
            heading = tk.Label(texts, text=title, background=ui_theme.CARD,
                               foreground=ui_theme.TEXT, font=(ui_theme.FONT, 11, "bold"),
                               anchor="w", justify="left", wraplength=340)
            heading.pack(anchor="w", fill="x")
            body = tk.Label(texts, text=description, background=ui_theme.CARD,
                            foreground=ui_theme.MUTED, font=(ui_theme.FONT, 9),
                            anchor="w", justify="left", wraplength=340)
            body.pack(anchor="w", fill="x", pady=(4, 0))
            widgets = (card, inner, icon, texts, heading, body)
            for widget in widgets:
                widget.bind("<Button-1>",
                            lambda _e, path=script, name=title: self._launch(path, name))
                widget.bind("<Enter>", lambda _e, ws=widgets: self._hover(ws, True))
                widget.bind("<Leave>", lambda _e, ws=widgets: self._hover(ws, False))

    @staticmethod
    def _hover(widgets: tuple, entering: bool) -> None:
        color = ui_theme.CARD_HOVER if entering else ui_theme.CARD
        for widget in widgets:
            try:
                widget.configure(background=color)
            except tk.TclError:
                pass
        try:
            widgets[0].configure(
                highlightbackground=ui_theme.ACCENT if entering else ui_theme.BORDER)
        except tk.TclError:
            pass

    def _toggle_theme(self) -> None:
        ui_theme.set_mode("light" if ui_theme.current_mode() == "dark" else "dark")
        ui_theme.apply_theme(self.root)
        self._build()

    def _change_language(self) -> None:
        label = self.language_var.get()
        code = next((key for key, text in i18n.LANGUAGES.items() if text == label), i18n.LANG_VI)
        if code != i18n.current_language():
            # Saved for every tool; tools already open keep their language until reopened.
            i18n.set_language(code)
            self._build()
            self.status_var.set("Chọn một tool để mở.")

    def _launch(self, script: Path, title: str) -> None:
        if FROZEN:
            if script.parent != ROOT:
                # Needs PySide6 + yt-dlp, which the .exe does not bundle.
                messagebox.showinfo(
                    "Chưa có trong bản .exe",
                    "Tool này chỉ chạy được từ mã nguồn (python main.py), cần: pip install PySide6 yt-dlp.",
                )
                return
            command, cwd = tool_command(script.stem), APP_DIR
        else:
            if not script.is_file():
                messagebox.showerror("Không tìm thấy tool", f"Thiếu file:\n{script}")
                return
            command, cwd = [sys.executable, str(script)], script.parent
        try:
            subprocess.Popen(command, cwd=str(cwd))
        except OSError as exc:
            messagebox.showerror("Không mở được tool", str(exc))
            return
        self.status_var.set(f"Đã mở: {title}")


def run_tool(module: str, args: list[str]) -> None:
    """Packaged .exe: `VideoAI.exe --tool gemini_video_meta [args]` runs that tool's script."""
    import runpy

    if module not in {script.stem for _title, _description, script in TOOLS if script.parent == ROOT}:
        raise SystemExit(f"Unknown tool: {module}")
    sys.argv = [module, *args]
    runpy.run_module(module, run_name="__main__", alter_sys=True)


def hide_child_consoles() -> None:
    """Packaged .exe has no console, so every ffmpeg/ffprobe call would flash a black window."""
    if not FROZEN or sys.platform != "win32":
        return
    original = subprocess.Popen.__init__

    def init(self: subprocess.Popen, *args: object, **kwargs: object) -> None:
        kwargs.setdefault("creationflags", subprocess.CREATE_NO_WINDOW)
        original(self, *args, **kwargs)  # type: ignore[arg-type]

    subprocess.Popen.__init__ = init  # type: ignore[method-assign]


def main() -> None:
    hide_child_consoles()
    if len(sys.argv) >= 3 and sys.argv[1] == TOOL_FLAG:
        run_tool(sys.argv[2], sys.argv[3:])
        return
    root = tk.Tk()
    LauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
