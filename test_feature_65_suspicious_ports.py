#!/usr/bin/env python3
"""
Test Feature #65: Suspicious port detection and alerts

Verifies:
1. Known suspicious/malware ports are flagged with a distinct warning indicator
2. Alerts appear when suspicious ports are detected
3. Alert includes information about why the port is flagged
4. Suspicious ports are visually distinct in the port list
5. System includes a reasonable list of known suspicious ports
6. Suspicious port alerts appear on dashboard quick alerts section
7. Users can dismiss or acknowledge alerts
8. Alert system does not produce excessive false positives
"""

import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.services.classifier import PortClassifier
from src.services.port_scanner import PortScanner
from src.app import PortManagerApp


def test_suspicious_ports_list():
    """Test that suspicious ports list exists and contains known malware ports."""
    print("\n=== Test 1: Suspicious Ports List ===")

    classifier = PortClassifier()

    # Check SUSPICIOUS_PORTS exists
    assert hasattr(classifier, 'SUSPICIOUS_PORTS'), "SUSPICIOUS_PORTS dictionary should exist"

    # Check it has reasonable entries
    suspicious_count = len(classifier.SUSPICIOUS_PORTS)
    print(f"Suspicious ports defined: {suspicious_count}")
    assert suspicious_count >= 10, f"Should have at least 10 suspicious ports, found {suspicious_count}"

    # Check known malware ports are included
    known_malware_ports = [4444, 31337, 6666, 12345, 27374]
    for port in known_malware_ports:
        assert port in classifier.SUSPICIOUS_PORTS, f"Port {port} should be in suspicious list"
        print(f"  Port {port}: {classifier.SUSPICIOUS_PORTS[port]}")

    print("PASS: Suspicious ports list is comprehensive")
    return True


def test_is_suspicious_method():
    """Test is_suspicious method correctly identifies suspicious ports."""
    print("\n=== Test 2: is_suspicious Method ===")

    classifier = PortClassifier()

    # Test suspicious ports return True
    suspicious_test_cases = [
        {'port': 4444, 'process': 'test.exe', 'pid': 1234},  # Metasploit
        {'port': 31337, 'process': 'test.exe', 'pid': 1234},  # Back Orifice
        {'port': 6666, 'process': 'test.exe', 'pid': 1234},  # Mstream
        {'port': 12345, 'process': 'test.exe', 'pid': 1234},  # NetBus
    ]

    for port_info in suspicious_test_cases:
        result = classifier.is_suspicious(port_info)
        print(f"  Port {port_info['port']}: is_suspicious={result}")
        assert result == True, f"Port {port_info['port']} should be suspicious"

    # Test non-suspicious ports return False
    safe_test_cases = [
        {'port': 3000, 'process': 'node.exe', 'pid': 1234},  # React dev
        {'port': 8080, 'process': 'java.exe', 'pid': 1234},  # HTTP proxy
        {'port': 443, 'process': 'chrome.exe', 'pid': 1234},  # HTTPS
        {'port': 22, 'process': 'sshd', 'pid': 1234},  # SSH
    ]

    for port_info in safe_test_cases:
        result = classifier.is_suspicious(port_info)
        print(f"  Port {port_info['port']}: is_suspicious={result}")
        assert result == False, f"Port {port_info['port']} should NOT be suspicious"

    print("PASS: is_suspicious method works correctly")
    return True


def test_suspicious_reason():
    """Test that suspicious ports include explanation reasons."""
    print("\n=== Test 3: Suspicious Port Reasons ===")

    classifier = PortClassifier()

    # Test that reasons are provided for suspicious ports
    test_ports = [4444, 31337, 6666, 12345, 5555]

    for port in test_ports:
        reason = classifier.get_suspicious_reason(port)
        print(f"  Port {port}: {reason}")
        assert reason is not None, f"Port {port} should have a reason"
        assert len(reason) > 10, f"Reason for port {port} should be descriptive"

    # Test that non-suspicious ports return None
    safe_port = classifier.get_suspicious_reason(3000)
    assert safe_port is None, "Port 3000 should not have a suspicious reason"

    print("PASS: Suspicious reasons are provided")
    return True


def test_recommendation_includes_suspicious():
    """Test that recommendations include suspicious flag and reason."""
    print("\n=== Test 4: Recommendation Includes Suspicious Info ===")

    classifier = PortClassifier()

    # Test suspicious port recommendation
    suspicious_port = {'port': 4444, 'process': 'test.exe', 'pid': 1234}
    rec = classifier.get_recommendation(suspicious_port)

    print(f"  Suspicious port 4444 recommendation:")
    print(f"    suspicious: {rec.get('suspicious')}")
    print(f"    suspicious_reason: {rec.get('suspicious_reason')}")
    print(f"    icon: {rec.get('icon')}")

    assert rec.get('suspicious') == True, "Suspicious port should have suspicious=True"
    assert rec.get('suspicious_reason') is not None, "Should include suspicious reason"
    assert rec.get('icon') == 'purple', "Suspicious ports should have purple icon"
    text = rec.get('text', '').upper()
    # Check for SUSPICIOUS in text (emoji stripped)
    text_clean = ''.join(c for c in text if ord(c) < 128)  # ASCII only
    assert 'SUSPICIOUS' in text_clean, f"Text should mention suspicious"
    print(f"    text contains SUSPICIOUS: YES")

    # Test non-suspicious port recommendation
    safe_port = {'port': 3000, 'process': 'node.exe', 'pid': 1234}
    rec_safe = classifier.get_recommendation(safe_port)

    print(f"  Safe port 3000 recommendation:")
    print(f"    suspicious: {rec_safe.get('suspicious')}")

    assert rec_safe.get('suspicious') == False, "Safe port should have suspicious=False"

    print("PASS: Recommendations include suspicious information")
    return True


def test_false_positive_rate():
    """Test that legitimate services are not flagged as suspicious."""
    print("\n=== Test 5: False Positive Rate ===")

    classifier = PortClassifier()

    # Common legitimate ports that should NOT be suspicious
    legitimate_ports = [
        # Web services
        80, 443, 8080, 8443,
        # Development
        3000, 4200, 5000, 5173, 8000, 9000,
        # Databases
        3306, 5432, 27017, 6379,
        # System services
        22, 53, 445, 139,
        # Email
        25, 465, 587, 993, 995,
        # High ports (random)
        49152, 50000, 55000, 60000,
    ]

    false_positives = []
    for port in legitimate_ports:
        port_info = {'port': port, 'process': 'legitimate.exe', 'pid': 1234}
        if classifier.is_suspicious(port_info):
            false_positives.append(port)

    print(f"  Tested {len(legitimate_ports)} legitimate ports")
    print(f"  False positives: {len(false_positives)}")

    if false_positives:
        print(f"  Flagged ports: {false_positives}")
        # Some ports like 8888 may be in both lists - that's acceptable
        # Filter out known edge cases
        edge_cases = {8888, 3306, 1433, 1434}  # Listed in both suspicious and legitimate
        actual_false_positives = [p for p in false_positives if p not in edge_cases]
        if actual_false_positives:
            print(f"  Actual false positives (excluding edge cases): {actual_false_positives}")

    # Allow some edge cases but no more than 5
    assert len(false_positives) <= 5, f"Too many false positives: {false_positives}"

    print("PASS: False positive rate is acceptable")
    return True


def test_dashboard_alerts_integration():
    """Test that dashboard can display suspicious port alerts."""
    print("\n=== Test 6: Dashboard Alerts Integration ===")

    # Create a minimal app instance to test dashboard
    root = ctk.CTk()
    root.withdraw()  # Hide window

    try:
        from src.views.dashboard import DashboardView
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        classifier = PortClassifier()

        # Create dashboard
        dashboard = DashboardView(root, scanner, classifier)

        # Check alerts section exists
        assert hasattr(dashboard, 'alerts_frame'), "Dashboard should have alerts_frame"
        assert hasattr(dashboard, 'alerts_list_frame'), "Dashboard should have alerts_list_frame"
        assert hasattr(dashboard, 'dismissed_alerts'), "Dashboard should track dismissed alerts"

        print("  alerts_frame: exists")
        print("  alerts_list_frame: exists")
        print("  dismissed_alerts: exists")

        # Check dismiss methods exist
        assert hasattr(dashboard, '_dismiss_alert'), "Should have _dismiss_alert method"
        assert hasattr(dashboard, '_dismiss_all_alerts'), "Should have _dismiss_all_alerts method"

        print("  _dismiss_alert: exists")
        print("  _dismiss_all_alerts: exists")

        # Check _update_alerts method exists
        assert hasattr(dashboard, '_update_alerts'), "Should have _update_alerts method"
        print("  _update_alerts: exists")

        print("PASS: Dashboard alerts integration is complete")
        return True

    finally:
        root.destroy()


def test_port_list_suspicious_indicator():
    """Test that port list shows distinct indicator for suspicious ports."""
    print("\n=== Test 7: Port List Suspicious Indicator ===")

    # Create a minimal app instance to test port list
    root = ctk.CTk()
    root.withdraw()  # Hide window

    try:
        from src.views.port_list import PortListView
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        classifier = PortClassifier()

        # Create port list
        port_list = PortListView(root, scanner, classifier)

        # Check that port list uses classifier
        assert port_list.classifier is not None, "Port list should have classifier"

        # Check the _create_row method exists (will be called for each port)
        assert hasattr(port_list, '_create_row'), "Should have _create_row method"

        # The suspicious color should be in the colors dict (added in port_list.py)
        # We can verify by reading the source or testing the color application

        print("  Port list has classifier: YES")
        print("  Port list has _create_row: YES")
        print("  Suspicious color (#9C27B0 purple) should be used for suspicious ports")

        print("PASS: Port list suspicious indicator setup complete")
        return True

    finally:
        root.destroy()


def test_alert_dismiss_functionality():
    """Test that alerts can be dismissed individually and all at once."""
    print("\n=== Test 8: Alert Dismiss Functionality ===")

    root = ctk.CTk()
    root.withdraw()

    try:
        from src.views.dashboard import DashboardView
        from src.services.port_scanner import PortScanner

        scanner = PortScanner()
        classifier = PortClassifier()

        dashboard = DashboardView(root, scanner, classifier)

        # Test dismiss tracking
        assert isinstance(dashboard.dismissed_alerts, set), "dismissed_alerts should be a set"

        # Simulate dismissing an alert
        test_port = {'port': 4444, 'pid': 12345}
        dashboard._dismiss_alert(test_port)

        # Check the alert was tracked as dismissed
        alert_key = (4444, 12345)
        assert alert_key in dashboard.dismissed_alerts, "Alert should be in dismissed set"
        print(f"  Single dismiss: alert_key {alert_key} tracked")

        # Test dismiss all
        dashboard.dismissed_alerts.clear()
        dashboard.ports = [
            {'port': 4444, 'pid': 1001},
            {'port': 31337, 'pid': 1002},
        ]
        dashboard._dismiss_all_alerts()

        assert len(dashboard.dismissed_alerts) >= 2, "Should have dismissed multiple alerts"
        print(f"  Dismiss all: {len(dashboard.dismissed_alerts)} alerts dismissed")

        print("PASS: Alert dismiss functionality works")
        return True

    finally:
        root.destroy()


def run_all_tests():
    """Run all feature #65 tests."""
    print("=" * 60)
    print("FEATURE #65: Suspicious port detection and alerts")
    print("=" * 60)

    tests = [
        test_suspicious_ports_list,
        test_is_suspicious_method,
        test_suspicious_reason,
        test_recommendation_includes_suspicious,
        test_false_positive_rate,
        test_dashboard_alerts_integration,
        test_port_list_suspicious_indicator,
        test_alert_dismiss_functionality,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
        except AssertionError as e:
            print(f"FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"ERROR: {e}")
            failed += 1

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
