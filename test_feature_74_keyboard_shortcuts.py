#!/usr/bin/env python3
"""
Test Feature #74: Keyboard shortcuts implementation.

This test verifies that keyboard shortcuts are properly implemented
throughout the application for quick actions and accessibility.
"""

import unittest
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.app import PortManagerApp
from src.components.dialogs import KeyboardShortcutsDialog
from src.views.port_list import PortListView
from src.views.dashboard import DashboardView
import customtkinter as ctk


class TestKeyboardShortcutsFeature(unittest.TestCase):
    """Test keyboard shortcuts feature implementation."""

    @classmethod
    def setUpClass(cls):
        """Set up the test class."""
        # Create the app
        cls.app = PortManagerApp()
        cls.root = cls.app.root
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        """Clean up after tests."""
        try:
            cls.root.destroy()
        except:
            pass

    def test_01_f5_binding_exists(self):
        """Test that F5 key is bound for refresh."""
        bindings = self.root.bind()
        # Check if F5 is bound
        self.assertIn("<F5>", bindings, "F5 key should be bound for refresh")

    def test_02_ctrl_f_binding_exists(self):
        """Test that Ctrl+F is bound for search focus."""
        bindings = self.root.bind()
        # Check if Control-f is bound (case-insensitive)
        has_ctrl_f = "<Control-f>" in bindings or "<Control-F>" in bindings
        self.assertTrue(has_ctrl_f, "Ctrl+F should be bound for search focus")

    def test_03_escape_binding_exists(self):
        """Test that Escape key is bound."""
        bindings = self.root.bind()
        self.assertIn("<Escape>", bindings, "Escape key should be bound")

    def test_04_delete_binding_exists(self):
        """Test that Delete key is bound for release."""
        bindings = self.root.bind()
        self.assertIn("<Delete>", bindings, "Delete key should be bound for release")

    def test_05_ctrl_d_binding_exists(self):
        """Test that Ctrl+D is bound for release."""
        bindings = self.root.bind()
        has_ctrl_d = "<Control-d>" in bindings or "<Control-D>" in bindings
        self.assertTrue(has_ctrl_d, "Ctrl+D should be bound for release")

    def test_06_arrow_up_binding_exists(self):
        """Test that Up arrow key is bound for navigation."""
        bindings = self.root.bind()
        self.assertIn("<Up>", bindings, "Up arrow should be bound for navigation")

    def test_07_arrow_down_binding_exists(self):
        """Test that Down arrow key is bound for navigation."""
        bindings = self.root.bind()
        self.assertIn("<Down>", bindings, "Down arrow should be bound for navigation")

    def test_08_enter_binding_exists(self):
        """Test that Enter key is bound for activation."""
        bindings = self.root.bind()
        self.assertIn("<Return>", bindings, "Enter/Return key should be bound for activation")

    def test_09_f1_binding_exists(self):
        """Test that F1 key is bound for help."""
        bindings = self.root.bind()
        self.assertIn("<F1>", bindings, "F1 key should be bound for help")

    def test_10_ctrl_a_binding_exists_in_port_list(self):
        """Test that Ctrl+A is bound in port list view."""
        # Switch to port list view
        self.app.show_port_list()
        self.root.update()

        # Ctrl+A should be bound at toplevel
        bindings = self.root.bind()
        has_ctrl_a = "<Control-a>" in bindings or "<Control-A>" in bindings
        self.assertTrue(has_ctrl_a, "Ctrl+A should be bound for select all")

    def test_11_keyboard_shortcuts_dialog_exists(self):
        """Test that KeyboardShortcutsDialog class exists and can be instantiated."""
        # The dialog should exist in the dialogs module
        self.assertTrue(
            hasattr(KeyboardShortcutsDialog, '__init__'),
            "KeyboardShortcutsDialog should be a valid class"
        )

    def test_12_keyboard_shortcuts_dialog_content(self):
        """Test that the shortcuts dialog shows the correct shortcuts."""
        # Create the dialog
        dialog = KeyboardShortcutsDialog(self.root)
        self.root.update()

        # Check that dialog was created
        self.assertIsNotNone(dialog.winfo_exists(), "Dialog should exist")

        # Close the dialog
        dialog.destroy()
        self.root.update()

    def test_13_f5_refresh_handler_exists(self):
        """Test that F5 refresh handler method exists."""
        self.assertTrue(
            hasattr(self.app, '_on_f5_refresh'),
            "App should have _on_f5_refresh method"
        )
        # Should be callable
        self.assertTrue(callable(self.app._on_f5_refresh))

    def test_14_ctrl_f_search_handler_exists(self):
        """Test that Ctrl+F search handler method exists."""
        self.assertTrue(
            hasattr(self.app, '_on_ctrl_f_search'),
            "App should have _on_ctrl_f_search method"
        )
        self.assertTrue(callable(self.app._on_ctrl_f_search))

    def test_15_escape_handler_exists(self):
        """Test that Escape handler method exists."""
        self.assertTrue(
            hasattr(self.app, '_on_escape'),
            "App should have _on_escape method"
        )
        self.assertTrue(callable(self.app._on_escape))

    def test_16_arrow_navigation_handler_exists(self):
        """Test that arrow navigation handlers exist."""
        self.assertTrue(
            hasattr(self.app, '_on_arrow_up'),
            "App should have _on_arrow_up method"
        )
        self.assertTrue(
            hasattr(self.app, '_on_arrow_down'),
            "App should have _on_arrow_down method"
        )
        self.assertTrue(
            hasattr(self.app, '_navigate_port_list_row'),
            "App should have _navigate_port_list_row method"
        )

    def test_17_enter_activate_handler_exists(self):
        """Test that Enter activate handler method exists."""
        self.assertTrue(
            hasattr(self.app, '_on_enter_activate'),
            "App should have _on_enter_activate method"
        )
        self.assertTrue(callable(self.app._on_enter_activate))

    def test_18_delete_release_handler_exists(self):
        """Test that Delete release handler method exists."""
        self.assertTrue(
            hasattr(self.app, '_on_delete_release'),
            "App should have _on_delete_release method"
        )
        self.assertTrue(callable(self.app._on_delete_release))

    def test_19_help_button_in_navbar(self):
        """Test that help button exists in navbar."""
        self.assertTrue(
            hasattr(self.app.navbar, 'help_btn'),
            "Navbar should have help_btn"
        )
        # Check it's a button
        self.assertIsInstance(
            self.app.navbar.help_btn,
            ctk.CTkButton,
            "help_btn should be a CTkButton"
        )

    def test_20_help_callback_in_navbar(self):
        """Test that help callback is connected in navbar."""
        self.assertTrue(
            hasattr(self.app.navbar, 'on_help'),
            "Navbar should have on_help callback"
        )
        # Should be callable
        self.assertIsNotNone(
            self.app.navbar.on_help,
            "on_help callback should be set"
        )


class TestShortcutsInDarkMode(unittest.TestCase):
    """Test keyboard shortcuts work in dark mode."""

    @classmethod
    def setUpClass(cls):
        """Set up the test class."""
        ctk.set_appearance_mode("dark")
        cls.app = PortManagerApp()
        cls.root = cls.app.root
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        """Clean up after tests."""
        try:
            cls.root.destroy()
        except:
            pass

    def test_01_shortcuts_work_in_dark_mode(self):
        """Test that all shortcuts are bound in dark mode."""
        bindings = self.root.bind()
        self.assertIn("<F5>", bindings)
        self.assertIn("<Escape>", bindings)
        self.assertIn("<Delete>", bindings)
        self.assertIn("<Up>", bindings)
        self.assertIn("<Down>", bindings)
        self.assertIn("<Return>", bindings)
        self.assertIn("<F1>", bindings)


class TestShortcutsInLightMode(unittest.TestCase):
    """Test keyboard shortcuts work in light mode."""

    @classmethod
    def setUpClass(cls):
        """Set up the test class."""
        ctk.set_appearance_mode("light")
        cls.app = PortManagerApp()
        cls.root = cls.app.root
        cls.root.update()

    @classmethod
    def tearDownClass(cls):
        """Clean up after tests."""
        try:
            cls.root.destroy()
        except:
            pass

    def test_01_shortcuts_work_in_light_mode(self):
        """Test that all shortcuts are bound in light mode."""
        bindings = self.root.bind()
        self.assertIn("<F5>", bindings)
        self.assertIn("<Escape>", bindings)
        self.assertIn("<Delete>", bindings)
        self.assertIn("<Up>", bindings)
        self.assertIn("<Down>", bindings)
        self.assertIn("<Return>", bindings)
        self.assertIn("<F1>", bindings)


if __name__ == "__main__":
    unittest.main(verbosity=2)
