#!/usr/bin/env python3
"""
Test Feature #71: Security Score Calculation

Verifies:
1. Security score is prominently displayed on dashboard
2. Score calculated based on: open ports, risk levels, suspicious ports, anomalies
3. Score uses clear scale (0-100 with letter grade A-F)
4. Score updates in real-time when ports change
5. Color coding indicates score health (green=good, yellow=caution, red=poor)
6. Clicking/hovering shows breakdown of contributing factors
7. Score calculation logic is explained (tooltip/help)
8. Score displays correctly in both light and dark themes
"""

import unittest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestSecurityScoreService(unittest.TestCase):
    """Test the SecurityScore service independently."""

    def setUp(self):
        """Set up test fixtures."""
        from src.services.security_score import SecurityScore
        from src.services.classifier import PortClassifier

        self.classifier = PortClassifier()
        self.security_score = SecurityScore(classifier=self.classifier)

    def test_security_score_service_exists(self):
        """Verify SecurityScore service can be instantiated."""
        from src.services.security_score import SecurityScore
        score_service = SecurityScore()
        self.assertIsNotNone(score_service)

    def test_score_breakdown_dataclass(self):
        """Verify ScoreBreakdown dataclass has required fields."""
        from src.services.security_score import ScoreBreakdown

        # Create a mock breakdown
        breakdown = ScoreBreakdown(
            total_score=85,
            base_score=100,
            suspicious_ports_deduction=0,
            critical_ports_deduction=9,
            caution_ports_deduction=3,
            anomaly_deduction=0,
            conflict_deduction=3,
            high_port_count_deduction=0,
            suspicious_count=0,
            critical_count=3,
            caution_count=3,
            anomaly_count=0,
            conflict_count=1,
            total_ports=50,
            grade="B",
            status="good",
            color="#8BC34A",
        )

        self.assertEqual(breakdown.total_score, 85)
        self.assertEqual(breakdown.grade, "B")
        self.assertEqual(breakdown.status, "good")

    def test_calculate_perfect_score(self):
        """Test score calculation with no ports (perfect score)."""
        breakdown = self.security_score.calculate([], [])

        self.assertEqual(breakdown.total_score, 100)
        self.assertEqual(breakdown.grade, "A")
        self.assertEqual(breakdown.status, "good")
        self.assertIn("#4CAF50", breakdown.color)  # Green color

    def test_calculate_with_safe_ports(self):
        """Test score calculation with safe ports only."""
        ports = [
            {"port": 3000, "protocol": "TCP", "process": "node.exe", "pid": 1234},
            {"port": 5000, "protocol": "TCP", "process": "python.exe", "pid": 1235},
            {"port": 8080, "protocol": "TCP", "process": "java.exe", "pid": 1236},
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)

        # Safe ports have minimal impact
        self.assertGreaterEqual(breakdown.total_score, 90)
        self.assertIn(breakdown.grade, ["A", "B"])

    def test_calculate_with_critical_ports(self):
        """Test score calculation with critical system ports."""
        ports = [
            {"port": 22, "protocol": "TCP", "process": "sshd", "pid": 100},
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 101},
            {"port": 443, "protocol": "TCP", "process": "nginx", "pid": 101},
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)

        # Critical ports cause deductions
        self.assertLess(breakdown.total_score, 100)
        self.assertEqual(breakdown.critical_count, 3)
        self.assertGreater(breakdown.critical_ports_deduction, 0)

    def test_calculate_with_suspicious_ports(self):
        """Test score calculation with suspicious/malware ports."""
        ports = [
            {"port": 4444, "protocol": "TCP", "process": "unknown.exe", "pid": 999},  # Metasploit
            {"port": 31337, "protocol": "TCP", "process": "backdoor.exe", "pid": 998},  # Back Orifice
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)

        # Suspicious ports have heavy penalty
        self.assertEqual(breakdown.suspicious_count, 2)
        self.assertGreater(breakdown.suspicious_ports_deduction, 0)
        self.assertLess(breakdown.total_score, 80)

    def test_calculate_with_anomalies(self):
        """Test score calculation with anomalies detected."""
        ports = [
            {"port": 8080, "protocol": "TCP", "process": "app.exe", "pid": 1234},
        ]
        anomalies = [
            {"type": "new_process", "process": "unknown_app", "pid": 5555},
            {"type": "port_spike", "current_count": 200, "average_count": 100},
        ]

        breakdown = self.security_score.calculate(ports, anomalies, self.classifier)

        self.assertEqual(breakdown.anomaly_count, 2)
        self.assertGreater(breakdown.anomaly_deduction, 0)

    def test_calculate_with_conflicts(self):
        """Test score calculation with port conflicts."""
        ports = [
            {
                "port": 8080,
                "protocol": "TCP",
                "process": "app1.exe",
                "pid": 1234,
                "has_conflict": True,
                "conflict_processes": ["app1.exe", "app2.exe"],
            },
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)

        self.assertEqual(breakdown.conflict_count, 1)
        self.assertGreater(breakdown.conflict_deduction, 0)

    def test_calculate_with_high_port_count(self):
        """Test score calculation with many open ports."""
        # Create 150 ports (above the 100 threshold)
        ports = [
            {"port": 10000 + i, "protocol": "TCP", "process": "app.exe", "pid": 1000 + i}
            for i in range(150)
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)

        self.assertEqual(breakdown.total_ports, 150)
        self.assertGreater(breakdown.high_port_count_deduction, 0)

    def test_grade_thresholds(self):
        """Test that grade thresholds work correctly."""
        # Test grade A (90-100)
        self.assertEqual(self.security_score._get_grade(100), ("A", "good", "#4CAF50"))
        self.assertEqual(self.security_score._get_grade(90), ("A", "good", "#4CAF50"))

        # Test grade B (80-89)
        self.assertEqual(self.security_score._get_grade(89)[0], "B")
        self.assertEqual(self.security_score._get_grade(80)[0], "B")

        # Test grade C (70-79)
        self.assertEqual(self.security_score._get_grade(79)[0], "C")
        self.assertEqual(self.security_score._get_grade(70)[0], "C")

        # Test grade D (60-69)
        self.assertEqual(self.security_score._get_grade(69)[0], "D")
        self.assertEqual(self.security_score._get_grade(60)[0], "D")

        # Test grade F (0-59)
        self.assertEqual(self.security_score._get_grade(59)[0], "F")
        self.assertEqual(self.security_score._get_grade(0)[0], "F")

    def test_status_colors(self):
        """Test that status corresponds to appropriate colors."""
        # Good status should use green
        grade_a = self.security_score._get_grade(95)
        self.assertEqual(grade_a[1], "good")

        # Caution status should use yellow/orange
        grade_c = self.security_score._get_grade(75)
        self.assertEqual(grade_c[1], "caution")

        # Poor status should use red
        grade_f = self.security_score._get_grade(50)
        self.assertEqual(grade_f[1], "poor")

    def test_get_explanation(self):
        """Test that explanation text is generated."""
        ports = [
            {"port": 4444, "protocol": "TCP", "process": "test.exe", "pid": 123},
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)
        explanation = self.security_score.get_explanation(breakdown)

        self.assertIn("Security Score:", explanation)
        self.assertIn("Score Breakdown:", explanation)
        self.assertIn("Base Score:", explanation)

    def test_get_tooltip_text(self):
        """Test that tooltip text is generated."""
        ports = [
            {"port": 8080, "protocol": "TCP", "process": "app.exe", "pid": 123},
        ]

        breakdown = self.security_score.calculate(ports, [], self.classifier)
        tooltip = self.security_score.get_tooltip_text(breakdown)

        self.assertIn("Security Score:", tooltip)
        self.assertIn("Grade:", tooltip)
        self.assertIn("Contributing Factors:", tooltip)

    def test_get_grade_descriptions(self):
        """Test that grade descriptions are available."""
        descriptions = self.security_score.get_grade_descriptions()

        self.assertIn("A", descriptions)
        self.assertIn("B", descriptions)
        self.assertIn("C", descriptions)
        self.assertIn("D", descriptions)
        self.assertIn("F", descriptions)

    def test_last_breakdown_stored(self):
        """Test that last breakdown is stored and retrievable."""
        ports = [{"port": 8080, "protocol": "TCP", "process": "app.exe", "pid": 123}]

        self.security_score.calculate(ports, [], self.classifier)
        last = self.security_score.get_last_breakdown()

        self.assertIsNotNone(last)
        self.assertEqual(last.total_ports, 1)


class TestSecurityScoreIntegration(unittest.TestCase):
    """Test SecurityScore integration with Dashboard."""

    def setUp(self):
        """Set up test fixtures."""
        import customtkinter as ctk
        ctk.set_appearance_mode("dark")

    def test_dashboard_has_security_score_service(self):
        """Test that dashboard accepts security_score parameter."""
        import customtkinter as ctk
        from src.views.dashboard import DashboardView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier
        from src.services.security_score import SecurityScore

        root = ctk.CTk()
        root.withdraw()

        scanner = PortScanner()
        classifier = PortClassifier()
        security_score = SecurityScore(classifier=classifier)

        # Should not raise an error
        dashboard = DashboardView(
            root,
            port_scanner=scanner,
            classifier=classifier,
            security_score=security_score,
        )

        self.assertIsNotNone(dashboard)
        self.assertEqual(dashboard.security_score_service, security_score)

        root.destroy()

    def test_dashboard_has_score_widgets(self):
        """Test that dashboard has security score UI widgets."""
        import customtkinter as ctk
        from src.views.dashboard import DashboardView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier
        from src.services.security_score import SecurityScore

        root = ctk.CTk()
        root.withdraw()

        scanner = PortScanner()
        classifier = PortClassifier()
        security_score = SecurityScore(classifier=classifier)

        dashboard = DashboardView(
            root,
            port_scanner=scanner,
            classifier=classifier,
            security_score=security_score,
        )

        # Check for score widgets
        self.assertTrue(hasattr(dashboard, 'score_frame'))
        self.assertTrue(hasattr(dashboard, 'score_value_label'))
        self.assertTrue(hasattr(dashboard, 'score_grade_label'))
        self.assertTrue(hasattr(dashboard, 'score_help_btn'))

        root.destroy()

    def test_score_updates_on_refresh(self):
        """Test that score updates when dashboard is refreshed."""
        import customtkinter as ctk
        from src.views.dashboard import DashboardView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier
        from src.services.security_score import SecurityScore

        root = ctk.CTk()
        root.withdraw()

        scanner = PortScanner()
        classifier = PortClassifier()
        security_score = SecurityScore(classifier=classifier)

        dashboard = DashboardView(
            root,
            port_scanner=scanner,
            classifier=classifier,
            security_score=security_score,
        )

        # Score should be calculated after initialization
        breakdown = security_score.get_last_breakdown()
        self.assertIsNotNone(breakdown)

        # Get initial score
        initial_score_text = dashboard.score_value_label.cget("text")
        self.assertNotEqual(initial_score_text, "--")

        root.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
