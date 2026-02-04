"""
Visual Test for Feature #72: Vulnerability Database Integration

This test launches the app and verifies vulnerability detection features.
"""

import pytest
import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestVulnerabilityVisual:
    """Visual tests for vulnerability detection features."""

    @pytest.fixture(autouse=True)
    def setup(self):
        """Set up the test environment."""
        import customtkinter as ctk
        ctk.set_appearance_mode("dark")

    def test_app_launches_with_vulnerability_db(self):
        """Test that the app launches with vulnerability database enabled."""
        from src.app import PortManagerApp

        app = PortManagerApp()

        # Verify vulnerability_db is initialized
        assert app.vulnerability_db is not None

        # Verify classifier has vulnerability_db
        assert app.classifier.vulnerability_db is not None

        app.root.destroy()

    def test_port_list_has_vulnerability_db(self):
        """Test that port list view has vulnerability_db."""
        from src.app import PortManagerApp

        app = PortManagerApp()
        app.show_port_list()

        # Allow UI to update
        app.root.update()

        # Verify port list view has vulnerability_db
        assert app.port_list_view.vulnerability_db is not None

        app.root.destroy()

    def test_dashboard_has_vulnerability_db(self):
        """Test that dashboard view has vulnerability_db."""
        from src.app import PortManagerApp

        app = PortManagerApp()
        app.show_dashboard()

        # Allow UI to update
        app.root.update()

        # Verify dashboard view has vulnerability_db
        assert app.dashboard_view.vulnerability_db is not None

        app.root.destroy()

    def test_vulnerability_detection_on_mysql_port(self):
        """Test vulnerability detection for MySQL port (if running)."""
        from src.services.vulnerability_db import VulnerabilityDatabase

        vdb = VulnerabilityDatabase()

        # Simulate a MySQL port
        port_info = {
            "port": 3306,
            "process": "mysqld",
            "pid": 1234,
            "protocol": "TCP",
        }

        summary = vdb.get_vulnerability_summary(port_info)

        assert summary is not None
        assert summary["has_vulnerabilities"] is True
        assert "CVE-" in summary["most_severe"]["cve_id"]

    def test_vulnerability_detection_on_redis_port(self):
        """Test vulnerability detection for Redis port."""
        from src.services.vulnerability_db import VulnerabilityDatabase

        vdb = VulnerabilityDatabase()

        # Simulate a Redis port
        port_info = {
            "port": 6379,
            "process": "redis-server",
            "pid": 5678,
            "protocol": "TCP",
        }

        summary = vdb.get_vulnerability_summary(port_info)

        assert summary is not None
        assert summary["has_vulnerabilities"] is True
        # Redis should have critical vulnerabilities
        assert summary["highest_severity"] in ["critical", "high"]

    def test_vulnerability_details_dialog_can_be_created(self):
        """Test that VulnerabilityDetailsDialog can be created."""
        import customtkinter as ctk
        from src.components.dialogs import VulnerabilityDetailsDialog

        root = ctk.CTk()
        root.withdraw()  # Hide main window

        vuln_info = {
            "has_vulnerabilities": True,
            "count": 2,
            "highest_severity": "critical",
            "highest_cvss": 9.8,
            "most_severe": {
                "cve_id": "CVE-2023-45145",
                "severity": "critical",
                "description": "Test vulnerability",
                "cvss_score": 9.8,
                "remediation": "Upgrade to latest version",
                "url": "https://nvd.nist.gov/vuln/detail/CVE-2023-45145",
                "published_date": "2024-01-10",
                "affected_versions": ["7.2.3", "7.0.14"],
            },
            "all_vulnerabilities": [
                {
                    "cve_id": "CVE-2023-45145",
                    "severity": "critical",
                    "description": "Test vulnerability",
                    "cvss_score": 9.8,
                    "remediation": "Upgrade to latest version",
                    "url": "https://nvd.nist.gov/vuln/detail/CVE-2023-45145",
                    "published_date": "2024-01-10",
                    "affected_versions": ["7.2.3", "7.0.14"],
                }
            ],
        }

        dialog = VulnerabilityDetailsDialog(
            root,
            port_num=6379,
            process_name="redis-server",
            vulnerability_info=vuln_info,
        )

        root.update()

        # Verify dialog was created
        assert dialog.winfo_exists()

        dialog.destroy()
        root.destroy()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
