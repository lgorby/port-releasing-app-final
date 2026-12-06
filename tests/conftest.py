"""Shared test setup. One hidden window for the whole run: creating several Tk windows in one process fails on Windows."""

import customtkinter as ctk
import pytest


@pytest.fixture(scope="session")
def tk_root():
    root = ctk.CTk()
    root.withdraw()
    yield root
    root.destroy()
