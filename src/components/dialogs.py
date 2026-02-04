"""
Dialog Components - Confirmation and warning dialogs.
"""

import customtkinter as ctk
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
        if self.on_confirm:
            self.on_confirm()
        self.destroy()

    def _on_cancel(self):
        """Handle cancel button click."""
        if self.on_cancel:
            self.on_cancel()
        self.destroy()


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
        if self.on_proceed:
            self.on_proceed()
        self.destroy()

    def _on_cancel(self):
        """Handle cancel button click."""
        if self.on_cancel:
            self.on_cancel()
        self.destroy()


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
        if self.on_retry:
            self.on_retry()
        self.destroy()

    def _on_close(self):
        """Handle close button click."""
        if self.on_close:
            self.on_close()
        self.destroy()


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
        self.geometry("400x180")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui(message, details)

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
            wraplength=350,
        )
        msg_label.grid(row=1, column=0, pady=5)

        if details:
            details_label = ctk.CTkLabel(
                msg_frame,
                text=details,
                font=ctk.CTkFont(size=11),
                text_color="#888888",
                wraplength=350,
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
        if self.on_close:
            self.on_close()
        self.destroy()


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
        self.geometry("500x350")
        self.resizable(False, False)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()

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
        if self.on_force_kill:
            self.on_force_kill()
        self.destroy()

    def _on_cancel(self):
        """Handle cancel button click."""
        if self.on_cancel:
            self.on_cancel()
        self.destroy()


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
        if self.on_close:
            self.on_close()
        self.destroy()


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
        self.geometry("700x500")
        self.resizable(True, True)
        self.minsize(500, 350)

        # Center the dialog
        self.transient(parent)
        self.grab_set()

        self._setup_ui()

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

        # Scrollable frame for connections
        scroll_frame = ctk.CTkScrollableFrame(content_frame)
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        scroll_frame.grid_columnconfigure(0, weight=1)

        # Table header
        self._create_table_header(scroll_frame)

        # Connection rows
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
        """Create the table header row."""
        header_row = ctk.CTkFrame(parent, fg_color=("#E0E0E0", "#424242"))
        header_row.grid(row=0, column=0, sticky="ew", pady=(0, 5))

        headers = ["Status", "Local Address", "Remote Address", "Hostname", "Actions"]
        weights = [1, 2, 2, 2, 1]

        for i, (header, weight) in enumerate(zip(headers, weights)):
            header_row.grid_columnconfigure(i, weight=weight)
            ctk.CTkLabel(
                header_row,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
            ).grid(row=0, column=i, padx=8, pady=8, sticky="ew")

    def _create_connection_row(self, parent, conn: dict, index: int):
        """Create a row for a single connection."""
        # Alternate row colors
        bg_color = ("#FAFAFA", "#303030") if index % 2 == 0 else ("#FFFFFF", "#252525")

        row_frame = ctk.CTkFrame(parent, fg_color=bg_color)
        row_frame.grid(row=index, column=0, sticky="ew", pady=1)

        # Configure column weights to match header
        weights = [1, 2, 2, 2, 1]
        for i, weight in enumerate(weights):
            row_frame.grid_columnconfigure(i, weight=weight)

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

        status_label = ctk.CTkLabel(
            row_frame,
            text=status,
            font=ctk.CTkFont(size=11),
            text_color=status_color,
            anchor="w",
        )
        status_label.grid(row=0, column=0, padx=8, pady=6, sticky="ew")

        # Local address
        local_addr = conn.get("local_address", "")
        local_label = ctk.CTkLabel(
            row_frame,
            text=local_addr,
            font=ctk.CTkFont(size=11),
            anchor="w",
        )
        local_label.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

        # Remote address (with copy button)
        remote_addr = conn.get("remote_address", "-")
        remote_ip = conn.get("remote_ip", "")

        remote_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        remote_frame.grid(row=0, column=2, padx=8, pady=6, sticky="ew")
        remote_frame.grid_columnconfigure(0, weight=1)

        remote_label = ctk.CTkLabel(
            remote_frame,
            text=remote_addr if remote_addr else "-",
            font=ctk.CTkFont(size=11),
            anchor="w",
        )
        remote_label.grid(row=0, column=0, sticky="ew")

        # Hostname (DNS lookup)
        hostname_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        hostname_frame.grid(row=0, column=3, padx=8, pady=6, sticky="ew")
        hostname_frame.grid_columnconfigure(0, weight=1)

        hostname_label = ctk.CTkLabel(
            hostname_frame,
            text="-",
            font=ctk.CTkFont(size=11),
            anchor="w",
        )
        hostname_label.grid(row=0, column=0, sticky="ew")

        # Store reference for DNS lookup button
        self._hostname_labels = getattr(self, '_hostname_labels', {})
        self._hostname_labels[index] = (hostname_label, remote_ip)

        # Actions column
        actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
        actions_frame.grid(row=0, column=4, padx=4, pady=4, sticky="ew")

        if remote_addr and remote_addr != "-":
            # Copy button
            copy_btn = ctk.CTkButton(
                actions_frame,
                text="📋",
                command=lambda addr=remote_addr: self._copy_to_clipboard(addr),
                width=28,
                height=24,
                font=ctk.CTkFont(size=12),
                fg_color="transparent",
                border_width=1,
                text_color=("#1976D2", "#64B5F6"),
                border_color=("#1976D2", "#64B5F6"),
                hover_color=("#E3F2FD", "#1E3A5F"),
            )
            copy_btn.grid(row=0, column=0, padx=2)
            Tooltip(copy_btn, "Copy remote address")

            # DNS lookup button
            if remote_ip:
                dns_btn = ctk.CTkButton(
                    actions_frame,
                    text="🔍",
                    command=lambda ip=remote_ip, idx=index: self._do_dns_lookup(ip, idx),
                    width=28,
                    height=24,
                    font=ctk.CTkFont(size=12),
                    fg_color="transparent",
                    border_width=1,
                    text_color=("#1976D2", "#64B5F6"),
                    border_color=("#1976D2", "#64B5F6"),
                    hover_color=("#E3F2FD", "#1E3A5F"),
                )
                dns_btn.grid(row=0, column=1, padx=2)
                Tooltip(dns_btn, "Reverse DNS lookup")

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
        if self.on_close:
            self.on_close()
        self.destroy()
