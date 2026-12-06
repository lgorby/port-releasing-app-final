"""
Dialog Components - Confirmation and warning dialogs.
"""

import customtkinter as ctk
from .themed_menu import make_menu
from typing import Callable, Optional


class ResizableDivider(ctk.CTkFrame):
    """A draggable divider for resizing panels."""

    def __init__(
        self,
        parent,
        on_resize: Optional[Callable[[int], None]] = None,
        min_panel_width: int = 200,
        max_panel_width: int = 600,
        initial_width: int = 300,
        **kwargs
    ):
        """
        Initialize the resizable divider.

        Args:
            parent: Parent widget
            on_resize: Callback when resize happens, passes new panel width
            min_panel_width: Minimum width of the panel being resized
            max_panel_width: Maximum width of the panel being resized
            initial_width: Initial width of the panel
        """
        super().__init__(parent, width=8, cursor="sb_h_double_arrow", **kwargs)

        self.on_resize = on_resize
        self.min_panel_width = min_panel_width
        self.max_panel_width = max_panel_width
        self.panel_width = initial_width
        self.dragging = False
        self.start_x = 0
        self.start_width = initial_width

        self._setup_ui()
        self._bind_events()

    def _setup_ui(self):
        """Set up the divider UI with a visible drag handle."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create a visible drag handle in the center - more visible size
        self.handle_frame = ctk.CTkFrame(
            self,
            width=6,
            height=60,
            corner_radius=3,
            fg_color=("#BBBBBB", "#555555"),  # Light/dark mode colors - more visible
        )
        self.handle_frame.place(relx=0.5, rely=0.5, anchor="center")

        # Add grip dots/lines for visual indication - 5 dots for better visibility
        for i in range(5):
            dot = ctk.CTkFrame(
                self.handle_frame,
                width=4,
                height=4,
                corner_radius=2,
                fg_color=("#777777", "#888888"),
            )
            dot.place(relx=0.5, rely=0.15 + i * 0.175, anchor="center")

    def _bind_events(self):
        """Bind mouse events for dragging."""
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

        # Also bind to handle frame
        self.handle_frame.bind("<ButtonPress-1>", self._on_press)
        self.handle_frame.bind("<B1-Motion>", self._on_drag)
        self.handle_frame.bind("<ButtonRelease-1>", self._on_release)

    def _on_enter(self, event=None):
        """Highlight handle on hover."""
        self.handle_frame.configure(fg_color=("#2196F3", "#64B5F6"))  # Blue highlight on hover

    def _on_leave(self, event=None):
        """Reset handle on leave."""
        if not self.dragging:
            self.handle_frame.configure(fg_color=("#BBBBBB", "#555555"))

    def _on_press(self, event):
        """Handle mouse press to start dragging."""
        self.dragging = True
        self.start_x = event.x_root
        self.start_width = self.panel_width
        self.handle_frame.configure(fg_color=("#1976D2", "#42A5F5"))  # Darker blue when pressed

    def _on_drag(self, event):
        """Handle mouse drag to resize."""
        if not self.dragging:
            return

        # Calculate delta (negative because we're dragging left to increase panel width)
        delta = self.start_x - event.x_root

        # Calculate new width
        new_width = self.start_width + delta

        # Apply constraints
        new_width = max(self.min_panel_width, min(self.max_panel_width, new_width))

        if new_width != self.panel_width:
            self.panel_width = new_width
            if self.on_resize:
                self.on_resize(new_width)

    def _on_release(self, event):
        """Handle mouse release to stop dragging."""
        self.dragging = False
        self.handle_frame.configure(fg_color=("#BBBBBB", "#555555"))

    def get_panel_width(self) -> int:
        """Get the current panel width."""
        return self.panel_width

    def set_panel_width(self, width: int):
        """Set the panel width."""
        width = max(self.min_panel_width, min(self.max_panel_width, width))
        self.panel_width = width
        if self.on_resize:
            self.on_resize(width)


def _center_dialog(dialog, parent):
    """Center a dialog on the parent window."""
    dialog.update_idletasks()
    parent_x = parent.winfo_rootx()
    parent_y = parent.winfo_rooty()
    parent_width = parent.winfo_width()
    parent_height = parent.winfo_height()
    dialog_width = dialog.winfo_width()
    dialog_height = dialog.winfo_height()
    x = parent_x + (parent_width - dialog_width) // 2
    y = parent_y + (parent_height - dialog_height) // 2
    dialog.geometry(f"+{x}+{y}")


class Tooltip:
    """Simple tooltip widget for CustomTkinter."""

    def __init__(self, widget, text: str = "", delay: int = 500):
        """
        Initialize the tooltip.

        Args:
            widget: The widget to attach the tooltip to
            text: The tooltip text to display
            delay: Delay in milliseconds before showing tooltip
        """
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tooltip_window = None
        self.after_id = None

        # Bind events
        self.widget.bind("<Enter>", self._schedule_show)
        self.widget.bind("<Leave>", self._hide)
        self.widget.bind("<Button-1>", self._hide)

    def _schedule_show(self, event=None):
        """Schedule tooltip to show after delay."""
        self._hide()
        self.after_id = self.widget.after(self.delay, self._show)

    def _show(self, event=None):
        """Show the tooltip."""
        if not self.text:
            return

        # Get widget position
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        # Create tooltip window
        self.tooltip_window = ctk.CTkToplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)  # Remove window decorations
        self.tooltip_window.wm_geometry(f"+{x}+{y}")

        # Make sure tooltip is on top
        self.tooltip_window.wm_attributes("-topmost", True)

        # Tooltip label
        label = ctk.CTkLabel(
            self.tooltip_window,
            text=self.text,
            fg_color=("#F5F5F5", "#333333"),  # Light/dark mode colors
            corner_radius=4,
            padx=8,
            pady=4,
            font=ctk.CTkFont(size=12),
        )
        label.pack()

    def _hide(self, event=None):
        """Hide the tooltip."""
        if self.after_id:
            self.widget.after_cancel(self.after_id)
            self.after_id = None

        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None

    def update_text(self, text: str):
        """Update the tooltip text."""
        self.text = text


class ConfirmationDialog(ctk.CTkToplevel):
    """Dialog for confirming port release actions."""

    def __init__(
        self,
        parent,
        title: str = "Confirm Action",
        message: str = "Are you sure?",
        process_name: str = "",
        on_confirm: Optional[Callable[[], None]] = None,
        on_cancel: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the confirmation dialog."""
        super().__init__(parent, **kwargs)

        self.on_confirm = on_confirm
        self.on_cancel = on_cancel

        self.title(title)
        self.geometry("400x200")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui(message, process_name)
        _center_dialog(self, parent)

    def _setup_ui(self, message: str, process_name: str):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Message frame
        msg_frame = ctk.CTkFrame(self)
        msg_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        msg_frame.grid_columnconfigure(0, weight=1)

        # Message
        msg_label = ctk.CTkLabel(
            msg_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            wraplength=350,
        )
        msg_label.grid(row=0, column=0, pady=10)

        if process_name:
            process_label = ctk.CTkLabel(
                msg_frame,
                text=f"This will terminate: {process_name}",
                font=ctk.CTkFont(size=12, weight="bold"),
            )
            process_label.grid(row=1, column=0, pady=5)

        # Buttons frame
        btn_frame = ctk.CTkFrame(msg_frame, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=15)

        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self._on_cancel,
            width=100,
        )
        cancel_btn.grid(row=0, column=0, padx=10)

        confirm_btn = ctk.CTkButton(
            btn_frame,
            text="Confirm",
            command=self._on_confirm,
            width=100,
            fg_color="#F44336",
            hover_color="#D32F2F",
        )
        confirm_btn.grid(row=0, column=1, padx=10)

    def _on_confirm(self):
        """Handle confirm button click."""
        self.destroy()
        if self.on_confirm:
            self.on_confirm()

    def _on_cancel(self):
        """Handle cancel button click."""
        self.destroy()
        if self.on_cancel:
            self.on_cancel()


class WarningDialog(ctk.CTkToplevel):
    """Dialog for displaying warnings about risky actions."""

    def __init__(
        self,
        parent,
        title: str = "Warning",
        message: str = "This action may be dangerous.",
        warning_details: str = "",
        on_proceed: Optional[Callable[[], None]] = None,
        on_cancel: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the warning dialog."""
        super().__init__(parent, **kwargs)

        self.on_proceed = on_proceed
        self.on_cancel = on_cancel

        self.title(title)
        self.geometry("450x250")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui(message, warning_details)
        _center_dialog(self, parent)

    def _setup_ui(self, message: str, warning_details: str):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Message frame
        msg_frame = ctk.CTkFrame(self)
        msg_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        msg_frame.grid_columnconfigure(0, weight=1)

        # Warning icon/indicator
        warning_label = ctk.CTkLabel(
            msg_frame,
            text="WARNING",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#FF9800",
        )
        warning_label.grid(row=0, column=0, pady=10)

        # Message
        msg_label = ctk.CTkLabel(
            msg_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            wraplength=400,
        )
        msg_label.grid(row=1, column=0, pady=5)

        if warning_details:
            details_label = ctk.CTkLabel(
                msg_frame,
                text=warning_details,
                font=ctk.CTkFont(size=12),
                text_color="#FF9800",
                wraplength=400,
            )
            details_label.grid(row=2, column=0, pady=5)

        # Buttons frame
        btn_frame = ctk.CTkFrame(msg_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, pady=15)

        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self._on_cancel,
            width=100,
        )
        cancel_btn.grid(row=0, column=0, padx=10)

        proceed_btn = ctk.CTkButton(
            btn_frame,
            text="Proceed Anyway",
            command=self._on_proceed,
            width=120,
            fg_color="#FF9800",
            hover_color="#F57C00",
        )
        proceed_btn.grid(row=0, column=1, padx=10)

    def _on_proceed(self):
        """Handle proceed button click."""
        self.destroy()
        if self.on_proceed:
            self.on_proceed()

    def _on_cancel(self):
        """Handle cancel button click."""
        self.destroy()
        if self.on_cancel:
            self.on_cancel()


class ErrorDialog(ctk.CTkToplevel):
    """Dialog for displaying error messages with retry option."""

    def __init__(
        self,
        parent,
        title: str = "Error",
        message: str = "An error occurred.",
        error_details: str = "",
        on_retry: Optional[Callable[[], None]] = None,
        on_close: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the error dialog."""
        super().__init__(parent, **kwargs)

        self.on_retry = on_retry
        self.on_close = on_close

        self.title(title)
        self.geometry("450x220")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui(message, error_details)
        _center_dialog(self, parent)

    def _setup_ui(self, message: str, error_details: str):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Message frame
        msg_frame = ctk.CTkFrame(self)
        msg_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        msg_frame.grid_columnconfigure(0, weight=1)

        # Error icon/indicator
        error_label = ctk.CTkLabel(
            msg_frame,
            text="ERROR",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#F44336",
        )
        error_label.grid(row=0, column=0, pady=10)

        # Message
        msg_label = ctk.CTkLabel(
            msg_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            wraplength=400,
        )
        msg_label.grid(row=1, column=0, pady=5)

        if error_details:
            details_label = ctk.CTkLabel(
                msg_frame,
                text=error_details,
                font=ctk.CTkFont(size=11),
                text_color="#888888",
                wraplength=400,
            )
            details_label.grid(row=2, column=0, pady=5)

        # Buttons frame
        btn_frame = ctk.CTkFrame(msg_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, pady=15)

        close_btn = ctk.CTkButton(
            btn_frame,
            text="Close",
            command=self._on_close,
            width=100,
        )
        close_btn.grid(row=0, column=0, padx=10)

        if self.on_retry:
            retry_btn = ctk.CTkButton(
                btn_frame,
                text="Retry",
                command=self._on_retry,
                width=100,
                fg_color="#2196F3",
                hover_color="#1976D2",
            )
            retry_btn.grid(row=0, column=1, padx=10)

    def _on_retry(self):
        """Handle retry button click."""
        self.destroy()
        if self.on_retry:
            self.on_retry()

    def _on_close(self):
        """Handle close button click."""
        self.destroy()
        if self.on_close:
            self.on_close()


class SuccessDialog(ctk.CTkToplevel):
    """Dialog for displaying success messages."""

    def __init__(
        self,
        parent,
        title: str = "Success",
        message: str = "Operation completed successfully.",
        details: str = "",
        on_close: Optional[Callable[[], None]] = None,
        auto_close_ms: Optional[int] = None,
        **kwargs
    ):
        """Initialize the success dialog.

        Args:
            parent: Parent widget
            title: Dialog title
            message: Main success message
            details: Additional details to display
            on_close: Callback when dialog closes
            auto_close_ms: Auto-close after this many milliseconds (optional)
        """
        super().__init__(parent, **kwargs)

        self.on_close = on_close
        self.auto_close_ms = auto_close_ms

        self.title(title)
        self.geometry("550x280")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui(message, details)
        _center_dialog(self, parent)

        # Schedule auto-close if specified
        if self.auto_close_ms:
            self.after(self.auto_close_ms, self._on_close)

    def _setup_ui(self, message: str, details: str):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Message frame
        msg_frame = ctk.CTkFrame(self)
        msg_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        msg_frame.grid_columnconfigure(0, weight=1)

        # Success icon/indicator
        success_label = ctk.CTkLabel(
            msg_frame,
            text="✓ SUCCESS",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#4CAF50",
        )
        success_label.grid(row=0, column=0, pady=10)

        # Message
        msg_label = ctk.CTkLabel(
            msg_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            wraplength=450,
        )
        msg_label.grid(row=1, column=0, pady=5)

        if details:
            details_label = ctk.CTkLabel(
                msg_frame,
                text=details,
                font=ctk.CTkFont(size=11),
                text_color="#888888",
                wraplength=450,
            )
            details_label.grid(row=2, column=0, pady=5)

        # Buttons frame
        btn_frame = ctk.CTkFrame(msg_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, pady=10)

        ok_btn = ctk.CTkButton(
            btn_frame,
            text="OK",
            command=self._on_close,
            width=100,
            fg_color="#4CAF50",
            hover_color="#388E3C",
        )
        ok_btn.grid(row=0, column=0, padx=10)

    def _on_close(self):
        """Handle close/OK button click."""
        self.destroy()
        if self.on_close:
            self.on_close()


class ProgressDialog(ctk.CTkToplevel):
    """
    Progress dialog shown during long-running operations.

    Shows a spinner animation and message to indicate the operation
    is in progress.
    """

    def __init__(
        self,
        parent,
        title: str = "Please Wait",
        message: str = "Operation in progress...",
        **kwargs
    ):
        """
        Initialize the progress dialog.

        Args:
            parent: Parent widget
            title: Dialog title
            message: Message to display during operation
        """
        super().__init__(parent, **kwargs)

        self.title(title)
        self.geometry("350x150")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        # Make it modal
        self.protocol("WM_DELETE_WINDOW", lambda: None)  # Disable close button

        self._animation_running = True
        self._animation_dots = 0
        self._base_message = message

        self._setup_ui(message)
        _center_dialog(self, parent)
        self._start_animation()

    def _setup_ui(self, message: str):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        main_frame.grid_columnconfigure(0, weight=1)

        # Progress indicator (animated dots)
        self.indicator_label = ctk.CTkLabel(
            main_frame,
            text="●",
            font=ctk.CTkFont(size=24),
            text_color="#2196F3",
        )
        self.indicator_label.grid(row=0, column=0, pady=(15, 10))

        # Message
        self.message_label = ctk.CTkLabel(
            main_frame,
            text=message,
            font=ctk.CTkFont(size=14),
            wraplength=300,
        )
        self.message_label.grid(row=1, column=0, pady=10)

        # Status label for additional info
        self.status_label = ctk.CTkLabel(
            main_frame,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#888888",
        )
        self.status_label.grid(row=2, column=0, pady=5)

    def _start_animation(self):
        """Start the animated dots indicator."""
        self._animate()

    def _animate(self):
        """Animate the progress indicator."""
        if not self._animation_running:
            return

        # Cycle through different states
        self._animation_dots = (self._animation_dots + 1) % 4

        # Update indicator with spinning dots
        dots = ["●", "● ●", "● ● ●", "● ● ● ●"]
        colors = ["#2196F3", "#64B5F6", "#90CAF9", "#BBDEFB"]

        self.indicator_label.configure(
            text=dots[self._animation_dots],
            text_color=colors[self._animation_dots]
        )

        # Update message with animated dots
        message_dots = "." * ((self._animation_dots % 3) + 1)
        self.message_label.configure(text=f"{self._base_message}{message_dots}")

        # Schedule next animation frame
        self.after(300, self._animate)

    def set_status(self, status: str):
        """Update the status message."""
        self.status_label.configure(text=status)

    def close(self):
        """Close the progress dialog."""
        self._animation_running = False
        self.grab_release()
        self.destroy()


class ForceKillWarningDialog(ctk.CTkToplevel):
    """
    Prominent warning dialog for force kill operations.

    This dialog shows a highly visible warning explaining the risks
    of force killing a process, including potential data loss and
    system instability.
    """

    def __init__(
        self,
        parent,
        port_num: int = 0,
        process_name: str = "",
        pid: int = 0,
        risk_level: str = "safe",
        on_force_kill: Optional[Callable[[], None]] = None,
        on_cancel: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """
        Initialize the force kill warning dialog.

        Args:
            parent: Parent widget
            port_num: Port number being released
            process_name: Name of the process
            pid: Process ID
            risk_level: Risk level of the port (safe, caution, critical)
            on_force_kill: Callback when user confirms force kill
            on_cancel: Callback when user cancels
        """
        super().__init__(parent, **kwargs)

        self.on_force_kill = on_force_kill
        self.on_cancel = on_cancel
        self.port_num = port_num
        self.process_name = process_name
        self.pid = pid
        self.risk_level = risk_level

        self.title("⚠ Force Kill Warning")
        self.geometry("500x520")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI with prominent warning."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main frame with red/orange border for danger indication
        main_frame = ctk.CTkFrame(self, fg_color=("#FFEBEE", "#3D1F1F"))
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_columnconfigure(0, weight=1)

        # Warning header with danger icon
        header_frame = ctk.CTkFrame(main_frame, fg_color=("#F44336", "#D32F2F"))
        header_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        header_frame.grid_columnconfigure(0, weight=1)

        warning_header = ctk.CTkLabel(
            header_frame,
            text="⚠ DANGER: FORCE KILL",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#FFFFFF",
        )
        warning_header.grid(row=0, column=0, pady=10)

        # Process information
        info_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        info_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=10)
        info_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            info_frame,
            text="Port:",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=5, pady=2)
        ctk.CTkLabel(
            info_frame,
            text=str(self.port_num),
            font=ctk.CTkFont(size=12),
        ).grid(row=0, column=1, sticky="w", padx=5, pady=2)

        ctk.CTkLabel(
            info_frame,
            text="Process:",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(row=1, column=0, sticky="w", padx=5, pady=2)
        ctk.CTkLabel(
            info_frame,
            text=f"{self.process_name} (PID: {self.pid})",
            font=ctk.CTkFont(size=12),
        ).grid(row=1, column=1, sticky="w", padx=5, pady=2)

        # Risk level indicator
        risk_colors = {
            "safe": "#4CAF50",
            "caution": "#FF9800",
            "critical": "#F44336",
        }
        ctk.CTkLabel(
            info_frame,
            text="Risk Level:",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(row=2, column=0, sticky="w", padx=5, pady=2)
        ctk.CTkLabel(
            info_frame,
            text=self.risk_level.upper(),
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=risk_colors.get(self.risk_level, "#F44336"),
        ).grid(row=2, column=1, sticky="w", padx=5, pady=2)

        # Warning messages
        warnings_frame = ctk.CTkFrame(main_frame, fg_color=("#FFF3E0", "#3D2A1F"))
        warnings_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=10)
        warnings_frame.grid_columnconfigure(0, weight=1)

        warning_title = ctk.CTkLabel(
            warnings_frame,
            text="⚠ RISKS OF FORCE KILL:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FF9800",
        )
        warning_title.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))

        risks = [
            "• Unsaved data in the application may be LOST",
            "• System stability may be affected",
            "• Other applications depending on this process may crash",
            "• Database connections may not close properly",
        ]

        # Add extra warning for critical ports
        if self.risk_level == "critical":
            risks.append("• CRITICAL: This is a system process - killing it may cause system instability!")

        for i, risk in enumerate(risks):
            text_color = "#F44336" if "CRITICAL" in risk else "#FF9800"
            ctk.CTkLabel(
                warnings_frame,
                text=risk,
                font=ctk.CTkFont(size=11),
                text_color=text_color,
                anchor="w",
            ).grid(row=i+1, column=0, sticky="w", padx=15, pady=1)

        # Bottom padding for warnings frame
        ctk.CTkLabel(warnings_frame, text="").grid(row=len(risks)+1, column=0, pady=5)

        # Buttons frame
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.grid(row=3, column=0, pady=15)

        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel (Safe)",
            command=self._on_cancel,
            width=140,
            height=40,
            fg_color=("#4CAF50", "#388E3C"),
            hover_color=("#388E3C", "#2E7D32"),
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        cancel_btn.grid(row=0, column=0, padx=15)

        force_btn = ctk.CTkButton(
            btn_frame,
            text="FORCE KILL",
            command=self._on_force_kill,
            width=140,
            height=40,
            fg_color=("#F44336", "#D32F2F"),
            hover_color=("#D32F2F", "#B71C1C"),
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        force_btn.grid(row=0, column=1, padx=15)

    def _on_force_kill(self):
        """Handle force kill button click."""
        self.destroy()
        if self.on_force_kill:
            self.on_force_kill()

    def _on_cancel(self):
        """Handle cancel button click."""
        self.destroy()
        if self.on_cancel:
            self.on_cancel()


class VulnerabilityDetailsDialog(ctk.CTkToplevel):
    """Dialog for displaying detailed vulnerability information."""

    def __init__(
        self,
        parent,
        port_num: int,
        process_name: str,
        vulnerability_info: dict,
        on_close: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the vulnerability details dialog.

        Args:
            parent: Parent widget
            port_num: Port number
            process_name: Process name
            vulnerability_info: Dictionary with vulnerability summary from VulnerabilityDatabase
            on_close: Callback when dialog is closed
        """
        super().__init__(parent, **kwargs)

        self.port_num = port_num
        self.process_name = process_name
        self.vulnerability_info = vulnerability_info
        self.on_close = on_close

        self.title("Vulnerability Details")
        self.geometry("600x500")
        self.resizable(True, True)
        self.minsize(500, 400)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Get severity info
        highest_severity = self.vulnerability_info.get("highest_severity", "unknown")
        severity_colors = {
            "critical": ("#B71C1C", "#E53935"),  # Deep red
            "high": ("#F44336", "#EF5350"),       # Red
            "medium": ("#FF9800", "#FFA726"),     # Orange
            "low": ("#FFC107", "#FFCA28"),        # Amber
        }
        bg_color, text_color = severity_colors.get(highest_severity, ("#9E9E9E", "#BDBDBD"))

        # Header frame with severity indicator
        header_frame = ctk.CTkFrame(self, fg_color=bg_color, corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        # Severity header
        severity_text = f"VULNERABILITY ALERT - {highest_severity.upper()}"
        header_label = ctk.CTkLabel(
            header_frame,
            text=severity_text,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white",
        )
        header_label.grid(row=0, column=0, pady=15)

        # Port/Process info
        info_label = ctk.CTkLabel(
            header_frame,
            text=f"Port {self.port_num} - {self.process_name}",
            font=ctk.CTkFont(size=14),
            text_color="white",
        )
        info_label.grid(row=1, column=0, pady=(0, 15))

        # Main content frame
        content_frame = ctk.CTkFrame(self)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=15)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        # Scrollable frame for vulnerabilities
        scroll_frame = ctk.CTkScrollableFrame(content_frame)
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        scroll_frame.grid_columnconfigure(0, weight=1)

        # Summary section
        count = self.vulnerability_info.get("count", 0)
        highest_cvss = self.vulnerability_info.get("highest_cvss", 0)

        summary_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        summary_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        summary_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            summary_frame,
            text=f"Vulnerabilities Found: {count}",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=10)

        ctk.CTkLabel(
            summary_frame,
            text=f"Highest CVSS Score: {highest_cvss:.1f}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=text_color,
            anchor="e",
        ).grid(row=0, column=1, sticky="e", padx=10)

        # Display each vulnerability
        vulnerabilities = self.vulnerability_info.get("all_vulnerabilities", [])
        for i, vuln in enumerate(vulnerabilities):
            self._create_vulnerability_card(scroll_frame, vuln, i + 1)

        # Buttons frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=15)

        # More Info button (opens URL in browser)
        most_severe = self.vulnerability_info.get("most_severe", {})
        url = most_severe.get("url", "")
        if url:
            more_info_btn = ctk.CTkButton(
                btn_frame,
                text="View on NVD",
                command=lambda: self._open_url(url),
                width=120,
                fg_color="#2196F3",
                hover_color="#1976D2",
            )
            more_info_btn.grid(row=0, column=0, padx=10)

        close_btn = ctk.CTkButton(
            btn_frame,
            text="Close",
            command=self._on_close,
            width=100,
        )
        close_btn.grid(row=0, column=1, padx=10)

    def _create_vulnerability_card(self, parent, vuln: dict, index: int):
        """Create a card displaying a single vulnerability.

        Args:
            parent: Parent widget
            vuln: Vulnerability dictionary
            index: Vulnerability index for grid placement
        """
        severity = vuln.get("severity", "unknown")
        severity_colors = {
            "critical": "#B71C1C",
            "high": "#F44336",
            "medium": "#FF9800",
            "low": "#FFC107",
        }
        border_color = severity_colors.get(severity, "#9E9E9E")

        # Card frame
        card = ctk.CTkFrame(parent, border_width=2, border_color=border_color)
        card.grid(row=index, column=0, sticky="ew", pady=8, padx=5)
        card.grid_columnconfigure(0, weight=1)

        # CVE ID and severity
        header_row = ctk.CTkFrame(card, fg_color="transparent")
        header_row.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        header_row.grid_columnconfigure(0, weight=1)

        cve_id = vuln.get("cve_id", "Unknown CVE")
        ctk.CTkLabel(
            header_row,
            text=cve_id,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        # Severity badge
        cvss_score = vuln.get("cvss_score", 0)
        severity_badge = ctk.CTkLabel(
            header_row,
            text=f"{severity.upper()} ({cvss_score:.1f})",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=border_color,
            anchor="e",
        )
        severity_badge.grid(row=0, column=1, sticky="e")

        # Description
        description = vuln.get("description", "No description available")
        ctk.CTkLabel(
            card,
            text=description,
            font=ctk.CTkFont(size=12),
            wraplength=500,
            anchor="w",
            justify="left",
        ).grid(row=1, column=0, sticky="ew", padx=10, pady=5)

        # Affected versions
        versions = vuln.get("affected_versions", [])
        if versions:
            versions_text = "Affected versions: " + ", ".join(versions[:5])
            if len(versions) > 5:
                versions_text += f" (+{len(versions) - 5} more)"
            ctk.CTkLabel(
                card,
                text=versions_text,
                font=ctk.CTkFont(size=11),
                text_color="#9E9E9E",
                anchor="w",
            ).grid(row=2, column=0, sticky="w", padx=10, pady=(0, 5))

        # Remediation
        remediation = vuln.get("remediation", "")
        if remediation:
            rem_frame = ctk.CTkFrame(card, fg_color="#E3F2FD", corner_radius=5)
            rem_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(5, 10))

            ctk.CTkLabel(
                rem_frame,
                text="Remediation:",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#1565C0",
                anchor="w",
            ).grid(row=0, column=0, sticky="w", padx=8, pady=(5, 0))

            ctk.CTkLabel(
                rem_frame,
                text=remediation,
                font=ctk.CTkFont(size=11),
                text_color="#1565C0",
                wraplength=480,
                anchor="w",
                justify="left",
            ).grid(row=1, column=0, sticky="w", padx=8, pady=(0, 5))

        # Published date and link
        footer_row = ctk.CTkFrame(card, fg_color="transparent")
        footer_row.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 10))
        footer_row.grid_columnconfigure(0, weight=1)

        published = vuln.get("published_date", "")
        if published:
            ctk.CTkLabel(
                footer_row,
                text=f"Published: {published}",
                font=ctk.CTkFont(size=10),
                text_color="#9E9E9E",
                anchor="w",
            ).grid(row=0, column=0, sticky="w")

        # Link button
        url = vuln.get("url", "")
        if url:
            link_btn = ctk.CTkButton(
                footer_row,
                text="More Info",
                command=lambda u=url: self._open_url(u),
                width=80,
                height=24,
                font=ctk.CTkFont(size=10),
                fg_color="transparent",
                border_width=1,
                text_color=("#1976D2", "#64B5F6"),
                border_color=("#1976D2", "#64B5F6"),
                hover_color=("#E3F2FD", "#1E3A5F"),
            )
            link_btn.grid(row=0, column=1, sticky="e")

    def _open_url(self, url: str):
        """Open URL in the default web browser.

        Args:
            url: URL to open
        """
        import webbrowser
        webbrowser.open(url)

    def _on_close(self):
        """Handle close button click."""
        self.destroy()
        if self.on_close:
            self.on_close()


class ConnectionDetailsDialog(ctk.CTkToplevel):
    """Dialog for displaying detailed network connection information for a port."""

    def __init__(
        self,
        parent,
        port_num: int,
        protocol: str,
        process_name: str,
        connections: list,
        on_close: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the connection details dialog.

        Args:
            parent: Parent widget
            port_num: Port number
            protocol: Protocol (TCP/UDP)
            process_name: Process name
            connections: List of connection detail dictionaries
            on_close: Callback when dialog is closed
        """
        super().__init__(parent, **kwargs)

        self.port_num = port_num
        self.protocol = protocol
        self.process_name = process_name
        self.connections = connections
        self.on_close = on_close

        # DNS lookup cache
        self._dns_cache = {}

        self.title(f"Connection Details - Port {port_num}")
        # Size dialog to fit content - ~40px per row + header/buttons overhead
        dialog_height = min(max(250 + len(connections) * 40, 350), 700)
        self.geometry(f"750x{dialog_height}")
        self.resizable(True, True)
        self.minsize(500, 300)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header frame
        header_frame = ctk.CTkFrame(self, fg_color=("#2196F3", "#1976D2"), corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        # Port info header
        header_text = f"Port {self.port_num} ({self.protocol}) - {self.process_name}"
        header_label = ctk.CTkLabel(
            header_frame,
            text=header_text,
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white",
        )
        header_label.grid(row=0, column=0, pady=15)

        # Connection count
        count_text = f"{len(self.connections)} connection(s)"
        established = sum(1 for c in self.connections if c.get("status") == "ESTABLISHED")
        listening = sum(1 for c in self.connections if c.get("status") == "LISTEN")
        if established > 0 or listening > 0:
            count_text += f" ({established} established, {listening} listening)"

        count_label = ctk.CTkLabel(
            header_frame,
            text=count_text,
            font=ctk.CTkFont(size=12),
            text_color="white",
        )
        count_label.grid(row=1, column=0, pady=(0, 15))

        # Main content frame
        content_frame = ctk.CTkFrame(self)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        # Check if this is a multi-process (conflict) port
        unique_pids = set(c.get("pid", 0) for c in self.connections if c.get("pid"))
        self._show_process_col = len(unique_pids) > 1

        # Column layout (same DRY pattern as PortListView)
        if self._show_process_col:
            self._col_headers = ["Status", "PID", "Process", "Local Address", "Remote Address", "Actions"]
            self._col_weights = [1, 1, 2, 2, 2, 1]
            self._col_minwidths = [70, 60, 100, 130, 130, 60]
        else:
            self._col_headers = ["Status", "Local Address", "Remote Address", "Hostname", "Actions"]
            self._col_weights = [1, 2, 2, 2, 1]
            self._col_minwidths = [70, 140, 140, 140, 80]

        # Scrollable frame for connections (same pattern as PortListView)
        scroll_frame = ctk.CTkScrollableFrame(content_frame)
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        scroll_frame.grid_columnconfigure(0, weight=1)

        # Table header
        self._create_table_header(scroll_frame)

        # Connection rows
        self._hostname_labels = {}
        for i, conn in enumerate(self.connections):
            self._create_connection_row(scroll_frame, conn, i + 1)

        # Buttons frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=15)

        close_btn = ctk.CTkButton(
            btn_frame,
            text="Close",
            command=self._on_close_dialog,
            width=100,
        )
        close_btn.grid(row=0, column=0, padx=10)

    def _create_table_header(self, parent):
        """Create the table header row (same pattern as PortListView)."""
        header_frame = ctk.CTkFrame(parent, fg_color=("#E0E0E0", "#424242"))
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 4))

        for i, (header, weight, minw) in enumerate(
            zip(self._col_headers, self._col_weights, self._col_minwidths)
        ):
            header_frame.grid_columnconfigure(i, weight=weight, minsize=minw)
            ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
            ).grid(row=0, column=i, padx=8, pady=6, sticky="ew")

    def _create_connection_row(self, parent, conn: dict, row_num: int):
        """Create a row for a single connection (same pattern as PortListView._create_row)."""
        row_frame = ctk.CTkFrame(parent)
        row_frame.grid(row=row_num, column=0, sticky="ew", pady=2)

        # Apply same column config as header for alignment
        for i, (weight, minw) in enumerate(zip(self._col_weights, self._col_minwidths)):
            row_frame.grid_columnconfigure(i, weight=weight, minsize=minw)

        col = 0

        # Status with color indicator
        status = conn.get("status", "UNKNOWN")
        status_colors = {
            "LISTEN": "#4CAF50",
            "ESTABLISHED": "#2196F3",
            "TIME_WAIT": "#FF9800",
            "CLOSE_WAIT": "#FF9800",
            "FIN_WAIT1": "#FF9800",
            "FIN_WAIT2": "#FF9800",
            "CLOSING": "#F44336",
            "LAST_ACK": "#F44336",
        }
        status_color = status_colors.get(status, "#9E9E9E")

        ctk.CTkLabel(
            row_frame,
            text=status,
            font=ctk.CTkFont(size=11),
            text_color=status_color,
            anchor="w",
        ).grid(row=0, column=col, padx=8, pady=5, sticky="ew")
        col += 1

        # PID and Process columns (only for conflict ports)
        if self._show_process_col:
            pid = conn.get("pid", 0)
            process = conn.get("process", "Unknown")

            ctk.CTkLabel(
                row_frame,
                text=str(pid) if pid else "-",
                font=ctk.CTkFont(size=11),
                anchor="w",
            ).grid(row=0, column=col, padx=8, pady=5, sticky="ew")
            col += 1

            ctk.CTkLabel(
                row_frame,
                text=process,
                font=ctk.CTkFont(size=11),
                anchor="w",
            ).grid(row=0, column=col, padx=8, pady=5, sticky="ew")
            col += 1

        # Local address
        ctk.CTkLabel(
            row_frame,
            text=conn.get("local_address", ""),
            font=ctk.CTkFont(size=11),
            anchor="w",
        ).grid(row=0, column=col, padx=8, pady=5, sticky="ew")
        col += 1

        # Remote address
        remote_addr = conn.get("remote_address", "-")
        remote_ip = conn.get("remote_ip", "")

        ctk.CTkLabel(
            row_frame,
            text=remote_addr if remote_addr else "-",
            font=ctk.CTkFont(size=11),
            anchor="w",
        ).grid(row=0, column=col, padx=8, pady=5, sticky="ew")
        col += 1

        # Hostname column (only for non-conflict layout)
        if not self._show_process_col:
            hostname_label = ctk.CTkLabel(
                row_frame,
                text="-",
                font=ctk.CTkFont(size=11),
                anchor="w",
            )
            hostname_label.grid(row=0, column=col, padx=8, pady=5, sticky="ew")
            self._hostname_labels[row_num] = (hostname_label, remote_ip)
            col += 1

        # Actions column
        if remote_addr and remote_addr != "-":
            copy_btn = ctk.CTkButton(
                row_frame,
                text="Copy",
                command=lambda addr=remote_addr: self._copy_to_clipboard(addr),
                width=50,
                height=24,
                font=ctk.CTkFont(size=10),
                fg_color="transparent",
                border_width=1,
                text_color=("#1976D2", "#64B5F6"),
                border_color=("#1976D2", "#64B5F6"),
                hover_color=("#E3F2FD", "#1E3A5F"),
            )
            copy_btn.grid(row=0, column=col, padx=4, pady=5)
            Tooltip(copy_btn, "Copy remote address")

    def _copy_to_clipboard(self, text: str):
        """Copy text to clipboard."""
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            # Show brief feedback
            self._show_copy_feedback()
        except Exception:
            pass

    def _show_copy_feedback(self):
        """Show brief visual feedback that text was copied."""
        # Update title briefly to show copied
        original_title = self.title()
        self.title("✓ Copied to clipboard!")
        self.after(1500, lambda: self.title(original_title))

    def _do_dns_lookup(self, ip: str, row_index: int):
        """Perform DNS lookup and update the hostname label."""
        from ..services.port_scanner import PortScanner

        # Check cache first
        if ip in self._dns_cache:
            hostname = self._dns_cache[ip]
        else:
            hostname = PortScanner.reverse_dns_lookup(ip)
            self._dns_cache[ip] = hostname

        # Update the label
        if row_index in self._hostname_labels:
            label, _ = self._hostname_labels[row_index]
            label.configure(text=hostname if hostname != ip else "(no hostname)")

    def _on_close_dialog(self):
        """Handle close button click."""
        self.destroy()
        if self.on_close:
            self.on_close()


class ProcessDetailsDialog(ctk.CTkToplevel):
    """Dialog for displaying detailed process information."""

    def __init__(
        self,
        parent,
        process_info: dict,
        on_close: Optional[Callable[[], None]] = None,
        on_refresh: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the process details dialog.

        Args:
            parent: Parent widget
            process_info: Dictionary with process information
            on_close: Callback when dialog is closed
            on_refresh: Callback to refresh process info
        """
        super().__init__(parent, **kwargs)

        self.process_info = process_info
        self.on_close = on_close
        self.on_refresh = on_refresh

        pid = process_info.get("pid", 0)
        name = process_info.get("name", "Unknown")

        self.title(f"Process Details - {name} (PID: {pid})")
        self.geometry("600x550")
        self.resizable(True, True)
        self.minsize(500, 450)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header frame
        header_frame = ctk.CTkFrame(self, fg_color=("#2196F3", "#1976D2"), corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_columnconfigure(0, weight=1)

        name = self.process_info.get("name", "Unknown")
        pid = self.process_info.get("pid", 0)

        header_label = ctk.CTkLabel(
            header_frame,
            text=f"Process: {name}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white",
        )
        header_label.grid(row=0, column=0, pady=10)

        pid_label = ctk.CTkLabel(
            header_frame,
            text=f"PID: {pid}",
            font=ctk.CTkFont(size=12),
            text_color="white",
        )
        pid_label.grid(row=1, column=0, pady=(0, 10))

        # Main content frame with scrollable area
        content_outer = ctk.CTkFrame(self)
        content_outer.grid(row=1, column=0, sticky="nsew", padx=15, pady=10)
        content_outer.grid_columnconfigure(0, weight=1)
        content_outer.grid_rowconfigure(0, weight=1)

        content_frame = ctk.CTkScrollableFrame(content_outer)
        content_frame.grid(row=0, column=0, sticky="nsew")
        content_frame.grid_columnconfigure(1, weight=1)

        # Process details - build detailed list
        row = 0
        details = [
            ("Name", self.process_info.get("name", "Unknown")),
            ("PID", str(self.process_info.get("pid", 0))),
            ("Status", self.process_info.get("status", "N/A")),
            ("Username", self.process_info.get("username", "N/A")),
        ]

        # CPU and Memory usage
        cpu = self.process_info.get('cpu_percent', 0)
        if cpu is not None:
            details.append(("CPU Usage", f"{cpu:.1f}%"))

        mem_pct = self.process_info.get('memory_percent', 0)
        if mem_pct is not None:
            details.append(("Memory Usage", f"{mem_pct:.1f}%"))

        # Memory in MB (more useful than percentage)
        mem_rss = self.process_info.get('memory_rss_mb')
        if mem_rss:
            details.append(("Memory (RSS)", f"{mem_rss:.1f} MB"))

        mem_vms = self.process_info.get('memory_vms_mb')
        if mem_vms:
            details.append(("Memory (VMS)", f"{mem_vms:.1f} MB"))

        details.append(("Threads", str(self.process_info.get("num_threads", "N/A"))))
        details.append(("Ports Used", str(self.process_info.get("port_count", "N/A"))))

        # Format create time if available
        create_time = self.process_info.get("create_time")
        if create_time:
            from datetime import datetime
            try:
                dt = datetime.fromtimestamp(create_time)
                details.append(("Started", dt.strftime("%Y-%m-%d %H:%M:%S")))
            except Exception:
                pass

        # Parent process
        parent_name = self.process_info.get("parent_name")
        parent_pid = self.process_info.get("parent_pid")
        if parent_name and parent_pid:
            details.append(("Parent Process", f"{parent_name} (PID: {parent_pid})"))

        # Executable path
        path = self.process_info.get("path", "")
        if path:
            details.append(("Executable Path", path))

        # Windows Services
        win_services = self.process_info.get("windows_services", "")
        if win_services:
            details.append(("Windows Services", win_services))

        # Command line (at the end since it can be long)
        cmdline = self.process_info.get("cmdline", "")
        if cmdline:
            details.append(("Command Line", cmdline))

        for label_text, value in details:
            if value and value != "N/A":
                label = ctk.CTkLabel(
                    content_frame,
                    text=f"{label_text}:",
                    font=ctk.CTkFont(size=12, weight="bold"),
                    anchor="w",
                )
                label.grid(row=row, column=0, padx=10, pady=5, sticky="nw")

                # Use wraplength for long values
                wrap = 350 if label_text in ("Command Line", "Executable Path", "Windows Services") else 250
                value_label = ctk.CTkLabel(
                    content_frame,
                    text=str(value),
                    font=ctk.CTkFont(size=12),
                    anchor="w",
                    justify="left",
                    wraplength=wrap,
                )
                value_label.grid(row=row, column=1, padx=10, pady=5, sticky="ew")
                row += 1

        # Buttons frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=15)

        # Refresh button
        if self.on_refresh:
            refresh_btn = ctk.CTkButton(
                btn_frame,
                text="Refresh",
                command=self._on_refresh,
                width=100,
                fg_color="#4CAF50",
                hover_color="#388E3C",
            )
            refresh_btn.grid(row=0, column=0, padx=10)

        # Copy path button
        if path:
            copy_path_btn = ctk.CTkButton(
                btn_frame,
                text="Copy Path",
                command=lambda: self._copy_to_clipboard(path),
                width=100,
                fg_color="transparent",
                border_width=1,
                text_color=("#1976D2", "#64B5F6"),
                border_color=("#1976D2", "#64B5F6"),
                hover_color=("#E3F2FD", "#1E3A5F"),
            )
            copy_path_btn.grid(row=0, column=1, padx=10)

        close_btn = ctk.CTkButton(
            btn_frame,
            text="Close",
            command=self._on_close_proc,
            width=100,
        )
        close_btn.grid(row=0, column=2, padx=10)

    def _copy_to_clipboard(self, text: str):
        """Copy text to clipboard."""
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            # Show brief feedback
            original_title = self.title()
            self.title("✓ Copied to clipboard!")
            self.after(1500, lambda: self.title(original_title))
        except Exception:
            pass

    def _on_refresh(self):
        """Handle refresh button click - close this dialog and reopen with fresh data."""
        if self.on_refresh:
            self.destroy()
            self.on_refresh()

    def _on_close_proc(self):
        """Handle close button click."""
        self.destroy()
        if self.on_close:
            self.on_close()


class CategoryManagementDialog(ctk.CTkToplevel):
    """Dialog for managing custom port categories."""

    # Predefined colors for color picker
    PRESET_COLORS = [
        "#F44336",  # Red
        "#E91E63",  # Pink
        "#9C27B0",  # Purple
        "#673AB7",  # Deep Purple
        "#3F51B5",  # Indigo
        "#2196F3",  # Blue
        "#03A9F4",  # Light Blue
        "#00BCD4",  # Cyan
        "#009688",  # Teal
        "#4CAF50",  # Green
        "#8BC34A",  # Light Green
        "#CDDC39",  # Lime
        "#FFEB3B",  # Yellow
        "#FFC107",  # Amber
        "#FF9800",  # Orange
        "#FF5722",  # Deep Orange
    ]

    def __init__(
        self,
        parent,
        categories_service,
        on_close: Optional[Callable[[], None]] = None,
        on_categories_changed: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the category management dialog.

        Args:
            parent: Parent widget
            categories_service: CustomCategoriesService instance
            on_close: Callback when dialog is closed
            on_categories_changed: Callback when categories are modified
        """
        super().__init__(parent, **kwargs)

        self.categories_service = categories_service
        self.on_close = on_close
        self.on_categories_changed = on_categories_changed
        self.selected_category_id = None

        # Step tracking for guided workflow
        self.current_step = 1  # Steps: 1=Create, 2=Edit name, 3=Pick color, 4=Add rules, 5+=Save
        self.step_completion = {
            1: True,   # Create category is always available
            2: False,  # Edit name (enabled after category selection)
            3: False,  # Pick color (enabled after name entry)
            4: False,  # Add rules (enabled after color selection)
            5: False,  # Save (enabled after rules added or at any point)
        }
        self.color_selected = False

        self.title("Manage Custom Categories")
        self.geometry("800x610")
        self.resizable(True, True)
        self.minsize(700, 700)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()
        self._refresh_category_list()
        self._update_button_states()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        # Header
        header_frame = ctk.CTkFrame(self, fg_color=("#2196F3", "#1976D2"), corner_radius=0)
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")

        header_label = ctk.CTkLabel(
            header_frame,
            text="Custom Port Categories",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white",
        )
        header_label.grid(row=0, column=0, pady=15, padx=20)

        desc_label = ctk.CTkLabel(
            header_frame,
            text="Create categories to organize and filter ports by custom groupings",
            font=ctk.CTkFont(size=12),
            text_color="white",
        )
        desc_label.grid(row=1, column=0, pady=(0, 15), padx=20)

        # Left panel - Category list
        left_panel = ctk.CTkFrame(self)
        left_panel.grid(row=1, column=0, sticky="nsew", padx=(10, 5), pady=10)
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(1, weight=1)

        # Category list header
        list_header = ctk.CTkFrame(left_panel, fg_color="transparent")
        list_header.grid(row=0, column=0, sticky="ew", pady=(10, 5), padx=10)
        list_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_header,
            text="Categories",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        # Add category button
        self.add_category_btn = ctk.CTkButton(
            list_header,
            text="+ New",
            command=self._on_add_category,
            width=70,
            height=28,
            fg_color="#4CAF50",
            hover_color="#388E3C",
        )
        self.add_category_btn.grid(row=0, column=1, sticky="e")

        # Import defaults button
        self.import_defaults_btn = ctk.CTkButton(
            list_header,
            text="Import Defaults",
            command=self._on_import_defaults,
            width=100,
            height=28,
        )
        self.import_defaults_btn.grid(row=0, column=2, sticky="e", padx=(5, 0))

        # Scrollable category list
        self.category_list = ctk.CTkScrollableFrame(left_panel)
        self.category_list.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        self.category_list.grid_columnconfigure(0, weight=1)

        # Right panel - Category editor
        self.right_panel = ctk.CTkFrame(self)
        self.right_panel.grid(row=1, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.right_panel.grid_columnconfigure(0, weight=1)
        self.right_panel.grid_rowconfigure(3, weight=1)

        # Editor title
        self.editor_title = ctk.CTkLabel(
            self.right_panel,
            text="Select a category to edit",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.editor_title.grid(row=0, column=0, pady=10, padx=15, sticky="w")

        # Category name input
        name_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        name_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        name_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(name_frame, text="Name:").grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.name_entry = ctk.CTkEntry(name_frame, placeholder_text="Category name", state="disabled")
        self.name_entry.grid(row=0, column=1, sticky="ew")
        self.name_entry.bind("<KeyRelease>", self._on_name_changed)

        # Color picker
        color_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        color_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=5)

        ctk.CTkLabel(color_frame, text="Color:").grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.color_preview = ctk.CTkFrame(color_frame, width=30, height=30, corner_radius=5)
        self.color_preview.grid(row=0, column=1, sticky="w")
        self.selected_color = "#2196F3"
        self.color_preview.configure(fg_color=self.selected_color)

        # Color palette
        self.palette_frame = ctk.CTkFrame(color_frame, fg_color="transparent")
        self.palette_frame.grid(row=0, column=2, sticky="w", padx=10)

        self.color_buttons = []
        for i, color in enumerate(self.PRESET_COLORS):
            col = i % 8
            row = i // 8
            color_btn = ctk.CTkButton(
                self.palette_frame,
                text="",
                width=25,
                height=25,
                corner_radius=3,
                fg_color=color,
                hover_color=color,
                command=lambda c=color: self._on_color_selected(c),
                state="disabled",
            )
            color_btn.grid(row=row, column=col, padx=1, pady=1)
            self.color_buttons.append(color_btn)

        # Rules section
        rules_header = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        rules_header.grid(row=3, column=0, sticky="new", padx=15, pady=(15, 5))
        rules_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            rules_header,
            text="Matching Rules",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self.add_rule_btn = ctk.CTkButton(
            rules_header,
            text="+ Add Rule",
            command=self._on_add_rule,
            width=80,
            height=24,
            font=ctk.CTkFont(size=11),
            state="disabled",
        )
        self.add_rule_btn.grid(row=0, column=1, sticky="e")

        # Rules list
        self.rules_list = ctk.CTkScrollableFrame(self.right_panel, height=150)
        self.rules_list.grid(row=4, column=0, sticky="nsew", padx=15, pady=5)
        self.rules_list.grid_columnconfigure(0, weight=1)

        # Action buttons
        action_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        action_frame.grid(row=5, column=0, sticky="ew", padx=15, pady=15)

        self.save_btn = ctk.CTkButton(
            action_frame,
            text="Save Changes",
            command=self._on_save,
            width=120,
            fg_color="#4CAF50",
            hover_color="#388E3C",
            state="disabled",
        )
        self.save_btn.grid(row=0, column=0, padx=5)

        self.delete_btn = ctk.CTkButton(
            action_frame,
            text="Delete Category",
            command=self._on_delete,
            width=120,
            fg_color="#F44336",
            hover_color="#D32F2F",
            state="disabled",
        )
        self.delete_btn.grid(row=0, column=1, padx=5)

        # Close button at bottom
        close_btn = ctk.CTkButton(
            self,
            text="Close",
            command=self._on_close_dialog,
            width=100,
        )
        close_btn.grid(row=2, column=0, columnspan=2, pady=15)

    def _refresh_category_list(self):
        """Refresh the category list display."""
        # Clear existing items
        for widget in self.category_list.winfo_children():
            widget.destroy()

        categories = self.categories_service.get_all_categories()

        if not categories:
            empty_label = ctk.CTkLabel(
                self.category_list,
                text="No custom categories.\nClick '+ New' to create one.",
                font=ctk.CTkFont(size=12),
            )
            empty_label.grid(row=0, column=0, pady=20)
            return

        for i, cat in enumerate(categories):
            self._create_category_item(i, cat)

    def _create_category_item(self, index: int, category):
        """Create a category item in the list.

        Args:
            index: Row index
            category: CustomCategory object
        """
        is_selected = category.id == self.selected_category_id
        bg_color = ("#E3F2FD", "#1E3A5F") if is_selected else "transparent"

        item_frame = ctk.CTkFrame(self.category_list, fg_color=bg_color, corner_radius=5)
        item_frame.grid(row=index, column=0, sticky="ew", pady=2)
        item_frame.grid_columnconfigure(1, weight=1)

        # Color indicator
        color_indicator = ctk.CTkFrame(
            item_frame,
            width=20,
            height=20,
            corner_radius=3,
            fg_color=category.color,
        )
        color_indicator.grid(row=0, column=0, padx=(10, 5), pady=8)

        # Category name
        name_label = ctk.CTkLabel(
            item_frame,
            text=category.name,
            font=ctk.CTkFont(size=12, weight="bold" if is_selected else "normal"),
            anchor="w",
        )
        name_label.grid(row=0, column=1, sticky="w", padx=5)

        # Rules count
        rule_count = len(category.rules)
        count_label = ctk.CTkLabel(
            item_frame,
            text=f"{rule_count} rule{'s' if rule_count != 1 else ''}",
            font=ctk.CTkFont(size=10),
            text_color="#9E9E9E",
        )
        count_label.grid(row=0, column=2, padx=10)

        # Make the whole item clickable
        for widget in [item_frame, color_indicator, name_label, count_label]:
            widget.bind("<Button-1>", lambda e, cid=category.id: self._select_category(cid))
            widget.bind("<Button-3>", lambda e, cid=category.id: self._show_context_menu(e, cid))

    def _select_category(self, category_id: str):
        """Select a category for editing.

        Args:
            category_id: ID of the category to select
        """
        self.selected_category_id = category_id
        category = self.categories_service.get_category(category_id)

        if category:
            # Update editor
            self.editor_title.configure(text=f"Editing: {category.name}")
            self.name_entry.configure(state="normal")
            self.name_entry.delete(0, "end")
            self.name_entry.insert(0, category.name)
            self._select_color(category.color)
            self._refresh_rules_list(category)

            # Mark steps as completed
            self.step_completion[2] = True  # Name entry enabled
            self.step_completion[3] = True  # Color selection enabled
            self.step_completion[4] = True  # Add rules enabled
            self.step_completion[5] = len(category.rules) > 0  # Save if rules exist

            # Enable buttons
            self.save_btn.configure(state="normal")
            self.delete_btn.configure(state="normal")
            self._update_button_states()

        self._refresh_category_list()

    def _update_button_states(self):
        """Update button states based on current step completion."""
        # Color buttons enabled after name entry
        for btn in self.color_buttons:
            if self.step_completion[2]:
                btn.configure(state="normal")
            else:
                btn.configure(state="disabled")

        # Add rule button enabled after color selection
        if self.step_completion[3] and self.color_selected:
            self.add_rule_btn.configure(state="normal")
        else:
            self.add_rule_btn.configure(state="disabled")

    def _on_name_changed(self, event=None):
        """Handle name entry change."""
        if self.selected_category_id and self.name_entry.get().strip():
            self.step_completion[2] = True
            # Enable color buttons
            for btn in self.color_buttons:
                btn.configure(state="normal")

    def _on_color_selected(self, color: str):
        """Handle color selection.

        Args:
            color: Hex color code
        """
        self._select_color(color)
        self.color_selected = True
        self.step_completion[3] = True
        # Enable add rule button
        self.add_rule_btn.configure(state="normal")

    def _show_context_menu(self, event, category_id: str):
        """Show right-click context menu for a category.

        Args:
            event: The event object
            category_id: ID of the category
        """
        # Select the category first
        self._select_category(category_id)

        # Create context menu
        context_menu = make_menu(self)
        context_menu.add_command(
            label="Edit",
            command=lambda: None,  # Category already selected, editor is shown
        )
        context_menu.add_command(
            label="Rename",
            command=lambda: self._rename_category(category_id),
        )
        context_menu.add_separator()
        context_menu.add_command(
            label="Delete",
            command=lambda: self._on_delete(),
        )

        # Show the menu at cursor position
        try:
            context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            context_menu.grab_release()

    def _rename_category(self, category_id: str):
        """Show a dialog to rename a category.

        Args:
            category_id: ID of the category to rename
        """
        category = self.categories_service.get_category(category_id)
        if not category:
            return

        # Create a simple rename dialog
        RenameDialog(
            self,
            title="Rename Category",
            current_name=category.name,
            on_confirm=lambda new_name: self._do_rename(category_id, new_name),
        )

    def _do_rename(self, category_id: str, new_name: str):
        """Actually rename the category.

        Args:
            category_id: ID of the category
            new_name: New name for the category
        """
        new_name = new_name.strip()
        if not new_name:
            return

        self.categories_service.update_category(category_id, name=new_name)
        self._refresh_category_list()

        # Update editor if this is the selected category
        if self.selected_category_id == category_id:
            self._select_category(category_id)

        self._notify_changes()

    def _select_color(self, color: str):
        """Select a color.

        Args:
            color: Hex color code
        """
        self.selected_color = color
        self.color_preview.configure(fg_color=color)

    def _refresh_rules_list(self, category):
        """Refresh the rules list for a category.

        Args:
            category: CustomCategory object
        """
        # Clear existing items
        for widget in self.rules_list.winfo_children():
            widget.destroy()

        if not category.rules:
            empty_label = ctk.CTkLabel(
                self.rules_list,
                text="No rules. Click '+ Add Rule' to create one.",
                font=ctk.CTkFont(size=11),
            )
            empty_label.grid(row=0, column=0, pady=10)
            return

        for i, rule in enumerate(category.rules):
            self._create_rule_item(i, rule)

    def _create_rule_item(self, index: int, rule: dict):
        """Create a rule item in the list.

        Args:
            index: Row index
            rule: Rule dictionary
        """
        rule_frame = ctk.CTkFrame(self.rules_list, corner_radius=5)
        rule_frame.grid(row=index, column=0, sticky="ew", pady=2)
        rule_frame.grid_columnconfigure(1, weight=1)

        # Rule type badge
        type_colors = {
            "port": "#4CAF50",
            "port_range": "#2196F3",
            "process": "#FF9800",
        }
        rule_type = rule.get("rule_type", "")
        badge_color = type_colors.get(rule_type, "#9E9E9E")

        badge = ctk.CTkLabel(
            rule_frame,
            text=rule_type.upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="white",
            fg_color=badge_color,
            corner_radius=3,
            width=80,
        )
        badge.grid(row=0, column=0, padx=10, pady=8)

        # Pattern
        pattern_label = ctk.CTkLabel(
            rule_frame,
            text=rule.get("pattern", ""),
            font=ctk.CTkFont(size=12),
            anchor="w",
        )
        pattern_label.grid(row=0, column=1, sticky="w", padx=5)

        # Delete button
        delete_btn = ctk.CTkButton(
            rule_frame,
            text="✕",
            command=lambda idx=index: self._on_delete_rule(idx),
            width=28,
            height=28,
            fg_color="transparent",
            hover_color="#FFEBEE",
            text_color="#F44336",
        )
        delete_btn.grid(row=0, column=2, padx=5)

    def _on_add_category(self):
        """Handle add category button click."""
        category = self.categories_service.create_category(
            name="New Category",
            color="#2196F3",
            description="",
        )
        self._select_category(category.id)
        self._notify_changes()

    def _on_import_defaults(self):
        """Import default category templates."""
        count = self.categories_service.import_default_categories()
        self._refresh_category_list()
        self._notify_changes()

    def _on_add_rule(self):
        """Handle add rule button click."""
        if not self.selected_category_id:
            return

        # Show rule creation dialog
        AddRuleDialog(
            self,
            on_confirm=self._add_rule,
        )

    def _add_rule(self, rule_type: str, pattern: str):
        """Add a rule to the selected category.

        Args:
            rule_type: Type of rule
            pattern: Pattern to match
        """
        if not self.selected_category_id:
            return

        self.categories_service.add_rule_to_category(
            self.selected_category_id,
            rule_type,
            pattern,
        )

        category = self.categories_service.get_category(self.selected_category_id)
        if category:
            self._refresh_rules_list(category)
        self._refresh_category_list()
        self._notify_changes()

    def _on_delete_rule(self, rule_index: int):
        """Delete a rule from the selected category.

        Args:
            rule_index: Index of the rule to delete
        """
        if not self.selected_category_id:
            return

        self.categories_service.remove_rule_from_category(
            self.selected_category_id,
            rule_index,
        )

        category = self.categories_service.get_category(self.selected_category_id)
        if category:
            self._refresh_rules_list(category)
        self._refresh_category_list()
        self._notify_changes()

    def _on_save(self):
        """Save changes to the selected category."""
        if not self.selected_category_id:
            return

        name = self.name_entry.get().strip()
        if not name:
            return

        self.categories_service.update_category(
            self.selected_category_id,
            name=name,
            color=self.selected_color,
        )

        self._refresh_category_list()
        self._notify_changes()

    def _on_delete(self):
        """Delete the selected category."""
        if not self.selected_category_id:
            return

        # Show confirmation dialog
        ConfirmationDialog(
            self,
            title="Delete Category",
            message=f"Are you sure you want to delete this category?",
            process_name="This action cannot be undone.",
            on_confirm=self._do_delete,
        )

    def _do_delete(self):
        """Actually delete the category after confirmation."""
        if not self.selected_category_id:
            return

        self.categories_service.delete_category(self.selected_category_id)
        self.selected_category_id = None

        # Reset editor
        self.editor_title.configure(text="Select a category to edit")
        self.name_entry.delete(0, "end")
        self._select_color("#2196F3")

        # Clear rules list
        for widget in self.rules_list.winfo_children():
            widget.destroy()

        # Disable buttons
        self.save_btn.configure(state="disabled")
        self.delete_btn.configure(state="disabled")

        self._refresh_category_list()
        self._notify_changes()

    def _notify_changes(self):
        """Notify that categories have been changed."""
        if self.on_categories_changed:
            self.on_categories_changed()

    def _on_close_dialog(self):
        """Handle close button click."""
        self.destroy()
        if self.on_close:
            self.on_close()


class AddRuleDialog(ctk.CTkToplevel):
    """Dialog for adding a new rule to a category."""

    def __init__(
        self,
        parent,
        on_confirm: Optional[Callable[[str, str], None]] = None,
        **kwargs
    ):
        """Initialize the add rule dialog.

        Args:
            parent: Parent widget
            on_confirm: Callback with (rule_type, pattern) when confirmed
        """
        super().__init__(parent, **kwargs)

        self.on_confirm = on_confirm
        self.pattern_entered = False

        self.title("Add Matching Rule")
        self.geometry("400x265")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self._setup_ui()
        # Enable pattern entry since "port" is the default selection
        self.pattern_entry.configure(state="normal")
        self._update_button_state()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)

        # Rule type selection
        type_frame = ctk.CTkFrame(self, fg_color="transparent")
        type_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            type_frame,
            text="Rule Type:",
            font=ctk.CTkFont(size=12),
        ).grid(row=0, column=0, sticky="w")

        self.rule_type_var = ctk.StringVar(value="port")
        self.rule_type_menu = ctk.CTkOptionMenu(
            type_frame,
            values=["port", "port_range", "process"],
            variable=self.rule_type_var,
            command=self._on_type_change,
            width=200,
        )
        self.rule_type_menu.grid(row=1, column=0, sticky="w", pady=5)

        # Pattern input
        pattern_frame = ctk.CTkFrame(self, fg_color="transparent")
        pattern_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)

        self.pattern_label = ctk.CTkLabel(
            pattern_frame,
            text="Port Number:",
            font=ctk.CTkFont(size=12),
        )
        self.pattern_label.grid(row=0, column=0, sticky="w")

        self.pattern_entry = ctk.CTkEntry(
            pattern_frame,
            placeholder_text="e.g., 8080",
            width=200,
            state="disabled",
        )
        self.pattern_entry.grid(row=1, column=0, sticky="w", pady=5)
        self.pattern_entry.bind("<KeyRelease>", self._on_pattern_changed)

        # Help text
        self.help_label = ctk.CTkLabel(
            pattern_frame,
            text="Enter a port number (e.g., 8080)",
            font=ctk.CTkFont(size=10),
            text_color="#9E9E9E",
        )
        self.help_label.grid(row=2, column=0, sticky="w")

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=20)

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            width=100,
        ).grid(row=0, column=0, padx=10)

        self.add_rule_confirm_btn = ctk.CTkButton(
            btn_frame,
            text="Add Rule",
            command=self._on_add,
            width=100,
            fg_color="#4CAF50",
            hover_color="#388E3C",
            state="disabled",
        )
        self.add_rule_confirm_btn.grid(row=0, column=1, padx=10)

    def _update_button_state(self):
        """Update button state based on pattern entry."""
        if self.pattern_entered and self.pattern_entry.get().strip():
            self.add_rule_confirm_btn.configure(state="normal")
        else:
            self.add_rule_confirm_btn.configure(state="disabled")

    def _on_pattern_changed(self, event=None):
        """Handle pattern entry change."""
        if self.pattern_entry.get().strip():
            self.pattern_entered = True
            self.add_rule_confirm_btn.configure(state="normal")
        else:
            self.pattern_entered = False
            self.add_rule_confirm_btn.configure(state="disabled")

    def _on_type_change(self, value):
        """Handle rule type change."""
        # Enable pattern entry when type is selected
        self.pattern_entry.configure(state="normal")

        if value == "port":
            self.pattern_label.configure(text="Port Number:")
            self.pattern_entry.configure(placeholder_text="e.g., 8080")
            self.help_label.configure(text="Enter a port number (e.g., 8080)")
        elif value == "port_range":
            self.pattern_label.configure(text="Port Range:")
            self.pattern_entry.configure(placeholder_text="e.g., 8000-8999")
            self.help_label.configure(text="Enter a range (start-end, e.g., 8000-8999)")
        elif value == "process":
            self.pattern_label.configure(text="Process Pattern:")
            self.pattern_entry.configure(placeholder_text="e.g., node* or python*")
            self.help_label.configure(text="Use * for wildcard (e.g., node*, *sql*)")

    def _on_add(self):
        """Handle add button click."""
        rule_type = self.rule_type_var.get()
        pattern = self.pattern_entry.get().strip()

        if not pattern:
            return

        self.destroy()
        if self.on_confirm:
            self.on_confirm(rule_type, pattern)


class RenameDialog(ctk.CTkToplevel):
    """Dialog for renaming a category."""

    def __init__(
        self,
        parent,
        title: str = "Rename",
        current_name: str = "",
        on_confirm: Optional[Callable[[str], None]] = None,
        **kwargs
    ):
        """Initialize the rename dialog.

        Args:
            parent: Parent widget
            title: Dialog title
            current_name: Current name to display
            on_confirm: Callback with new name when confirmed
        """
        super().__init__(parent, **kwargs)

        self.on_confirm = on_confirm

        self.title(title)
        self.geometry("350x150")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        self._setup_ui(current_name)
        _center_dialog(self, parent)

    def _setup_ui(self, current_name: str):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)

        # Label
        ctk.CTkLabel(
            self,
            text="Enter new name:",
            font=ctk.CTkFont(size=12),
        ).grid(row=0, column=0, pady=(20, 10), padx=20, sticky="w")

        # Text entry
        self.name_entry = ctk.CTkEntry(
            self,
            placeholder_text="Category name",
            font=ctk.CTkFont(size=12),
        )
        self.name_entry.grid(row=1, column=0, pady=10, padx=20, sticky="ew")
        self.name_entry.insert(0, current_name)
        self.name_entry.select_range(0, "end")
        self.name_entry.focus()

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=20)

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            width=100,
        ).grid(row=0, column=0, padx=10)

        ctk.CTkButton(
            btn_frame,
            text="Rename",
            command=self._on_confirm_click,
            width=100,
            fg_color="#4CAF50",
            hover_color="#388E3C",
        ).grid(row=0, column=1, padx=10)

        # Bind Enter key
        self.name_entry.bind("<Return>", lambda e: self._on_confirm_click())

    def _on_confirm_click(self):
        """Handle confirm button click."""
        new_name = self.name_entry.get().strip()
        self.destroy()
        if new_name and self.on_confirm:
            self.on_confirm(new_name)


class KeyboardShortcutsDialog(ctk.CTkToplevel):
    """Dialog showing available keyboard shortcuts."""

    def __init__(self, parent, **kwargs):
        """Initialize the keyboard shortcuts dialog.

        Args:
            parent: Parent widget
        """
        super().__init__(parent, **kwargs)

        self.title("Keyboard Shortcuts")
        self.geometry("500x450")
        self.resizable(False, False)

        self.transient(parent)
        self.grab_set()

        # Bind Escape to close
        self.bind("<Escape>", lambda e: self.destroy())

        self._setup_ui()

        # Center the dialog on parent
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Set up the dialog UI."""
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

        title_label = ctk.CTkLabel(
            title_frame,
            text="⌨️ Keyboard Shortcuts",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        title_label.grid(row=0, column=0, sticky="w")

        hint_label = ctk.CTkLabel(
            title_frame,
            text="Press F1 anytime to show this help",
            font=ctk.CTkFont(size=11),
            text_color="#9E9E9E",
        )
        hint_label.grid(row=1, column=0, sticky="w")

        # Shortcuts list in scrollable frame
        shortcuts_frame = ctk.CTkScrollableFrame(self)
        shortcuts_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        shortcuts_frame.grid_columnconfigure(0, weight=1)
        shortcuts_frame.grid_columnconfigure(1, weight=0)

        # Define shortcuts
        shortcuts = [
            ("Navigation", None),  # Section header
            ("F5", "Refresh port data"),
            ("Ctrl+F", "Focus search box"),
            ("↑ / ↓", "Navigate between rows"),
            ("Escape", "Close dialog / Clear search"),

            ("Selection", None),  # Section header
            ("Ctrl+A", "Select all visible rows"),
            ("Ctrl+Click", "Toggle individual selection"),
            ("Shift+Click", "Range selection"),
            ("Ctrl+Shift+P", "Select all ports for current process"),

            ("Actions", None),  # Section header
            ("Enter", "Show connection details for selected port"),
            ("Delete / Ctrl+D", "Release selected port(s)"),

            ("Application", None),  # Section header
            ("F1", "Show this help dialog"),
        ]

        row = 0
        for shortcut, description in shortcuts:
            if description is None:
                # Section header
                if row > 0:
                    # Add spacing before section
                    spacer = ctk.CTkFrame(shortcuts_frame, height=10, fg_color="transparent")
                    spacer.grid(row=row, column=0, columnspan=2, sticky="ew")
                    row += 1

                header = ctk.CTkLabel(
                    shortcuts_frame,
                    text=shortcut,
                    font=ctk.CTkFont(size=13, weight="bold"),
                    text_color=("#2196F3", "#64B5F6"),
                )
                header.grid(row=row, column=0, columnspan=2, sticky="w", pady=(5, 5))
            else:
                # Shortcut row
                key_label = ctk.CTkLabel(
                    shortcuts_frame,
                    text=shortcut,
                    font=ctk.CTkFont(family="Consolas", size=12),
                    fg_color=("#E8E8E8", "#383838"),
                    corner_radius=4,
                    padx=8,
                    pady=2,
                )
                key_label.grid(row=row, column=0, sticky="w", pady=3)

                desc_label = ctk.CTkLabel(
                    shortcuts_frame,
                    text=description,
                    font=ctk.CTkFont(size=12),
                    anchor="w",
                )
                desc_label.grid(row=row, column=1, sticky="w", padx=(15, 0), pady=3)

            row += 1

        # Close button
        close_btn = ctk.CTkButton(
            self,
            text="Close",
            command=self.destroy,
            width=100,
        )
        close_btn.grid(row=2, column=0, pady=15)


class ImproveScoreDialog(ctk.CTkToplevel):
    """Dialog showing security score breakdown with actionable fix buttons."""

    def __init__(
        self,
        parent,
        breakdown,
        security_score_service,
        on_fix_click: Optional[Callable[[str], None]] = None,
        on_close: Optional[Callable[[], None]] = None,
        **kwargs
    ):
        """Initialize the Improve Score dialog.

        Args:
            parent: Parent window
            breakdown: ScoreBreakdown dataclass instance
            security_score_service: SecurityScore service for grade descriptions
            on_fix_click: Callback receiving category key when Fix is clicked
            on_close: Callback when the dialog is closed
        """
        super().__init__(parent, **kwargs)

        self.breakdown = breakdown
        self.security_score_service = security_score_service
        self.on_fix_click = on_fix_click
        self.on_close_callback = on_close

        self.title("Improve Your Security Score")
        self.geometry("520x480")
        self.resizable(True, True)
        self.minsize(420, 380)

        self.transient(parent)
        self.grab_set()
        self.bind("<Escape>", lambda e: self._close())
        self.protocol("WM_DELETE_WINDOW", self._close)

        self._setup_ui()
        _center_dialog(self, parent)

    def _setup_ui(self):
        """Build the dialog UI."""
        bd = self.breakdown

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header frame with current score and potential score
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=1)

        # Current score section
        current_frame = ctk.CTkFrame(header_frame, corner_radius=12)
        current_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # Score color based on status
        if bd.status == "good":
            score_fg = "#2E7D32"
        elif bd.status == "caution":
            score_fg = "#E65100"
        else:
            score_fg = "#C62828"

        current_frame.configure(fg_color=score_fg)

        ctk.CTkLabel(
            current_frame,
            text=str(bd.total_score),
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color="white",
        ).pack(pady=(10, 0))

        ctk.CTkLabel(
            current_frame,
            text=f"Grade: {bd.grade} - Current",
            font=ctk.CTkFont(size=12),
            text_color="#E8F5E9",
        ).pack(pady=(0, 10))

        # Potential score section
        fixable_deductions = (
            bd.suspicious_ports_deduction +
            bd.critical_ports_deduction +
            bd.caution_ports_deduction +
            bd.conflict_deduction +
            bd.high_port_count_deduction
        )
        potential_score = min(100, bd.total_score + fixable_deductions)
        potential_grade, _, potential_color = self.security_score_service._get_grade(potential_score)

        potential_frame = ctk.CTkFrame(header_frame, corner_radius=12, fg_color="#2E7D32")
        potential_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        ctk.CTkLabel(
            potential_frame,
            text=str(potential_score),
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color="white",
        ).pack(pady=(10, 0))

        ctk.CTkLabel(
            potential_frame,
            text=f"Grade: {potential_grade} - Potential",
            font=ctk.CTkFont(size=12),
            text_color="#E8F5E9",
        ).pack(pady=(0, 10))

        # Deductions list
        deduction_items = []
        if bd.suspicious_ports_deduction > 0:
            deduction_items.append({
                "key": "suspicious", "name": f"Suspicious Ports ({bd.suspicious_count})",
                "deduction": bd.suspicious_ports_deduction, "color": "#E74C3C",
                "icon": "!!", "fix_label": "View Suspicious",
            })
        if bd.critical_ports_deduction > 0:
            deduction_items.append({
                "key": "critical", "name": f"Critical Ports ({bd.critical_count})",
                "deduction": bd.critical_ports_deduction, "color": "#E67E22",
                "icon": "!!", "fix_label": "View Critical",
            })
        if bd.caution_ports_deduction > 0:
            deduction_items.append({
                "key": "caution", "name": f"Caution Ports ({bd.caution_count})",
                "deduction": bd.caution_ports_deduction, "color": "#F39C12",
                "icon": "!", "fix_label": "View Caution",
            })
        if bd.anomaly_deduction > 0:
            deduction_items.append({
                "key": "anomaly", "name": f"Anomalies ({bd.anomaly_count})",
                "deduction": bd.anomaly_deduction, "color": "#9B59B6",
                "icon": "!", "fix_label": None,
            })
        if bd.conflict_deduction > 0:
            deduction_items.append({
                "key": "conflict", "name": f"Port Conflicts ({bd.conflict_count})",
                "deduction": bd.conflict_deduction, "color": "#E91E63",
                "icon": "!", "fix_label": "View Conflicts",
            })
        if bd.high_port_count_deduction > 0:
            deduction_items.append({
                "key": "high_port_count", "name": f"High Port Count ({bd.total_ports})",
                "deduction": bd.high_port_count_deduction, "color": "#95A5A6",
                "icon": "i", "fix_label": "View All Ports",
            })

        # Scrollable deduction list
        scroll_frame = ctk.CTkScrollableFrame(self, height=250)
        scroll_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=5)
        scroll_frame.grid_columnconfigure(0, weight=1)

        if not deduction_items:
            ctk.CTkLabel(
                scroll_frame,
                text="No issues detected! Your score is perfect.",
                font=ctk.CTkFont(size=13),
                text_color="#4CAF50",
            ).grid(row=0, column=0, pady=20)
        else:
            # Section header
            ctk.CTkLabel(
                scroll_frame,
                text="Score Deductions:",
                font=ctk.CTkFont(size=14, weight="bold"),
            ).grid(row=0, column=0, sticky="w", padx=5, pady=(5, 8))

            for i, item in enumerate(deduction_items):
                row_frame = ctk.CTkFrame(scroll_frame, corner_radius=8)
                row_frame.grid(row=i + 1, column=0, sticky="ew", pady=3, padx=5)
                row_frame.grid_columnconfigure(1, weight=1)

                # Color-coded icon
                icon_lbl = ctk.CTkLabel(
                    row_frame, text=item["icon"], width=30,
                    text_color=item["color"],
                    font=ctk.CTkFont(size=16, weight="bold"),
                )
                icon_lbl.grid(row=0, column=0, padx=(10, 5), pady=10)

                # Category info
                info_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
                info_frame.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

                ctk.CTkLabel(
                    info_frame, text=item["name"],
                    font=ctk.CTkFont(size=13, weight="bold"), anchor="w",
                ).pack(anchor="w")

                ctk.CTkLabel(
                    info_frame, text=f"-{item['deduction']} points",
                    font=ctk.CTkFont(size=11), text_color=item["color"], anchor="w",
                ).pack(anchor="w")

                # Fix button
                if item["fix_label"] and self.on_fix_click:
                    fix_btn = ctk.CTkButton(
                        row_frame, text=item["fix_label"],
                        command=lambda k=item["key"]: self._on_fix(k),
                        width=110, height=28,
                        fg_color="#2196F3", hover_color="#1976D2",
                    )
                    fix_btn.grid(row=0, column=2, padx=10, pady=10)

        # Footer
        footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        footer_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(5, 15))
        footer_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            footer_frame,
            text=f"Total Ports Monitored: {bd.total_ports}",
            font=ctk.CTkFont(size=11),
            text_color="gray",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            footer_frame, text="Close", command=self._close,
            width=100, fg_color="#555555", hover_color="#666666",
        ).grid(row=0, column=1, sticky="e")

    def _close(self):
        """Close the dialog and notify parent."""
        self.destroy()
        if self.on_close_callback:
            self.on_close_callback()

    def _on_fix(self, category_key: str):
        """Handle fix button click."""
        self._close()
        if self.on_fix_click:
            self.on_fix_click(category_key)
