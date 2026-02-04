"""
Dialog Components - Confirmation and warning dialogs.
"""

import customtkinter as ctk
from typing import Callable, Optional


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
