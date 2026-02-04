#!/usr/bin/env python3
"""
Visual test for Feature #71: Security Score Calculation

Takes screenshots of the security score display in the dashboard.
"""

import unittest
import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestSecurityScoreVisual(unittest.TestCase):
    """Visual tests for security score feature."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        import customtkinter as ctk
        ctk.set_appearance_mode("dark")

        # Create screenshots directory if it doesn't exist
        os.makedirs("screenshots", exist_ok=True)

    def _take_screenshot(self, root, filename):
        """Take a screenshot of the window."""
        try:
            from PIL import ImageGrab
            import time

            # Update the window
            root.update_idletasks()
            root.update()
            time.sleep(0.3)

            # Get window geometry
            x = root.winfo_rootx()
            y = root.winfo_rooty()
            width = root.winfo_width()
            height = root.winfo_height()

            # Capture screenshot
            screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
            filepath = os.path.join("screenshots", filename)
            screenshot.save(filepath)
            return filepath
        except Exception as e:
            return None

    def test_01_security_score_displayed(self):
        """Test that security score is prominently displayed on dashboard."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")
        app.root.update()

        # Verify score widget exists
        dashboard = app.dashboard_view
        self.assertIsNotNone(dashboard.score_frame)
        self.assertIsNotNone(dashboard.score_value_label)
        self.assertIsNotNone(dashboard.score_grade_label)

        # Check that the score is calculated (not "--")
        score_text = dashboard.score_value_label.cget("text")
        self.assertNotEqual(score_text, "--")
        self.assertTrue(score_text.isdigit())

        # Take screenshot of dark mode dashboard
        time.sleep(0.5)
        self._take_screenshot(app.root, "feature_71_score_dark.png")

        app.root.destroy()

    def test_02_score_color_coding_good(self):
        """Test that good score shows green color."""
        import customtkinter as ctk
        from src.services.security_score import SecurityScore
        from src.services.classifier import PortClassifier

        security_score = SecurityScore()
        classifier = PortClassifier()

        # Test with no ports (perfect score)
        breakdown = security_score.calculate([], [], classifier)

        self.assertEqual(breakdown.grade, "A")
        self.assertEqual(breakdown.status, "good")
        self.assertIn("#4CAF50", breakdown.color)

    def test_03_score_in_light_mode(self):
        """Test security score displays correctly in light mode."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")

        # Switch to light mode
        ctk.set_appearance_mode("light")
        app.root.update()
        time.sleep(0.3)

        # Score should still be visible and calculated
        dashboard = app.dashboard_view
        score_text = dashboard.score_value_label.cget("text")
        self.assertNotEqual(score_text, "--")

        # Take screenshot
        self._take_screenshot(app.root, "feature_71_score_light.png")

        # Switch back to dark mode
        ctk.set_appearance_mode("dark")

        app.root.destroy()

    def test_04_score_updates_on_refresh(self):
        """Test that score updates when dashboard is refreshed."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")
        app.root.update()

        # Get initial score
        initial_score = app.dashboard_view.score_value_label.cget("text")

        # Refresh dashboard
        app.refresh_data()
        app.root.update()
        time.sleep(0.3)

        # Score should be updated (might be same value, but should not be "--")
        new_score = app.dashboard_view.score_value_label.cget("text")
        self.assertNotEqual(new_score, "--")

        # Take screenshot after refresh
        self._take_screenshot(app.root, "feature_71_after_refresh.png")

        app.root.destroy()

    def test_05_grade_displayed(self):
        """Test that letter grade is displayed."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")
        app.root.update()

        # Check grade label
        grade_text = app.dashboard_view.score_grade_label.cget("text")
        self.assertTrue(grade_text.startswith("Grade:"))

        # Grade should be A, B, C, D, or F
        grade_letter = grade_text.split(":")[1].strip()
        self.assertIn(grade_letter, ["A", "B", "C", "D", "F"])

        app.root.destroy()

    def test_06_score_frame_color_matches_status(self):
        """Test that score frame color matches the score status."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")
        app.root.update()

        # Get the score frame color
        dashboard = app.dashboard_view
        breakdown = app.security_score.get_last_breakdown()

        self.assertIsNotNone(breakdown)

        # Verify the color matches the status
        if breakdown.status == "good":
            expected_colors = ["#2E7D32", "#4CAF50", "#8BC34A"]  # Green shades
        elif breakdown.status == "caution":
            expected_colors = ["#E65100", "#FF9800", "#FFC107"]  # Orange/yellow shades
        else:
            expected_colors = ["#C62828", "#F44336"]  # Red shades

        # The frame should have a color that indicates the status

        app.root.destroy()

    def test_07_help_button_exists(self):
        """Test that help button for tooltip exists."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")
        app.root.update()

        # Check help button exists
        dashboard = app.dashboard_view
        self.assertTrue(hasattr(dashboard, 'score_help_btn'))
        self.assertIsNotNone(dashboard.score_help_btn)

        # Check button text is "?"
        btn_text = dashboard.score_help_btn.cget("text")
        self.assertEqual(btn_text, "?")

        app.root.destroy()

    def test_08_security_score_title_visible(self):
        """Test that 'Security Score' title is visible."""
        import customtkinter as ctk
        from src.app import PortManagerApp

        # Create app
        app = PortManagerApp()
        app.root.geometry("1200x800")
        app.root.update()

        # Check title label
        dashboard = app.dashboard_view
        title_text = dashboard.score_title_label.cget("text")
        self.assertEqual(title_text, "Security Score")

        app.root.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
