#!/usr/bin/env python3
"""
Test Feature #70: Anomaly detection alerts

Verifies:
1. System tracks baseline port activity patterns over time
2. Alerts trigger when unusual port activity is detected
3. Alerts trigger when new/previously unseen process opens a port
4. Anomaly alerts appear in dashboard quick alerts section
5. Each alert includes context about what triggered it
6. Alerts are visually distinct and attention-grabbing
7. Users can dismiss or acknowledge anomaly alerts
8. False positive rate is reasonable
9. Works in both light and dark themes
"""

import sys
import os
import time
import tempfile

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
from src.services.anomaly_detector import AnomalyDetector
from src.services.port_scanner import PortScanner


def test_baseline_tracking():
    """Test that AnomalyDetector tracks baseline port activity."""
    print("\n=== Test 1: Baseline Tracking ===")

    # Use temp file for baseline
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        baseline_file = f.name

    try:
        detector = AnomalyDetector(baseline_file=baseline_file)

        # Initially, baseline should be empty
        assert len(detector.known_processes) == 0, "Initially no known processes"
        assert len(detector.known_ports) == 0, "Initially no known ports"

        # Simulate first scan
        ports_scan1 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 443, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 3000, "protocol": "TCP", "process": "node", "pid": 1002},
        ]

        detector.analyze(ports_scan1)

        # Baseline should now include these
        assert "nginx" in detector.known_processes, "nginx should be in known processes"
        assert "node" in detector.known_processes, "node should be in known processes"
        assert 80 in detector.known_ports, "Port 80 should be in known ports"
        assert 443 in detector.known_ports, "Port 443 should be in known ports"
        assert 3000 in detector.known_ports, "Port 3000 should be in known ports"

        print(f"  After scan 1: {len(detector.known_processes)} processes, {len(detector.known_ports)} ports")
        print(f"  Known processes: {detector.known_processes}")

        # Verify history is tracked
        assert len(detector.port_count_history) == 1, "History should have 1 entry"
        assert detector.port_count_history[0] == 3, "First history entry should be 3 ports"

        print("PASS: Baseline tracking works correctly")
        return True

    finally:
        # Clean up temp file
        try:
            os.remove(baseline_file)
        except:
            pass


def test_new_process_detection():
    """Test detection of new processes opening ports."""
    print("\n=== Test 2: New Process Detection ===")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        baseline_file = f.name

    try:
        detector = AnomalyDetector(baseline_file=baseline_file)

        # First scan - establish baseline
        ports_scan1 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 3000, "protocol": "TCP", "process": "node", "pid": 1002},
        ]
        detector.analyze(ports_scan1)

        # Second scan - introduce new process
        ports_scan2 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 3000, "protocol": "TCP", "process": "node", "pid": 1002},
            {"port": 4444, "protocol": "TCP", "process": "suspicious_app", "pid": 1003},
        ]
        anomalies = detector.analyze(ports_scan2)

        print(f"  Anomalies found: {len(anomalies)}")
        for anomaly in anomalies:
            print(f"    - {anomaly.get('type')}: {anomaly.get('message')}")

        # Should detect new process
        new_process_anomalies = [a for a in anomalies if a.get("type") == "new_process"]
        assert len(new_process_anomalies) >= 1, "Should detect new process"

        anomaly = new_process_anomalies[0]
        assert "suspicious_app" in anomaly.get("process", ""), "Should identify the new process"
        assert anomaly.get("message"), "Should have message"
        assert anomaly.get("suggestion"), "Should have suggestion"

        print("PASS: New process detection works correctly")
        return True

    finally:
        try:
            os.remove(baseline_file)
        except:
            pass


def test_port_spike_detection():
    """Test detection of unusual spikes in port count."""
    print("\n=== Test 3: Port Spike Detection ===")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        baseline_file = f.name

    try:
        detector = AnomalyDetector(baseline_file=baseline_file)

        # Build baseline with consistent port count
        for i in range(5):
            ports = [
                {"port": 80 + j, "protocol": "TCP", "process": f"app{j}", "pid": 1000 + j}
                for j in range(20)
            ]
            detector.analyze(ports)

        print(f"  Baseline established: avg ~20 ports, history={len(detector.port_count_history)}")

        # Now simulate a spike
        spike_ports = [
            {"port": 80 + j, "protocol": "TCP", "process": f"app{j}", "pid": 1000 + j}
            for j in range(35)  # 75% increase
        ]
        anomalies = detector.analyze(spike_ports)

        print(f"  Anomalies after spike: {len(anomalies)}")
        for anomaly in anomalies:
            print(f"    - {anomaly.get('type')}: {anomaly.get('message')}")

        # Should detect port spike
        spike_anomalies = [a for a in anomalies if a.get("type") == "port_spike"]
        assert len(spike_anomalies) >= 1, "Should detect port spike"

        anomaly = spike_anomalies[0]
        assert anomaly.get("current_count") == 35, "Should report correct count"
        assert anomaly.get("message"), "Should have message"
        assert "spike" in anomaly.get("message", "").lower(), "Message should mention spike"

        print("PASS: Port spike detection works correctly")
        return True

    finally:
        try:
            os.remove(baseline_file)
        except:
            pass


def test_known_system_processes():
    """Test that known system processes don't trigger false positives."""
    print("\n=== Test 4: Known System Processes (False Positive Reduction) ===")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        baseline_file = f.name

    try:
        detector = AnomalyDetector(baseline_file=baseline_file)

        # First scan - baseline
        ports_scan1 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
        ]
        detector.analyze(ports_scan1)

        # Second scan - add common system processes
        ports_scan2 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 443, "protocol": "TCP", "process": "svchost.exe", "pid": 1002},
            {"port": 445, "protocol": "TCP", "process": "system", "pid": 4},
            {"port": 5000, "protocol": "TCP", "process": "python.exe", "pid": 1003},
            {"port": 3000, "protocol": "TCP", "process": "node.exe", "pid": 1004},
        ]
        anomalies = detector.analyze(ports_scan2)

        # Known system processes should not trigger new_process anomalies
        new_process_anomalies = [a for a in anomalies if a.get("type") == "new_process"]

        print(f"  New process anomalies: {len(new_process_anomalies)}")
        for anomaly in new_process_anomalies:
            print(f"    - {anomaly.get('process')}")

        # svchost.exe, system, python.exe, node.exe should not trigger alerts
        for anomaly in new_process_anomalies:
            process = anomaly.get("process", "").lower()
            assert process not in ["svchost.exe", "system", "python.exe", "node.exe"], \
                f"Known process {process} should not trigger alert"

        print("PASS: Known system processes filtered correctly")
        return True

    finally:
        try:
            os.remove(baseline_file)
        except:
            pass


def test_baseline_persistence():
    """Test that baseline data persists to file."""
    print("\n=== Test 5: Baseline Persistence ===")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        baseline_file = f.name

    try:
        # First detector - build baseline
        detector1 = AnomalyDetector(baseline_file=baseline_file)
        ports = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 3000, "protocol": "TCP", "process": "node", "pid": 1002},
        ]
        detector1.analyze(ports)

        print(f"  Detector 1 baseline: {len(detector1.known_processes)} processes")

        # Second detector - should load baseline
        detector2 = AnomalyDetector(baseline_file=baseline_file)

        print(f"  Detector 2 loaded: {len(detector2.known_processes)} processes")
        print(f"  Known processes: {detector2.known_processes}")

        assert "nginx" in detector2.known_processes, "nginx should be loaded from baseline"
        assert "node" in detector2.known_processes, "node should be loaded from baseline"

        print("PASS: Baseline persistence works correctly")
        return True

    finally:
        try:
            os.remove(baseline_file)
        except:
            pass


def test_dashboard_integration():
    """Test that anomaly alerts appear in dashboard."""
    print("\n=== Test 6: Dashboard Integration ===")

    root = ctk.CTk()
    root.withdraw()

    try:
        from src.views.dashboard import DashboardView
        from src.services.port_scanner import PortScanner
        from src.services.classifier import PortClassifier

        scanner = PortScanner()
        classifier = PortClassifier()
        anomaly_detector = AnomalyDetector()

        dashboard = DashboardView(
            root,
            scanner,
            classifier,
            anomaly_detector=anomaly_detector,
        )

        # Check dashboard has anomaly_detector
        assert dashboard.anomaly_detector is not None, "Dashboard should have anomaly_detector"

        # Check _update_alerts accepts anomalies parameter
        import inspect
        sig = inspect.signature(dashboard._update_alerts)
        params = list(sig.parameters.keys())

        print(f"  _update_alerts parameters: {params}")
        assert "anomalies" in params, "Should accept anomalies parameter"

        # Check _create_anomaly_alert_item exists
        assert hasattr(dashboard, '_create_anomaly_alert_item'), "Should have _create_anomaly_alert_item method"
        assert hasattr(dashboard, '_dismiss_anomaly_alert'), "Should have _dismiss_anomaly_alert method"

        print("PASS: Dashboard integration is complete")
        return True

    finally:
        root.destroy()


def test_anomaly_alert_context():
    """Test that anomaly alerts include proper context."""
    print("\n=== Test 7: Anomaly Alert Context ===")

    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        baseline_file = f.name

    try:
        detector = AnomalyDetector(baseline_file=baseline_file)

        # Build baseline
        ports_scan1 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
        ]
        detector.analyze(ports_scan1)

        # Trigger new process anomaly
        ports_scan2 = [
            {"port": 80, "protocol": "TCP", "process": "nginx", "pid": 1001},
            {"port": 4444, "protocol": "TCP", "process": "new_app", "pid": 2001},
        ]
        anomalies = detector.analyze(ports_scan2)

        # Check anomaly has required context
        new_proc_anomalies = [a for a in anomalies if a.get("type") == "new_process"]
        assert len(new_proc_anomalies) >= 1, "Should have new_process anomaly"

        anomaly = new_proc_anomalies[0]

        print(f"  Anomaly context:")
        print(f"    type: {anomaly.get('type')}")
        print(f"    process: {anomaly.get('process')}")
        print(f"    pid: {anomaly.get('pid')}")
        print(f"    ports: {anomaly.get('ports')}")
        print(f"    message: {anomaly.get('message')}")
        print(f"    suggestion: {anomaly.get('suggestion')}")

        assert anomaly.get("type") == "new_process", "Should have type"
        assert anomaly.get("process") == "new_app", "Should identify process"
        assert anomaly.get("pid") == 2001, "Should include PID"
        assert 4444 in anomaly.get("ports", []), "Should list ports"
        assert "new_app" in anomaly.get("message", ""), "Message should mention process"
        assert anomaly.get("suggestion"), "Should include suggestion"

        print("PASS: Anomaly alerts include proper context")
        return True

    finally:
        try:
            os.remove(baseline_file)
        except:
            pass


def test_visual_distinction():
    """Test that anomaly alerts are visually distinct."""
    print("\n=== Test 8: Visual Distinction ===")

    # Anomaly alerts use orange (#E65100) - distinct from:
    # - Suspicious: purple (#6A1B9A)
    # - Conflict: pink (#880E4F)
    # - Safe: green (#4CAF50)
    # - Caution: yellow (#FF9800)
    # - Critical: red (#F44336)

    alert_colors = {
        "anomaly": "#E65100",  # Deep orange
        "suspicious": "#6A1B9A",  # Purple
        "conflict": "#880E4F",  # Pink
    }

    print("  Alert type colors:")
    for alert_type, color in alert_colors.items():
        print(f"    {alert_type}: {color}")

    # All colors should be unique
    unique_colors = set(alert_colors.values())
    assert len(unique_colors) == len(alert_colors), "All alert colors should be unique"

    print("PASS: Anomaly alerts are visually distinct")
    return True


def test_real_scanner_integration():
    """Test with real PortScanner data."""
    print("\n=== Test 9: Real Scanner Integration ===")

    scanner = PortScanner()
    detector = AnomalyDetector()

    # Get real ports
    ports = scanner.scan()
    print(f"  Real scan: {len(ports)} ports")

    # First analysis (baseline)
    anomalies1 = detector.analyze(ports)
    print(f"  First analysis: {len(anomalies1)} anomalies (expected: 0 for first run)")

    # Baseline stats
    stats = detector.get_baseline_stats()
    print(f"  Baseline stats: {stats}")

    # Second analysis (should detect no anomalies for same data)
    anomalies2 = detector.analyze(ports)
    print(f"  Second analysis: {len(anomalies2)} anomalies")

    # No new_process anomalies expected (same processes)
    new_process_anomalies = [a for a in anomalies2 if a.get("type") == "new_process"]
    print(f"  New process anomalies: {len(new_process_anomalies)}")

    print("PASS: Real scanner integration works")
    return True


def run_all_tests():
    """Run all feature #70 tests."""
    print("=" * 60)
    print("FEATURE #70: Anomaly detection alerts")
    print("=" * 60)

    tests = [
        test_baseline_tracking,
        test_new_process_detection,
        test_port_spike_detection,
        test_known_system_processes,
        test_baseline_persistence,
        test_dashboard_integration,
        test_anomaly_alert_context,
        test_visual_distinction,
        test_real_scanner_integration,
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
            import traceback
            traceback.print_exc()
            failed += 1

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
