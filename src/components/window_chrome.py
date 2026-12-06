"""
Custom title bar for Windows.

Replaces the Windows title bar with one in the app's colours. It keeps what the
Windows bar gave us: a taskbar button, dragging, double-click to maximise,
minimise / maximise / close buttons, and resizing from the edges.
"""

import ctypes
from typing import Tuple

import customtkinter as ctk
import tkinter as tk

BAR_HEIGHT = 32
GRIP = 6  # width of the invisible resize edges, in pixels

GWL_EXSTYLE = -20
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_APPWINDOW = 0x00040000
SW_MINIMIZE = 6
SPI_GETWORKAREA = 0x0030

BAR_COLOUR = "#1A1A1A"
BUTTON_HOVER = "#3A3A3A"
CLOSE_HOVER = "#C42B1C"
GRIP_COLOUR = "#242424"


class _Rect(ctypes.Structure):
    _fields_ = [
        ("left", ctypes.c_long),
        ("top", ctypes.c_long),
        ("right", ctypes.c_long),
        ("bottom", ctypes.c_long),
    ]


def clamp_size(width: int, height: int, min_size: Tuple[int, int], max_size: Tuple[int, int]) -> Tuple[int, int]:
    """Keep a window size between its minimum and maximum."""
    min_w, min_h = min_size
    max_w, max_h = max_size
    return max(min_w, min(width, max_w)), max(min_h, min(height, max_h))


def maximised_size(work_area: Tuple[int, int, int, int], max_size: Tuple[int, int]) -> Tuple[int, int]:
    """Size for the maximise button: the work area (screen minus taskbar), capped by max_size."""
    left, top, right, bottom = work_area
    return clamp_size(right - left, bottom - top, (1, 1), max_size)


class WindowChrome:
    """Draws the title bar and resize edges for the main window (Windows only)."""

    def __init__(self, root, title: str):
        self.root = root
        # Reuse the size limits already set on the window (one place for the numbers).
        # customtkinter's getter is broken without arguments, so ask Tk directly.
        self.min_size = tuple(int(v) for v in tk.Tk.minsize(root))
        self.max_size = tuple(int(v) for v in tk.Tk.maxsize(root))
        self._restore_geometry = None  # geometry to return to after maximise
        self._drag_offset = None
        self._resize_start = None

        root.overrideredirect(True)
        self._build_bar(title)
        self._build_grips()
        # Give the window a taskbar button once Windows has created it
        root.after(100, self._apply_taskbar_style)

    # ----- building -------------------------------------------------------

    def _build_bar(self, title: str):
        self.bar = ctk.CTkFrame(self.root, height=BAR_HEIGHT, corner_radius=0, fg_color=BAR_COLOUR)
        self.bar.grid(row=0, column=0, sticky="ew")
        self.bar.grid_columnconfigure(0, weight=1)
        self.bar.grid_propagate(False)

        self.title_label = ctk.CTkLabel(
            self.bar,
            text=title,
            text_color="#FFFFFF",
            anchor="w",
            font=ctk.CTkFont(size=12),
        )
        self.title_label.grid(row=0, column=0, sticky="ew", padx=10)

        buttons = ctk.CTkFrame(self.bar, fg_color="transparent", corner_radius=0)
        buttons.grid(row=0, column=1, sticky="ns")
        self._button(buttons, "–", self.minimise, BUTTON_HOVER, 0)
        self.max_button = self._button(buttons, "□", self.toggle_maximise, BUTTON_HOVER, 1)
        self._button(buttons, "✕", self.root.destroy, CLOSE_HOVER, 2)

        for widget in (self.bar, self.title_label):
            widget.bind("<ButtonPress-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._drag)
            widget.bind("<Double-Button-1>", lambda _e: self.toggle_maximise())

    def _button(self, parent, text: str, command, hover: str, column: int) -> ctk.CTkButton:
        button = ctk.CTkButton(
            parent,
            text=text,
            command=command,
            width=46,
            height=BAR_HEIGHT,
            corner_radius=0,
            fg_color="transparent",
            hover_color=hover,
            text_color="#FFFFFF",
            font=ctk.CTkFont(size=12),
        )
        button.grid(row=0, column=column)
        return button

    def _build_grips(self):
        """Thin invisible strips on the left, right, bottom and bottom corners that resize the window."""
        grips = [
            # (edge letters, place options, cursor)
            # side edges start below the title bar so the buttons stay clickable
            ("r", dict(relx=1.0, rely=0.0, y=BAR_HEIGHT, anchor="ne", relheight=1.0, height=-BAR_HEIGHT, width=GRIP), "sb_h_double_arrow"),
            ("l", dict(relx=0.0, rely=0.0, y=BAR_HEIGHT, anchor="nw", relheight=1.0, height=-BAR_HEIGHT, width=GRIP), "sb_h_double_arrow"),
            ("b", dict(relx=0.0, rely=1.0, anchor="sw", relwidth=1.0, height=GRIP), "sb_v_double_arrow"),
            ("br", dict(relx=1.0, rely=1.0, anchor="se", width=GRIP * 2, height=GRIP * 2), "size_nw_se"),
            ("bl", dict(relx=0.0, rely=1.0, anchor="sw", width=GRIP * 2, height=GRIP * 2), "size_ne_sw"),
        ]
        self._grips = []
        for edge, placement, cursor in grips:
            grip = tk.Frame(self.root, bg=GRIP_COLOUR, cursor=cursor)
            grip.place(**placement)
            grip.lift()
            grip.bind("<ButtonPress-1>", lambda e, edge=edge: self._start_resize(e, edge))
            grip.bind("<B1-Motion>", self._resize)
            self._grips.append(grip)

    # ----- Windows-specific -----------------------------------------------

    def _hwnd(self) -> int:
        return ctypes.windll.user32.GetParent(self.root.winfo_id())

    def _apply_taskbar_style(self):
        """Ask Windows to show a taskbar button for this window."""
        user32 = ctypes.windll.user32
        hwnd = self._hwnd()
        style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        style = (style & ~WS_EX_TOOLWINDOW) | WS_EX_APPWINDOW
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)
        # Hide and show once so Windows reads the new style
        self.root.withdraw()
        self.root.deiconify()

    def _work_area(self) -> Tuple[int, int, int, int]:
        rect = _Rect()
        ctypes.windll.user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
        return rect.left, rect.top, rect.right, rect.bottom

    # ----- actions --------------------------------------------------------

    def minimise(self):
        ctypes.windll.user32.ShowWindow(self._hwnd(), SW_MINIMIZE)

    def toggle_maximise(self):
        if self._restore_geometry:
            self.root.geometry(self._restore_geometry)
            self._restore_geometry = None
            self.max_button.configure(text="□")
            return
        self._restore_geometry = self.root.geometry()
        work_area = self._work_area()
        width, height = maximised_size(work_area, self.max_size)
        self.root.geometry(f"{width}x{height}+{work_area[0]}+{work_area[1]}")
        self.max_button.configure(text="❐")

    def raise_grips(self):
        """Put the resize edges above the app's widgets. Call after the window's widgets exist."""
        for grip in self._grips:
            grip.lift()

    def _start_drag(self, event):
        if self._restore_geometry:
            return  # a maximised window is not dragged
        self._drag_offset = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def _drag(self, event):
        if self._drag_offset is None or self._restore_geometry:
            return
        offset_x, offset_y = self._drag_offset
        self.root.geometry(f"+{event.x_root - offset_x}+{event.y_root - offset_y}")

    def _start_resize(self, event, edge: str):
        self._restore_geometry = None
        self.max_button.configure(text="□")
        self._resize_start = (
            self.root.winfo_x(),
            self.root.winfo_y(),
            self.root.winfo_width(),
            self.root.winfo_height(),
            event.x_root,
            event.y_root,
            edge,
        )

    def _resize(self, event):
        if self._resize_start is None:
            return
        x, y, width, height, start_x, start_y, edge = self._resize_start
        dx = event.x_root - start_x
        dy = event.y_root - start_y
        new_width = width
        new_height = height
        if "r" in edge:
            new_width = width + dx
        if "l" in edge:
            new_width = width - dx
        if "b" in edge:
            new_height = height + dy
        new_width, new_height = clamp_size(new_width, new_height, self.min_size, self.max_size)
        new_x = x + width - new_width if "l" in edge else x
        self.root.geometry(f"{new_width}x{new_height}+{new_x}+{y}")
